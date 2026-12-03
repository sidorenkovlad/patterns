# ============================================================
# Лабораторная работа №5. Структурные паттерны.
# Вариант: Приложение «ИИ-ассистент с навыками».
# Паттерны: «Фасад» (Facade), «Приспособленец» (Flyweight).
# Python 3.10+
# ============================================================

from abc import ABC, abstractmethod
from datetime import datetime
from typing import Dict, Tuple


# ============================================================
# ПАТТЕРН «ПРИСПОСОБЛЕНЕЦ» (Flyweight)
# Общие справочники: единицы измерения и курсы валют.
# ============================================================

class UnitRegistry:
    """Flyweight: единственный общий справочник единиц измерения."""
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._units: Dict[Tuple[str, str], float] = {
                ("км", "м"): 1000, ("м", "км"): 0.001,
                ("кг", "г"): 1000, ("г", "кг"): 0.001,
                ("ч", "мин"): 60, ("мин", "ч"): 1 / 60,
            }
        return cls._instance

    def get_factor(self, from_unit: str, to_unit: str) -> float:
        return self._units.get((from_unit.lower(), to_unit.lower()), 0.0)


class CurrencyRegistry:
    """Flyweight: единственный общий справочник курсов валют."""
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._rates: Dict[Tuple[str, str], float] = {
                ("USD", "RUB"): 90.0, ("RUB", "USD"): 1 / 90.0,
                ("EUR", "RUB"): 100.0, ("RUB", "EUR"): 1 / 100.0,
                ("USD", "EUR"): 0.9, ("EUR", "USD"): 1 / 0.9,
            }
        return cls._instance

    def get_rate(self, from_cur: str, to_cur: str) -> float:
        return self._rates.get((from_cur.upper(), to_cur.upper()), 0.0)


# ============================================================
# Базовый навык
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
        self.notes = []

    def execute(self, args: str) -> str:
        if not args.strip():
            if not self.notes:
                return "Заметок пока нет."
            return "Заметки:\n" + "\n".join(f"  {i+1}. {n}" for i, n in enumerate(self.notes))
        self.notes.append(f"[{datetime.now():%H:%M}] {args.strip()}")
        return f"Заметка сохранена (всего: {len(self.notes)})."


class UnitConverterSkill(Skill):
    name = "Конвертер единиц"
    description = "Перевести единицы, например: 10 км м"

    def execute(self, args: str) -> str:
        parts = args.split()
        if len(parts) != 3:
            return "Формат: <число> <из> <в>, например: 10 км м"
        try:
            value = float(parts[0])
        except ValueError:
            return "Ошибка: первое значение должно быть числом."
        factor = UnitRegistry().get_factor(parts[1], parts[2])
        if factor == 0.0:
            return f"Ошибка: не знаю перевод {parts[1]} -> {parts[2]}."
        return f"{value} {parts[1]} = {value * factor:g} {parts[2]}"


class CurrencyConverterSkill(Skill):
    name = "Конвертер валют"
    description = "Перевести валюту, например: 100 USD RUB"

    def execute(self, args: str) -> str:
        parts = args.upper().split()
        if len(parts) != 3:
            return "Формат: <сумма> <из> <в>, например: 100 USD RUB"
        try:
            amount = float(parts[0])
        except ValueError:
            return "Ошибка: сумма должна быть числом."
        rate = CurrencyRegistry().get_rate(parts[1], parts[2])
        if rate == 0.0:
            return f"Ошибка: нет курса {parts[1]} -> {parts[2]}."
        return f"{amount} {parts[1]} = {amount * rate:.2f} {parts[2]}"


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
# ПАТТЕРН «ФАСАД» (Facade)
# Упрощённый интерфейс к набору навыков.
# ============================================================

class AssistantFacade:
    """Фасад: скрывает сложность работы с навыками за простыми методами."""

    def __init__(self):
        self.calc = CalculatorSkill()
        self.time = TimeSkill()
        self.notes = NoteSkill()
        self.units = UnitConverterSkill()
        self.currency = CurrencyConverterSkill()
        self.translator = TranslatorSkill()
        self.weather = WeatherSkill()

    def quick_ask(self, question: str) -> str:
        """Одна кнопка «спросить»: сам определяет, какой навык нужен."""
        q = question.lower()
        if any(op in question for op in "+-*/"):
            return self.calc.execute(question)
        if "погод" in q:
            city = question.replace("погода", "").strip() or "Москва"
            return self.weather.execute(city)
        if "время" in q or "дата" in q:
            return self.time.execute("")
        if "=" in question or "переведи" in q:
            return self.units.execute(question.replace("переведи", "").strip())
        return self.translator.execute(question)

    def quick_translate(self, text: str, src: str, dst: str) -> str:
        """Быстрый перевод: сразу вызывает переводчик."""
        return self.translator.execute(f"{text} {src} {dst}")

    def quick_convert(self, value: float, from_unit: str, to_unit: str) -> str:
        """Быстрый перевод единиц."""
        return self.units.execute(f"{value} {from_unit} {to_unit}")

    def quick_currency(self, amount: float, from_cur: str, to_cur: str) -> str:
        """Быстрый перевод валют."""
        return self.currency.execute(f"{amount} {from_cur} {to_cur}")

    def quick_note(self, text: str) -> str:
        """Быстрая заметка."""
        return self.notes.execute(text)

    def show_notes(self) -> str:
        return self.notes.execute("")


# ---------- Клиент с меню ----------

class App:
    def __init__(self):
        self.facade = AssistantFacade()

    def run(self):
        print("========================================")
        print("   ИИ-ассистент с навыками (ЛР №5)")
        print("   Паттерны: Фасад + Приспособленец")
        print("========================================")

        while True:
            print("\n--- Меню ---")
            print("1. Спросить что угодно (Фасад: quick_ask)")
            print("2. Быстрый перевод текста (Фасад)")
            print("3. Быстрый перевод единиц (Фасад + Flyweight)")
            print("4. Быстрый перевод валют (Фасад + Flyweight)")
            print("5. Быстрая заметка (Фасад)")
            print("6. Показать заметки")
            print("0. Выход")
            choice = input("Ваш выбор: ").strip()

            if choice == "1":
                q = input("Вопрос: ").strip()
                print(self.facade.quick_ask(q))
            elif choice == "2":
                text = input("Текст: ").strip()
                src = input("Из (en/ru): ").strip() or "en"
                dst = input("В (en/ru): ").strip() or "ru"
                print(self.facade.quick_translate(text, src, dst))
            elif choice == "3":
                raw = input("Введите: <число> <из> <в>, например: 10 км м: ").strip()
                parts = raw.split()
                if len(parts) == 3:
                    try:
                        print(self.facade.quick_convert(float(parts[0]), parts[1], parts[2]))
                    except ValueError:
                        print("! Первое значение должно быть числом.")
                else:
                    print("! Формат: <число> <из> <в>")
            elif choice == "4":
                raw = input("Введите: <сумма> <из> <в>, например: 100 USD RUB: ").strip()
                parts = raw.upper().split()
                if len(parts) == 3:
                    try:
                        print(self.facade.quick_currency(float(parts[0]), parts[1], parts[2]))
                    except ValueError:
                        print("! Первое значение должно быть числом.")
                else:
                    print("! Формат: <сумма> <из> <в>")
            elif choice == "5":
                text = input("Текст заметки: ").strip()
                print(self.facade.quick_note(text))
            elif choice == "6":
                print(self.facade.show_notes())
            elif choice == "0":
                break
            else:
                print("! Нет такого пункта.")

        print("Система завершена.")


if __name__ == "__main__":
    App().run()