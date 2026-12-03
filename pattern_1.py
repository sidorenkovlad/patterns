# ============================================================
# Лабораторная работа №1. Порождающие паттерны.
# Вариант: Приложение «ИИ-ассистент с навыками».
# Паттерны: «Строитель» (Builder), «Одиночка» (Singleton).
# Python 3.10+
# ============================================================

import random
import string
from abc import ABC, abstractmethod
from datetime import datetime
from typing import List, Optional


# ---------- Навыки (реальные функции) ----------

class Skill(ABC):
    name: str = "Навык"
    description: str = ""

    @abstractmethod
    def execute(self, args: str) -> str: ...


class CalculatorSkill(Skill):
    name = "Калькулятор"
    description = "Вычислить выражение, например: 2+3*4"

    def execute(self, args: str) -> str:
        allowed = set("0123456789+-*/(). ")
        if not set(args) <= allowed:
            return "Ошибка: допустимы только цифры и + - * / ( )."
        try:
            result = eval(args, {"__builtins__": {}}, {})
            return f"Результат: {result}"
        except Exception as e:
            return f"Ошибка вычисления: {e}"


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


class PasswordGeneratorSkill(Skill):
    name = "Генератор паролей"
    description = "Сгенерировать пароль, например: 12"

    def execute(self, args: str) -> str:
        try:
            length = int(args.strip()) if args.strip() else 12
        except ValueError:
            return "Ошибка: укажите длину числом."
        if not (4 <= length <= 64):
            return "Ошибка: длина должна быть от 4 до 64."
        alphabet = string.ascii_letters + string.digits + "!@#$%^&*"
        password = "".join(random.choice(alphabet) for _ in range(length))
        return f"Пароль ({length} симв.): {password}"


class NoteSkill(Skill):
    name = "Заметки"
    description = "Сохранить заметку: текст заметки"

    def __init__(self):
        self.notes: List[str] = []

    def execute(self, args: str) -> str:
        if not args.strip():
            if not self.notes:
                return "Заметок пока нет."
            return "Заметки:\n" + "\n".join(f"  {i+1}. {n}" for i, n in enumerate(self.notes))
        self.notes.append(f"[{datetime.now():%H:%M}] {args.strip()}")
        return f"Заметка сохранена (всего: {len(self.notes)})."


class CurrencyConverterSkill(Skill):
    name = "Конвертер валют"
    description = "Перевести валюту, например: 100 USD RUB"

    _rates = {("USD", "RUB"): 90.0, ("RUB", "USD"): 1 / 90.0,
              ("EUR", "RUB"): 100.0, ("RUB", "EUR"): 1 / 100.0,
              ("USD", "EUR"): 0.9, ("EUR", "USD"): 1 / 0.9}

    def execute(self, args: str) -> str:
        parts = args.upper().split()
        if len(parts) != 3:
            return "Формат: <сумма> <из> <в>, например: 100 USD RUB"
        try:
            amount = float(parts[0])
        except ValueError:
            return "Ошибка: сумма должна быть числом."
        key = (parts[1], parts[2])
        if key not in self._rates:
            return f"Ошибка: нет курса {parts[1]} -> {parts[2]}."
        return f"{amount} {parts[1]} = {amount * self._rates[key]:.2f} {parts[2]}"


class TimeSkill(Skill):
    name = "Время"
    description = "Показать текущее время и дату"

    def execute(self, args: str) -> str:
        return f"Сейчас: {datetime.now():%d.%m.%Y %H:%M:%S}"


# ---------- Продукт ----------

class Assistant:
    def __init__(self, name: str, style: str, skills: List[Skill]):
        self.name = name
        self.style = style
        self.skills = skills

    def __str__(self):
        lines = [f"Ассистент «{self.name}» (стиль: {self.style})",
                 "  Навыки:"]
        for s in self.skills:
            lines.append(f"    - {s.name}: {s.description}")
        return "\n".join(lines)

    def greet(self) -> str:
        if self.style == "Дружелюбный":
            return f"Привет! Я {self.name}. Чем помочь?"
        if self.style == "Строгий":
            return f"{self.name} на связи. Введите команду."
        return f"{self.name}: готов к работе."

    def process(self, command: str) -> str:
        if not command.strip():
            return "Пустая команда."
        if command.strip().lower() in ("help", "помощь"):
            return "Доступные навыки:\n" + "\n".join(
                f"  - {s.name}: {s.description}" for s in self.skills)
        for s in self.skills:
            if command.lower().startswith(s.name.lower()):
                args = command[len(s.name):].strip()
                return s.execute(args)
        return "Не понял команду. Введите 'помощь' для списка навыков."


# ---------- Одиночка (Singleton) ----------

class AssistantLogger:
    _instance: Optional["AssistantLogger"] = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._log = []
        return cls._instance

    @classmethod
    def get_instance(cls) -> "AssistantLogger":
        return cls()

    def log(self, message: str):
        self._log.append(message)
        print(f"[LOG] {message}")

    def print_full_log(self):
        print("\n=== Полный лог системы ===")
        if not self._log:
            print("(пусто)")
            return
        for entry in self._log:
            print(entry)


# ---------- Строитель ----------

class AssistantBuilder(ABC):
    @abstractmethod
    def build_name(self, name: str): ...
    @abstractmethod
    def build_style(self, style: str): ...
    @abstractmethod
    def build_skills(self, skills: List[Skill]): ...
    @abstractmethod
    def get_result(self) -> Assistant: ...


