# ============================================================
# Лабораторная работа №10. Поведенческие паттерны.
# Вариант: Приложение «ИИ-ассистент с навыками».
# Паттерны: «Наблюдатель» (Observer), «Состояние» (State).
# Python 3.10+
# ============================================================

from abc import ABC, abstractmethod
from datetime import datetime
from typing import List


# ============================================================
# ПАТТЕРН «НАБЛЮДАТЕЛЬ» (Observer)
# ============================================================

class Observer(ABC):
    @abstractmethod
    def update(self, event: str, data: str): ...


class Subject(ABC):
    @abstractmethod
    def attach(self, observer: Observer): ...
    @abstractmethod
    def detach(self, observer: Observer): ...
    @abstractmethod
    def notify(self, event: str, data: str): ...


class EventBus(Subject):
    """Шина событий: рассылает уведомления всем подписчикам."""

    def __init__(self):
        self._observers: List[Observer] = []

    def attach(self, observer: Observer):
        self._observers.append(observer)

    def detach(self, observer: Observer):
        if observer in self._observers:
            self._observers.remove(observer)

    def notify(self, event: str, data: str):
        for obs in self._observers:
            obs.update(event, data)


# ---------- Конкретные наблюдатели ----------

class LoggerObserver(Observer):
    def __init__(self):
        self.log: List[str] = []

    def update(self, event: str, data: str):
        entry = f"[{datetime.now():%H:%M:%S}] {event}: {data}"
        self.log.append(entry)
        print(f"[LOG] {entry}")


class CounterObserver(Observer):
    def __init__(self):
        self.counts: dict = {}

    def update(self, event: str, data: str):
        self.counts[event] = self.counts.get(event, 0) + 1

    def report(self) -> str:
        if not self.counts:
            return "Счётчик: событий не было."
        return "Счётчик: " + ", ".join(f"{k}={v}" for k, v in self.counts.items())


class StatsObserver(Observer):
    def __init__(self):
        self.total = 0

    def update(self, event: str, data: str):
        self.total += 1

    def report(self) -> str:
        return f"Статистика: всего событий — {self.total}"


# ============================================================
# ПАТТЕРН «СОСТОЯНИЕ» (State)
# ============================================================

class AssistantState(ABC):
    name: str = "Состояние"

    @abstractmethod
    def handle(self, assistant: "Assistant", command: str) -> str: ...


class IdleState(AssistantState):
    name = "Готов"

    def handle(self, assistant: "Assistant", command: str) -> str:
        # В простое принимаем команды
        return assistant.process_in_idle(command)


class BusyState(AssistantState):
    name = "Занят"

    def handle(self, assistant: "Assistant", command: str) -> str:
        return "Ассистент занят выполнением задачи. Подождите..."

    def finish(self, assistant: "Assistant"):
        assistant.set_state(IdleState())


class ErrorState(AssistantState):
    name = "Ошибка"

    def __init__(self, reason: str = "неизвестная ошибка"):
        self.reason = reason

    def handle(self, assistant: "Assistant", command: str) -> str:
        if command.lower() in ("исправить", "reset", "сброс"):
            assistant.set_state(IdleState())
            return "Ошибка сброшена. Ассистент снова готов."
        return f"Ассистент в состоянии ошибки: {self.reason}. Введите 'исправить' для сброса."


# ============================================================
# АССИСТЕНТ
# ============================================================

class Assistant:
    _units = {
        ("км", "м"): 1000, ("м", "км"): 0.001,
        ("кг", "г"): 1000, ("г", "кг"): 0.001,
        ("ч", "мин"): 60, ("мин", "ч"): 1 / 60,
    }

    def __init__(self):
        self.state: AssistantState = IdleState()
        self.bus = EventBus()
        self.logger = LoggerObserver()
        self.counter = CounterObserver()
        self.stats = StatsObserver()
        self.bus.attach(self.logger)
        self.bus.attach(self.counter)
        self.bus.attach(self.stats)
        self.notes: List[str] = []

    def set_state(self, state: AssistantState):
        self.state = state
        self.bus.notify("state_change", state.name)

    def process(self, command: str) -> str:
        # Делегируем состояние
        return self.state.handle(self, command)

    def process_in_idle(self, command: str) -> str:
        if not command.strip():
            return "Пустая команда."
        low = command.lower()
        if low.startswith("калькулятор"):
            return self._calc(command[len("калькулятор"):].strip())
        if low.startswith("время"):
            return self._time()
        if low.startswith("заметки"):
            return self._notes(command[len("заметки"):].strip())
        if low.startswith("конвертер единиц"):
            return self._convert(command[len("конвертер единиц"):].strip())
        if low.startswith("переводчик"):
            return self._translate(command[len("переводчик"):].strip())
        if low.startswith("погода"):
            return self._weather(command[len("погода"):].strip())
        if low.startswith("задача"):
            self.set_state(BusyState())
            return "Задача принята. Ассистент занят..."
        if low.startswith("сломать"):
            self.set_state(ErrorState("тестовая ошибка"))
            return "Ассистент перешёл в состояние ошибки."
        return "Не понял команду. Введите 'помощь'."

    def _calc(self, expr: str) -> str:
        self.bus.notify("calc", expr)
        allowed = set("0123456789+-*/(). ")
        if not set(expr) <= allowed:
            return "Ошибка: допустимы только цифры и + - * / ( )."
        try:
            return f"Результат: {eval(expr, {'__builtins__': {}}, {})}"
        except Exception as e:
            return f"Ошибка вычисления: {e}"

    def _time(self) -> str:
        self.bus.notify("time", "")
        return f"Сейчас: {datetime.now():%d.%m.%Y %H:%M:%S}"

    def _notes(self, text: str) -> str:
        if not text.strip():
            if not self.notes:
                return "Заметок пока нет."
            return "Заметки:\n" + "\n".join(f"  {i+1}. {n}" for i, n in enumerate(self.notes))
        self.notes.append(f"[{datetime.now():%H:%M}] {text.strip()}")
        self.bus.notify("note_add", text.strip())
        return f"Заметка сохранена (всего: {len(self.notes)})."

    def _convert(self, args: str) -> str:
        self.bus.notify("convert", args)
        parts = args.split()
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

    def _translate(self, args: str) -> str:
        self.bus.notify("translate", args)
        parts = args.rsplit(maxsplit=2)
        if len(parts) != 3:
            return "Формат: <текст> <из> <в>, например: Привет ru en"
        text, src, dst = parts
        return f"[{src}->{dst}] {text}"

    def _weather(self, city: str) -> str:
        self.bus.notify("weather", city)
        city = city.strip() or "Москва"
        return f"Погода в {city}: ясно, 22°C"


# ---------- Клиент с меню ----------

class App:
    def __init__(self):
        self.assistant = Assistant()

    def run(self):
        print("========================================")
        print("   ИИ-ассистент с навыками (ЛР №10)")
        print("   Паттерны: Наблюдатель + Состояние")
        print("========================================")
        print("Команды: калькулятор ..., время, заметки ...,")
        print("         конвертер единиц ..., переводчик ..., погода ...")
        print("         задача — перейти в 'Занят', сломать — в 'Ошибка',")
        print("         исправить — сбросить ошибку.")
        print("         выход — завершение.\n")

        while True:
            cmd = input("> ").strip()
            if cmd.lower() in ("выход", "exit", "quit"):
                break
            if not cmd:
                continue
            print(self.assistant.process(cmd))

        print("\n--- Итоги ---")
        print(self.assistant.counter.report())
        print(self.assistant.stats.report())
        print("Система завершена.")


if __name__ == "__main__":
    App().run()