# ============================================================
# Лабораторная работа №12. Архитектурный паттерн MVC.
# Вариант: Приложение «ИИ-ассистент с навыками».
# Паттерн: MVC (Model-View-Controller).
# Python 3.10+
# ============================================================

from abc import ABC, abstractmethod
from datetime import datetime
from typing import List, Optional


# ============================================================
# MODEL — данные и бизнес-логика
# ============================================================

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
    description = "Перевести текст, например: Привет ru en"

    def execute(self, args: str) -> str:
        parts = args.rsplit(maxsplit=2)
        if len(parts) != 3:
            return "Формат: <текст> <из> <в>, например: Привет ru en"
        text, src, dst = parts
        return f"[{src}->{dst}] {text}"


class WeatherSkill(Skill):
    name = "Погода"
    description = "Показать погоду в городе, например: Москва"

    def execute(self, args: str) -> str:
        city = args.strip() or "Москва"
        return f"Погода в {city}: ясно, 22°C"


class AssistantModel:
    """Модель: хранит состояние и выполняет бизнес-логику."""

    def __init__(self):
        self.skills: List[Skill] = [
            CalculatorSkill(),
            TimeSkill(),
            NoteSkill(),
            UnitConverterSkill(),
            TranslatorSkill(),
            WeatherSkill(),
        ]
        self.history: List[str] = []

    def skill_names(self) -> List[str]:
        return [s.name for s in self.skills]

    def process(self, command: str) -> str:
        if not command.strip():
            return "Пустая команда."
        if command.strip().lower() in ("help", "помощь"):
            return "Доступные навыки:\n" + "\n".join(
                f"  - {s.name}: {s.description}" for s in self.skills)

        for skill in self.skills:
            if command.lower().startswith(skill.name.lower()):
                args = command[len(skill.name):].strip()
                result = skill.execute(args)
                self.history.append(f"[{datetime.now():%H:%M:%S}] {skill.name}: {args}")
                return result
        return "Не понял команду. Введите 'помощь' для списка навыков."

    def get_history(self) -> List[str]:
        return list(self.history)


# ============================================================
# VIEW — консольный вывод
# ============================================================

class AssistantView:
    """Представление: только вывод, никакой логики."""

    def show_welcome(self):
        print("========================================")
        print("   ИИ-ассистент с навыками (ЛР №12)")
        print("   Архитектурный паттерн: MVC")
        print("========================================")

    def show_menu(self):
        print("\n--- Меню ---")
        print("1. Поработать с ассистентом")
        print("2. Показать историю запросов")
        print("0. Выход")

    def show_skills(self, skills: List[str]):
        print("Доступные навыки: " + ", ".join(skills))

    def show_result(self, result: str):
        print(result)

    def show_history(self, history: List[str]):
        if not history:
            print("История пуста.")
            return
        print("--- История запросов ---")
        for i, entry in enumerate(history, 1):
            print(f"  {i}) {entry}")

    def ask(self, prompt: str) -> str:
        return input(prompt).strip()

    def show_goodbye(self):
        print("Система завершена.")


# ============================================================
# CONTROLLER — связывает View и Model
# ============================================================

class AssistantController:
    """Контроллер: принимает ввод, вызывает модель, отдаёт результат во view."""

    def __init__(self, model: AssistantModel, view: AssistantView):
        self.model = model
        self.view = view

    def run(self):
        self.view.show_welcome()
        self.view.show_skills(self.model.skill_names())

        while True:
            self.view.show_menu()
            choice = self.view.ask("Ваш выбор: ")

            if choice == "1":
                self.work_with_assistant()
            elif choice == "2":
                self.view.show_history(self.model.get_history())
            elif choice == "0":
                break
            else:
                self.view.show_result("! Нет такого пункта.")

        self.view.show_goodbye()

    def work_with_assistant(self):
        self.view.show_result(
            "Введите команду (например: калькулятор 2+3*4, время, заметки купить хлеб).")
        self.view.show_result("'выход' — вернуться в меню.")
        while True:
            cmd = self.view.ask("> ")
            if cmd.lower() in ("выход", "exit", "quit"):
                break
            if not cmd:
                continue
            result = self.model.process(cmd)
            self.view.show_result(result)


# ============================================================
# ТОЧКА ВХОДА
# ============================================================

if __name__ == "__main__":
    model = AssistantModel()
    view = AssistantView()
    controller = AssistantController(model, view)
    controller.run()