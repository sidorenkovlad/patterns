# ============================================================
# Лабораторная работа №4. Структурные паттерны.
# Вариант: Приложение «ИИ-ассистент с навыками».
# Паттерны: «Компоновщик» (Composite), «Декоратор» (Decorator).
# Python 3.10+
# ============================================================

from abc import ABC, abstractmethod
from datetime import datetime
from typing import List


# ---------- Базовый компонент ----------

class Skill(ABC):
    name: str = "Навык"
    description: str = ""

    @abstractmethod
    def execute(self, args: str) -> str: ...


# ---------- Листья: обычные навыки ----------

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


class TranslatorSkill(Skill):
    name = "Переводчик"
    description = "Перевести текст, например: Привет en ru"

    def execute(self, args: str) -> str:
        parts = args.rsplit(maxsplit=2)
        if len(parts) != 3:
            return "Формат: <текст> <из> <в>, например: Привет en ru"
        text, src, dst = parts
        return f"[{src}->{dst}] {text}"


class WeatherSkill(Skill):
    name = "Погода"
    description = "Показать погоду в городе, например: Москва"

    def execute(self, args: str) -> str:
        city = args.strip() or "Москва"
        return f"Погода в {city}: ясно, 22°C"


# ============================================================
# ПАТТЕРН «КОМПОНОВЩИК» (Composite)
# ============================================================

class SkillGroup(Skill):
    """Группа навыков. Сама является навыком (лист и контейнер — одно и то же)."""

    def __init__(self, name: str, description: str = ""):
        self.name = name
        self.description = description or f"Группа навыков: {name}"
        self.children: List[Skill] = []

    def add(self, skill: Skill):
        self.children.append(skill)

    def remove(self, skill: Skill):
        self.children.remove(skill)

    def execute(self, args: str) -> str:
        if not self.children:
            return f"Группа «{self.name}» пуста."
        # Выполняем все дочерние навыки по очереди
        results = []
        for child in self.children:
            # Для группы передаём аргументы каждому ребёнку
            results.append(f"[{child.name}] {child.execute(args)}")
        return "\n".join(results)

    def show(self, indent: int = 0) -> str:
        """Показать дерево навыков (для меню)."""
        lines = ["  " * indent + f"- {self.name} ({len(self.children)} элементов)"]
        for child in self.children:
            if isinstance(child, SkillGroup):
                lines.append(child.show(indent + 1))
            else:
                lines.append("  " * (indent + 1) + f"- {child.name}: {child.description}")
        return "\n".join(lines)


# ============================================================
# ПАТТЕРН «ДЕКОРАТОР» (Decorator)
# ============================================================

class SkillDecorator(Skill):
    """Базовый декоратор: оборачивает навык и делегирует ему выполнение."""

    def __init__(self, wrapped: Skill):
        self.wrapped = wrapped
        self.name = wrapped.name
        self.description = wrapped.description

    def execute(self, args: str) -> str:
        return self.wrapped.execute(args)


class LoggingDecorator(SkillDecorator):
    """Добавляет запись в консоль до и после выполнения навыка."""

    def execute(self, args: str) -> str:
        print(f"[DECORATOR] Вызов «{self.wrapped.name}» с аргументами: {args!r}")
        result = self.wrapped.execute(args)
        print(f"[DECORATOR] «{self.wrapped.name}» вернул: {result.splitlines()[0]}")
        return result


class PoliteDecorator(SkillDecorator):
    """Добавляет вежливое обрамление к ответу навыка."""

    def execute(self, args: str) -> str:
        result = self.wrapped.execute(args)
        return f"С удовольствием помогу!\n{result}\nХорошего дня!"


class UpperCaseDecorator(SkillDecorator):
    """Переводит ответ навыка в верхний регистр (демонстрация)."""

    def execute(self, args: str) -> str:
        return self.wrapped.execute(args).upper()


# ---------- Ассистент ----------

class Assistant:
    def __init__(self, name: str, skills: List[Skill]):
        self.name = name
        self.skills = skills

    def __str__(self):
        lines = [f"Ассистент «{self.name}»", "  Навыки:"]
        for s in self.skills:
            if isinstance(s, SkillGroup):
                lines.append(s.show(1))
            else:
                lines.append(f"    - {s.name}: {s.description}")
        return "\n".join(lines)

    def process(self, command: str) -> str:
        if not command.strip():
            return "Пустая команда."
        if command.strip().lower() in ("help", "помощь"):
            lines = ["Доступные навыки:"]
            for s in self.skills:
                if isinstance(s, SkillGroup):
                    lines.append(s.show(1))
                else:
                    lines.append(f"  - {s.name}: {s.description}")
            return "\n".join(lines)

        for s in self.skills:
            if isinstance(s, SkillGroup):
                if command.lower().startswith(s.name.lower()):
                    return s.execute(command[len(s.name):].strip())
                # Ищем внутри группы
                for child in s.children:
                    if command.lower().startswith(child.name.lower()):
                        return child.execute(command[len(child.name):].strip())
            elif command.lower().startswith(s.name.lower()):
                return s.execute(command[len(s.name):].strip())
        return "Не понял команду. Введите 'помощь' для списка навыков."


# ---------- Клиент с меню ----------

def build_assistant() -> Assistant:
    """Собираем ассистента с группами и декораторами."""
    # Обычные навыки
    calc = CalculatorSkill()
    time = TimeSkill()
    notes = NoteSkill()
    converter = UnitConverterSkill()
    translator = TranslatorSkill()
    weather = WeatherSkill()

    # Декораторы: логируем калькулятор, вежливость — для погоды
    calc_logged = LoggingDecorator(calc)
    weather_polite = PoliteDecorator(weather)
    notes_logged = LoggingDecorator(notes)

    # Группы (Composite)
    home_group = SkillGroup("Бытовые навыки", "Погода, заметки, конвертер")
    home_group.add(weather_polite)
    home_group.add(notes_logged)
    home_group.add(converter)

    study_group = SkillGroup("Учебные навыки", "Калькулятор, переводчик, время")
    study_group.add(calc_logged)
    study_group.add(translator)
    study_group.add(time)

    return Assistant("Умный ассистент", [home_group, study_group])


class App:
    def __init__(self):
        self.assistant = build_assistant()

    def run(self):
        print("========================================")
        print("   ИИ-ассистент с навыками (ЛР №4)")
        print("========================================")
        print(self.assistant)

        while True:
            print("\n--- Меню ---")
            print("1. Показать дерево навыков")
            print("2. Поработать с ассистентом")
            print("0. Выход")
            choice = input("Ваш выбор: ").strip()

            if choice == "1":
                print(self.assistant)
            elif choice == "2":
                self.work()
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
            result = a.process(cmd)
            print(result)


if __name__ == "__main__":
    App().run()