# ============================================================
# Лабораторная работа №11. Поведенческие паттерны.
# Вариант: Приложение «ИИ-ассистент с навыками».
# Паттерны: «Стратегия» (Strategy), «Шаблонный метод» (Template Method).
# Python 3.10+
# ============================================================

from abc import ABC, abstractmethod
from datetime import datetime
from typing import Optional


# ============================================================
# ПАТТЕРН «СТРАТЕГИЯ» (Strategy)
# ============================================================

class ResponseStrategy(ABC):
    """Стратегия форматирования ответа."""

    name: str = "Стиль"

    @abstractmethod
    def format(self, skill_name: str, result: str) -> str: ...


class BriefStrategy(ResponseStrategy):
    name = "Краткий"

    def format(self, skill_name: str, result: str) -> str:
        return result


class DetailedStrategy(ResponseStrategy):
    name = "Подробный"

    def format(self, skill_name: str, result: str) -> str:
        return (f"Навык «{skill_name}» выполнен.\n"
                f"Результат: {result}\n"
                f"Время: {datetime.now():%H:%M:%S}")


class FunnyStrategy(ResponseStrategy):
    name = "Шутливый"

    def format(self, skill_name: str, result: str) -> str:
        return f"😄 {skill_name} говорит: {result} (и это отлично!)"


# ============================================================
# ПАТТЕРН «ШАБЛОННЫЙ МЕТОД» (Template Method)
# ============================================================

class Skill(ABC):
    name: str = "Навык"
    description: str = ""

    def execute(self, args: str) -> str:
        """Шаблонный метод: фиксированный порядок шагов."""
        # 1. Проверка аргументов
        error = self.validate(args)
        if error is not None:
            return f"Ошибка: {error}"

        # 2. Выполнение (переопределяется)
        result = self.do_execute(args)

        # 3. Постобработка (переопределяется при необходимости)
        return self.after(result)

    # Шаги, которые переопределяют наследники
    @abstractmethod
    def validate(self, args: str) -> Optional[str]:
        """Вернуть текст ошибки или None, если аргументы корректны."""
        ...

    @abstractmethod
    def do_execute(self, args: str) -> str: ...

    def after(self, result: str) -> str:
        """Хук: по умолчанию ничего не делает."""
        return result


# ---------- Конкретные навыки ----------

class CalculatorSkill(Skill):
    name = "Калькулятор"
    description = "Вычислить выражение, например: 2+3*4"

    def validate(self, args: str) -> Optional[str]:
        if not args.strip():
            return "пустое выражение"
        allowed = set("0123456789+-*/(). ")
        if not set(args) <= allowed:
            return "допустимы только цифры и + - * / ( )."
        return None

    def do_execute(self, args: str) -> str:
        try:
            return str(eval(args, {"__builtins__": {}}, {}))
        except Exception as e:
            return f"ошибка вычисления: {e}"


class TimeSkill(Skill):
    name = "Время"
    description = "Показать текущее время"

    def validate(self, args: str) -> Optional[str]:
        return None  # аргументы не нужны

    def do_execute(self, args: str) -> str:
        return datetime.now().strftime("%d.%m.%Y %H:%M:%S")


class UnitConverterSkill(Skill):
    name = "Конвертер единиц"
    description = "Перевести единицы, например: 10 км м"

    _units = {
        ("км", "м"): 1000, ("м", "км"): 0.001,
        ("кг", "г"): 1000, ("г", "кг"): 0.001,
        ("ч", "мин"): 60, ("мин", "ч"): 1 / 60,
    }

    def validate(self, args: str) -> Optional[str]:
        parts = args.split()
        if len(parts) != 3:
            return "формат: <число> <из> <в>, например: 10 км м"
        try:
            float(parts[0])
        except ValueError:
            return "первое значение должно быть числом"
        return None

    def do_execute(self, args: str) -> str:
        value_s, src, dst = args.split()
        value = float(value_s)
        factor = self._units.get((src.lower(), dst.lower()))
        if factor is None:
            return f"не знаю перевод {src} -> {dst}"
        return f"{value} {src} = {value * factor:g} {dst}"

    def after(self, result: str) -> str:
        if result.startswith("не знаю"):
            return result  # ошибку не украшаем
        return f"✅ {result}"


class NoteSkill(Skill):
    name = "Заметки"
    description = "Сохранить заметку: текст"

    def __init__(self):
        self.notes = []

    def validate(self, args: str) -> Optional[str]:
        return None

    def do_execute(self, args: str) -> str:
        if not args.strip():
            if not self.notes:
                return "заметок пока нет"
            return "\n".join(f"{i+1}. {n}" for i, n in enumerate(self.notes))
        self.notes.append(f"[{datetime.now():%H:%M}] {args.strip()}")
        return f"заметка сохранена (всего: {len(self.notes)})"


class WeatherSkill(Skill):
    name = "Погода"
    description = "Показать погоду: город"

    def validate(self, args: str) -> Optional[str]:
        return None

    def do_execute(self, args: str) -> str:
        city = args.strip() or "Москва"
        return f"в {city}: ясно, 22°C"


# ---------- Ассистент ----------

class Assistant:
    def __init__(self, strategy: ResponseStrategy):
        self.strategy = strategy
        self.skills = [
            CalculatorSkill(),
            TimeSkill(),
            UnitConverterSkill(),
            NoteSkill(),
            WeatherSkill(),
        ]

    def set_strategy(self, strategy: ResponseStrategy):
        self.strategy = strategy

    def process(self, command: str) -> str:
        if not command.strip():
            return "Пустая команда."
        for skill in self.skills:
            if command.lower().startswith(skill.name.lower()):
                args = command[len(skill.name):].strip()
                raw = skill.execute(args)   # шаблонный метод
                return self.strategy.format(skill.name, raw)  # стратегия
        return "Не понял команду."


# ---------- Клиент с меню ----------

STRATEGIES = {
    "1": ("Краткий", BriefStrategy),
    "2": ("Подробный", DetailedStrategy),
    "3": ("Шутливый", FunnyStrategy),
}


class App:
    def __init__(self):
        self.assistant = Assistant(BriefStrategy())

    def run(self):
        print("========================================")
        print("   ИИ-ассистент с навыками (ЛР №11)")
        print("   Паттерны: Стратегия + Шаблонный метод")
        print("========================================")
        print("Команды: калькулятор ..., время, заметки ...,")
        print("         конвертер единиц ..., погода ...")
        print("         'выход' — завершение.\n")

        while True:
            print(f"Текущий стиль: {self.assistant.strategy.name}")
            print("Меню: 1. Краткий  2. Подробный  3. Шутливый  0. Выход")
            print("Или введите команду (например: калькулятор 2+3*4)")
            cmd = input("> ").strip()

            if cmd in STRATEGIES:
                name, cls = STRATEGIES[cmd]
                self.assistant.set_strategy(cls())
                print(f"Стиль переключён на «{name}».")
            elif cmd.lower() in ("выход", "exit", "quit"):
                break
            elif not cmd:
                continue
            else:
                print(self.assistant.process(cmd))

        print("Система завершена.")


if __name__ == "__main__":
    App().run()