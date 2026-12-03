# ============================================================
# Лабораторная работа №9. Поведенческие паттерны.
# Вариант: Приложение «ИИ-ассистент с навыками».
# Паттерны: «Посредник» (Mediator), «Снимок» (Memento).
# Python 3.10+
# ============================================================

from abc import ABC, abstractmethod
from datetime import datetime
from typing import List, Optional


# ============================================================
# ПАТТЕРН «ПОСРЕДНИК» (Mediator)
# ============================================================

class Mediator(ABC):
    @abstractmethod
    def notify(self, sender: str, event: str, data: str) -> str: ...


class Colleague(ABC):
    """Базовый компонент, который общается только через посредника."""

    def __init__(self, mediator: Mediator):
        self.mediator = mediator

    @abstractmethod
    def name(self) -> str: ...


# ---------- Компоненты (коллеги) ----------

class CalculatorColleague(Colleague):
    def name(self) -> str:
        return "Калькулятор"

    def calculate(self, expr: str) -> str:
        return self.mediator.notify("calculator", "calc", expr)


class TimeColleague(Colleague):
    def name(self) -> str:
        return "Время"

    def now(self) -> str:
        return self.mediator.notify("time", "time", "")


class NoteColleague(Colleague):
    def name(self) -> str:
        return "Заметки"

    def add(self, text: str) -> str:
        return self.mediator.notify("notes", "note_add", text)

    def show(self) -> str:
        return self.mediator.notify("notes", "note_show", "")


class UnitColleague(Colleague):
    def name(self) -> str:
        return "Конвертер единиц"

    def convert(self, args: str) -> str:
        return self.mediator.notify("units", "convert", args)


class TranslateColleague(Colleague):
    def name(self) -> str:
        return "Переводчик"

    def translate(self, args: str) -> str:
        return self.mediator.notify("translate", "translate", args)


class WeatherColleague(Colleague):
    def name(self) -> str:
        return "Погода"

    def forecast(self, city: str) -> str:
        return self.mediator.notify("weather", "weather", city)


# ============================================================
# ПАТТЕРН «СНИМОК» (Memento)
# ============================================================

class AssistantMemento:
    """Снимок состояния: заметки + история запросов."""

    def __init__(self, notes: List[str], history: List[str]):
        self._notes = list(notes)
        self._history = list(history)
        self.timestamp = datetime.now().strftime("%H:%M:%S")

    def get_state(self):
        return list(self._notes), list(self._history)

    def __str__(self):
        return (f"Снимок от {self.timestamp}: "
                f"заметок {len(self._notes)}, записей истории {len(self._history)}")


class Caretaker:
    """Хранитель снимков: стек сохранений."""

    def __init__(self):
        self._mementos: List[AssistantMemento] = []

    def save(self, memento: AssistantMemento):
        self._mementos.append(memento)

    def undo(self) -> Optional[AssistantMemento]:
        if len(self._mementos) <= 1:
            return None
        self._mementos.pop()
        return self._mementos[-1]

    def last(self) -> Optional[AssistantMemento]:
        return self._mementos[-1] if self._mementos else None

    def count(self) -> int:
        return len(self._mementos)


# ============================================================
# КОНКРЕТНЫЙ ПОСРЕДНИК
# ============================================================