class StandardAssistantBuilder(AssistantBuilder):
    def __init__(self):
        self.name = None
        self.style = None
        self.skills = None

    def build_name(self, name): self.name = name
    def build_style(self, style): self.style = style
    def build_skills(self, skills): self.skills = skills

    def get_result(self) -> Assistant:
        return Assistant(self.name, self.style, self.skills)


# ---------- Директор ----------

class AssistantDirector:
    def __init__(self, builder: AssistantBuilder):
        self.builder = builder

    def construct_home(self) -> Assistant:
        self.builder.build_name("Домашний помощник")
        self.builder.build_style("Дружелюбный")
        self.builder.build_skills([
            TimeSkill(), NoteSkill(), UnitConverterSkill(), CurrencyConverterSkill()
        ])
        return self.builder.get_result()

    def construct_study(self) -> Assistant:
        self.builder.build_name("Учебный ассистент")
        self.builder.build_style("Нейтральный")
        self.builder.build_skills([
            CalculatorSkill(), UnitConverterSkill(), TimeSkill(), NoteSkill()
        ])
        return self.builder.get_result()

    def construct_security(self) -> Assistant:
        self.builder.build_name("Секьюрити-ассистент")
        self.builder.build_style("Строгий")
        self.builder.build_skills([
            PasswordGeneratorSkill(), TimeSkill()
        ])
        return self.builder.get_result()


# ---------- Клиент с меню ----------

ALL_SKILLS = {
    "1": ("Калькулятор", CalculatorSkill),
    "2": ("Конвертер единиц", UnitConverterSkill),
    "3": ("Генератор паролей", PasswordGeneratorSkill),
    "4": ("Заметки", NoteSkill),
    "5": ("Конвертер валют", CurrencyConverterSkill),
    "6": ("Время", TimeSkill),
}


class App:
    def __init__(self):
        self.logger = AssistantLogger.get_instance()
        self.assistants: List[Assistant] = []

    def run(self):
        print("========================================")
        print("   ИИ-ассистент с навыками (ЛР №1)")
        print("========================================")
        self.logger.log("Система запущена")

        while True:
            print(f"\nВсего ассистентов: {len(self.assistants)}")
            print("--- Меню ---")
            print("1. Собрать по шаблону (Director)")
            print("2. Собрать вручную (Builder)")
            print("3. Показать всех ассистентов")
            print("4. Поработать с ассистентом (выполнить команды)")
            print("5. Показать полный лог (Singleton)")
            print("0. Выход")
            choice = input("Ваш выбор: ").strip()

            if choice == "1": self.build_by_template()
            elif choice == "2": self.build_manually()
            elif choice == "3": self.show_assistants()
            elif choice == "4": self.work_with_assistant()
            elif choice == "5": self.logger.print_full_log()
            elif choice == "0": break
            else: print("! Нет такого пункта.")

        print("Система завершена.")

    def build_by_template(self):
        print("Шаблоны: 1. Домашний  2. Учебный  3. Секьюрити")
        c = input("Выбор: ").strip()
        builder = StandardAssistantBuilder()
        director = AssistantDirector(builder)

        if c == "1": a = director.construct_home()
        elif c == "2": a = director.construct_study()
        elif c == "3": a = director.construct_security()
        else: print("! Неверный выбор."); return

        self.assistants.append(a)
        self.logger.log(f"Создан по шаблону: {a.name}")
        print(a)

    def build_manually(self):
        print("Пошаговая сборка (Builder):")
        b = StandardAssistantBuilder()
        b.build_name(input("Имя: ").strip() or "Мой ассистент")
        b.build_style(input("Стиль (Нейтральный/Дружелюбный/Строгий): ").strip() or "Нейтральный")

        print("Доступные навыки:")
        for k, (name, _) in ALL_SKILLS.items():
            print(f"  {k}. {name}")
        chosen = input("Номера навыков через запятую: ").split(",")
        skills = [ALL_SKILLS[c.strip()][1]() for c in chosen
                  if c.strip() in ALL_SKILLS]
        if not skills:
            print("! Не выбрано ни одного навыка."); return

        b.build_skills(skills)
        a = b.get_result()
        self.assistants.append(a)
        self.logger.log(f"Собран вручную: {a.name}")
        print(a)

    def show_assistants(self):
        if not self.assistants:
            print("Ассистентов пока нет."); return
        for i, a in enumerate(self.assistants, 1):
            print(f"{i}) {a}")

    def work_with_assistant(self):
        if not self.assistants:
            print("Нет ассистентов."); return
        self.show_assistants()
        try:
            idx = int(input("Номер ассистента: ")) - 1
            a = self.assistants[idx]
        except (ValueError, IndexError):
            print("! Неверный номер."); return

        print(a.greet())
        self.logger.log(f"Начата работа с «{a.name}»")
        print("Введите 'помощь' для списка навыков, 'выход' для возврата в меню.")
        while True:
            cmd = input("> ").strip()
            if cmd.lower() in ("выход", "exit", "quit"):
                self.logger.log(f"Завершена работа с «{a.name}»")
                break
            if not cmd:
                continue
            result = a.process(cmd)
            self.logger.log(f"[{a.name}] {cmd} -> {result.splitlines()[0]}")
            print(result)


if __name__ == "__main__":
    App().run()