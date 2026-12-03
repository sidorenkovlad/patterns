# ============================================================
# Лабораторная работа №6. Структурные паттерны.
# Вариант: Приложение «ИИ-ассистент с навыками».
# Паттерн: «Заместитель» (Proxy).
# Python 3.10+
# ============================================================

from abc import ABC, abstractmethod
from datetime import datetime
from typing import List, Optional


# ---------- Базовый навык ----------

class Skill(ABC):
    name: str = "Навык"
    description: str = ""

    @abstractmethod
    def execute(self, args: str) -> str: ...


# ---------- Обычные навыки ----------

class CalculatorSkill(Skill):
    name = "Калькулятор"
    description = "Вычислить выражение, например: 2+3*4"

    def execute(self, args: str) -> str:
        allowed = set("0123456789+-*/(). ")
        if not set(args) <= allowed:
            return "Ошибка: допустимы только цифры и + - * / ( )."
        try:
            return f"Результат: {eval(args, {'__builtins__': {}}, {})}"
        except Exception as e:
            return f"Ошибка вычисления: {e}"


class TimeSkill(Skill):
    name = "Время"
    description = "Показать текущее время и дату"

    def execute(self, args: str) -> str:
        return f"Сейчас: {datetime.now():%d.%m.%Y %H:%M:%S}"


class NoteSkill(Skill):
    name = "Заметки"
    description = "Сохранить заметку: текст заметки"

    def __init__(self):
        self.notes: List[str] = []

    def execute(self, args: str) -> str:
        if not args.strip():
            if not self.notes:
                return "Заметок пока нет."
            return "Заметки:\n" + "\n".join(
                f"  {i+1}. {n}" for i, n in enumerate(self.notes))
        self.notes.append(f"[{datetime.now():%H:%M}] {args.strip()}")
        return f"Заметка сохранена (всего: {len(self.notes)})."


class UnitConverterSkill(Skill):
    name = "Конвертер единиц"
    description = "Перевести единицы, например: 10 км м"

    _units = {
        ("км", "м"): 1000, ("м", "км"): 0.001,
        ("кг", "г"): 1000, ("г", "кг"): 0.001,
        ("ч", "мин"): 60, ("мин", "ч"): 1 / 60,
    }

    def execute(self, args: str) -> str:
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


class WeatherSkill(Skill):
    name = "Погода"
    description = "Показать погоду в городе, например: Москва"

    def execute(self, args: str) -> str:
        city = args.strip() or "Москва"
        return f"Погода в {city}: ясно, 22°C"


# ---------- «Тяжёлый» навык перевода ----------

class RealTranslatorSkill(Skill):
    """Настоящий переводчик. Считается «тяжёлым»: создаётся долго."""

    name = "Переводчик"
    description = "Перевести текст, например: Привет en ru"

    def __init__(self):
        # Имитация «тяжёлой» инициализации
        print("[RealTranslator] Инициализация словаря... (это долго)")
        self._dictionary = {
            ("привет", "ru", "en"): "hello",
            ("hello", "en", "ru"): "привет",
        }

    def execute(self, args: str) -> str:
        parts = args.rsplit(maxsplit=2)
        if len(parts) != 3:
            return "Формат: <текст> <из> <в>, например: Привет ru en"
        text, src, dst = parts
        key = (text.lower(), src.lower(), dst.lower())
        translated = self._dictionary.get(key, f"[{src}->{dst}] {text}")
        return translated


# ============================================================
# ПАТТЕРН «ЗАМЕСТИТЕЛЬ» (Proxy)
# ============================================================

class TranslatorProxy(Skill):
    """Заместитель: ленивая инициализация + учёт вызовов + лимит."""

    name = "Переводчик"
    description = "Перевести текст (через заместитель), например: Привет ru en"

    def __init__(self, max_calls: int = 5):
        self._real: Optional[RealTranslatorSkill] = None
        self._calls = 0
        self._max_calls = max_calls

    def _get_real(self) -> RealTranslatorSkill:
        if self._real is None:
            print("[Proxy] Первый вызов — создаю настоящий переводчик.")
            self._real = RealTranslatorSkill()
        return self._real

    def execute(self, args: str) -> str:
        # Контроль доступа: лимит вызовов
        if self._calls >= self._max_calls:
            return (f"[Proxy] Лимит вызовов ({self._max_calls}) исчерпан. "
                    f"Переводчик временно недоступен.")
        self._calls += 1
        print(f"[Proxy] Вызов №{self._calls} из {self._max_calls}")

        # Ленивая инициализация
        real = self._get_real()

        # Делегирование
        result = real.execute(args)

        # Дополнительное поведение: логирование
        print(f"[Proxy] Перевод выполнен: {result!r}")
        return result

    def calls_info(self) -> str:
        return f"Вызовов переводчика: {self._calls} из {self._max_calls}"


# ---------- Ассистент ----------

class Assistant:
    def __init__(self, name: str, skills: List[Skill]):
        self.name = name
        self.skills = skills

    def __str__(self):
        lines = [f"Ассистент «{self.name}»", "  Навыки:"]
        for s in self.skills:
            lines.append(f"    - {s.name}: {s.description}")
        return "\n".join(lines)

    def process(self, command: str) -> str:
        if not command.strip():
            return "Пустая команда."
        if command.strip().lower() in ("help", "помощь"):
            return "Доступные навыки:\n" + "\n".join(
                f"  - {s.name}: {s.description}" for s in self.skills)
        for s in self.skills:
            if command.lower().startswith(s.name.lower()):
                return s.execute(command[len(s.name):].strip())
        return "Не понял команду. Введите 'помощь' для списка навыков."


# ---------- Клиент с меню ----------

def build_assistant() -> Assistant:
    return Assistant("Умный ассистент", [
        CalculatorSkill(),
        TimeSkill(),
        NoteSkill(),
        UnitConverterSkill(),
        TranslatorProxy(max_calls=5),   # заместитель вместо настоящего переводчика
        WeatherSkill(),
    ])


class App:
    def __init__(self):
        self.assistant = build_assistant()
        self.proxy = next(s for s in self.assistant.skills
                          if isinstance(s, TranslatorProxy))

    def run(self):
        print("========================================")
        print("   ИИ-ассистент с навыками (ЛР №6)")
        print("   Паттерн: Заместитель (Proxy)")
        print("========================================")
        print(self.assistant)

        while True:
            print("\n--- Меню ---")
            print("1. Поработать с ассистентом")
            print("2. Показать статистику переводчика (Proxy)")
            print("0. Выход")
            choice = input("Ваш выбор: ").strip()

            if choice == "1":
                self.work()
            elif choice == "2":
                print(self.proxy.calls_info())
            elif choice == "0":
                break
            else:
                print("! Нет такого пункта.")

        print("Система завершена.")

    def work(self):
        a = self.assistant
        print(f"{a.name}: готов к работе.")
        print("Введите 'помощь' для списка навыков, 'выход' для возврата в меню.")
        while True:
            cmd = input("> ").strip()
            if cmd.lower() in ("выход", "exit", "quit"):
                break
            if not cmd:
                continue
            print(a.process(cmd))


if __name__ == "__main__":
    App().run()