class AssistantMediator(Mediator):
    """Центральный посредник: хранит состояние и обрабатывает события."""

    _units = {
        ("км", "м"): 1000, ("м", "км"): 0.001,
        ("кг", "г"): 1000, ("г", "кг"): 0.001,
        ("ч", "мин"): 60, ("мин", "ч"): 1 / 60,
    }

    def __init__(self):
        self.notes: List[str] = []
        self.history: List[str] = []
        self.caretaker = Caretaker()
        self.caretaker.save(self.create_memento())  # стартовый снимок

    def create_memento(self) -> AssistantMemento:
        return AssistantMemento(self.notes, self.history)

    def restore(self, memento: AssistantMemento):
        self.notes, self.history = memento.get_state()

    def notify(self, sender: str, event: str, data: str) -> str:
        # Логируем событие в историю
        self.history.append(f"{datetime.now():%H:%M:%S} [{sender}] {event}: {data}")

        if event == "calc":
            allowed = set("0123456789+-*/(). ")
            if not set(data) <= allowed:
                return "Ошибка: допустимы только цифры и + - * / ( )."
            try:
                return f"Результат: {eval(data, {'__builtins__': {}}, {})}"
            except Exception as e:
                return f"Ошибка вычисления: {e}"

        if event == "time":
            return f"Сейчас: {datetime.now():%d.%m.%Y %H:%M:%S}"

        if event == "note_add":
            if not data.strip():
                return "Пустая заметка не сохранена."
            self.notes.append(f"[{datetime.now():%H:%M}] {data.strip()}")
            return f"Заметка сохранена (всего: {len(self.notes)})."

        if event == "note_show":
            if not self.notes:
                return "Заметок пока нет."
            return "Заметки:\n" + "\n".join(
                f"  {i+1}. {n}" for i, n in enumerate(self.notes))

        if event == "convert":
            parts = data.split()
            if len(parts) != 3:
                return "Формат: <число> <из> <в>, например: 10 км м"
            try:
                value = float(parts[0])
            except ValueError:
                return "Ошибка: первое значение должно быть числом."
            key = (parts[1].lower(), parts[2].lower())
            if key not in self._units:
                return f"Ошибка: не знаю перевод {parts[1]} -> {parts[2]}."
            return f"{value} {parts[1]} = {value * self._units[key]:g} {parts[2]}"

        if event == "translate":
            parts = data.rsplit(maxsplit=2)
            if len(parts) != 3:
                return "Формат: <текст> <из> <в>, например: Привет ru en"
            text, src, dst = parts
            return f"[{src}->{dst}] {text}"

        if event == "weather":
            city = data.strip() or "Москва"
            return f"Погода в {city}: ясно, 22°C"

        return f"Неизвестное событие: {event}"


# ---------- Клиент с меню ----------

class App:
    def __init__(self):
        self.mediator = AssistantMediator()
        # Коллеги знают только посредника, но не друг друга
        self.calc = CalculatorColleague(self.mediator)
        self.time = TimeColleague(self.mediator)
        self.notes = NoteColleague(self.mediator)
        self.units = UnitColleague(self.mediator)
        self.translate = TranslateColleague(self.mediator)
        self.weather = WeatherColleague(self.mediator)

    def run(self):
        print("========================================")
        print("   ИИ-ассистент с навыками (ЛР №9)")
        print("   Паттерны: Посредник + Снимок")
        print("========================================")

        while True:
            print("\n--- Меню ---")
            print("1. Калькулятор")
            print("2. Время")
            print("3. Заметки (добавить/показать)")
            print("4. Конвертер единиц")
            print("5. Переводчик")
            print("6. Погода")
            print("7. Сохранить снимок (Memento)")
            print("8. Откатиться к предыдущему снимку")
            print("9. Показать историю")
            print("0. Выход")
            choice = input("Ваш выбор: ").strip()

            if choice == "1":
                expr = input("Выражение: ").strip()
                print(self.calc.calculate(expr))
            elif choice == "2":
                print(self.time.now())
            elif choice == "3":
                text = input("Текст заметки (пусто — показать): ").strip()
                print(self.notes.add(text) if text else self.notes.show())
            elif choice == "4":
                raw = input("Введите: <число> <из> <в>: ").strip()
                print(self.units.convert(raw))
            elif choice == "5":
                raw = input("Введите: <текст> <из> <в>: ").strip()
                print(self.translate.translate(raw))
            elif choice == "6":
                city = input("Город: ").strip()
                print(self.weather.forecast(city))
            elif choice == "7":
                self.mediator.caretaker.save(self.mediator.create_memento())
                print(f"Снимок сохранён. Всего снимков: {self.mediator.caretaker.count()}")
            elif choice == "8":
                m = self.mediator.caretaker.undo()
                if m is None:
                    print("Нечего откатывать (нет предыдущего снимка).")
                else:
                    self.mediator.restore(m)
                    print(f"Откат к снимку: {m}")
            elif choice == "9":
                if not self.mediator.history:
                    print("История пуста.")
                else:
                    print("--- История событий ---")
                    for i, h in enumerate(self.mediator.history, 1):
                        print(f"  {i}) {h}")
            elif choice == "0":
                break
            else:
                print("! Нет такого пункта.")

        print("Система завершена.")


if __name__ == "__main__":
    App().run()