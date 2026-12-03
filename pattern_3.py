# ============================================================
# Лабораторная работа №3. Структурные паттерны.
# Вариант: Приложение «ИИ-ассистент с навыками».
# Паттерны: «Адаптер» (Adapter), «Мост» (Bridge).
# Python 3.10+
# ============================================================

from abc import ABC, abstractmethod
from datetime import datetime
from typing import Optional, List


# ---------- Базовый навык ----------

class Skill(ABC):
    name: str = "Навык"
    description: str = ""

    @abstractmethod
    def execute(self, args: str) -> str: ...


# ---------- Простые навыки ----------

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


# ============================================================
# ПАТТЕРН «МОСТ» (Bridge)
# ============================================================

class UnitConversionImpl(ABC):
    """Реализация перевода единиц (Implementor)."""

    @abstractmethod
    def convert(self, value: float, from_unit: str, to_unit: str) -> Optional[float]: ...


class ExactUnitConversion(UnitConversionImpl):
    """Точный перевод."""

    _units = {
        ("км", "м"): 1000, ("м", "км"): 0.001,
        ("кг", "г"): 1000, ("г", "кг"): 0.001,
        ("ч", "мин"): 60, ("мин", "ч"): 1 / 60,
    }

    def convert(self, value, from_unit, to_unit):
        key = (from_unit.lower(), to_unit.lower())
        return value * self._units[key] if key in self._units else None


class ApproxUnitConversion(UnitConversionImpl):
    """Приблизительный перевод (округление до 2 знаков)."""

    _units = {
        ("км", "м"): 1000, ("м", "км"): 0.001,
        ("кг", "г"): 1000, ("г", "кг"): 0.001,
        ("ч", "мин"): 60, ("мин", "ч"): 1 / 60,
    }

    def convert(self, value, from_unit, to_unit):
        key = (from_unit.lower(), to_unit.lower())
        if key not in self._units:
            return None
        return round(value * self._units[key], 2)


class UnitConverterSkill(Skill):
    """Абстракция «Конвертер», использующая реализацию через мост."""

    name = "Конвертер единиц"
    description = "Перевести единицы, например: 10 км м"

    def __init__(self, impl: UnitConversionImpl):
        self.impl = impl  # мост: ссылка на реализацию

    def execute(self, args: str) -> str:
        parts = args.split()
        if len(parts) != 3:
            return "Формат: <число> <из> <в>, например: 10 км м"
        try:
            value = float(parts[0])
        except ValueError:
            return "Ошибка: первое значение должно быть числом."
        result = self.impl.convert(value, parts[1], parts[2])
        if result is None:
            return f"Ошибка: не знаю перевод {parts[1]} -> {parts[2]}."
        return f"{value} {parts[1]} = {result:g} {parts[2]}"


# ============================================================
# ПАТТЕРН «АДАПТЕР» (Adapter)
# ============================================================

class ExternalTranslator:
    """Сторонний сервис перевода с несовместимым интерфейсом."""

    def translate_text(self, text: str, source: str, target: str) -> str:
        return f"[{source}->{target}] {text}"


class ExternalWeather:
    """Сторонний сервис погоды с несовместимым интерфейсом."""

    def get_weather(self, city: str) -> dict:
        return {"city": city, "temp": 22, "desc": "ясно"}


class TranslatorAdapter:
    """Адаптер: приводит ExternalTranslator к интерфейсу навыка."""

    def __init__(self, external: ExternalTranslator):
        self.external = external

    def translate(self, text: str, src: str, dst: str) -> str:
        return self.external.translate_text(text, src, dst)


class WeatherAdapter:
    """Адаптер: приводит ExternalWeather к интерфейсу навыка."""

    def __init__(self, external: ExternalWeather):
        self.external = external

    def get_forecast(self, city: str) -> str:
        data = self.external.get_weather(city)
        return f"Погода в {data['city']}: {data['desc']}, {data['temp']}°C"


class TranslatorSkill(Skill):
    name = "Переводчик"
    description = "Перевести текст, например: Привет en ru"

    def __init__(self, adapter: TranslatorAdapter):
        self.adapter = adapter

    def execute(self, args: str) -> str:
        parts = args.rsplit(maxsplit=2)
        if len(parts) != 3:
            return "Формат: <текст> <из> <в>, например: Привет en ru"
        text, src, dst = parts
        return self.adapter.translate(text, src, dst)


class WeatherSkill(Skill):
    name = "Погода"
    description = "Показать погоду в городе, например: Москва"

    def __init__(self, adapter: WeatherAdapter):
        self.adapter = adapter

    def execute(self, args: str) -> str:
        city = args.strip() or "Москва"
        return self.adapter.get_forecast(city)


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

def build_exact_assistant() -> Assistant:
    """Ассистент с точным конвертером."""
    return Assistant("Точный ассистент", [
        CalculatorSkill(),
        TimeSkill(),
        NoteSkill(),
        UnitConverterSkill(ExactUnitConversion()),
        TranslatorSkill(TranslatorAdapter(ExternalTranslator())),
        WeatherSkill(WeatherAdapter(ExternalWeather())),
    ])


def build_approx_assistant() -> Assistant:
    """Ассистент с приблизительным конвертером."""
    return Assistant("Приблизительный ассистент", [
        CalculatorSkill(),
        TimeSkill(),
        NoteSkill(),
        UnitConverterSkill(ApproxUnitConversion()),
        TranslatorSkill(TranslatorAdapter(ExternalTranslator())),
        WeatherSkill(WeatherAdapter(ExternalWeather())),
    ])


class App:
    def __init__(self):
        self.assistants: List[Assistant] = []

    def run(self):
        print("========================================")
        print("   ИИ-ассистент с навыками (ЛР №3)")
        print("========================================")

        while True:
            print(f"\nВсего ассистентов: {len(self.assistants)}")
            print("--- Меню ---")
            print("1. Создать ассистента с точным конвертером (Мост)")
            print("2. Создать ассистента с приблизительным конвертером (Мост)")
            print("3. Показать всех ассистентов")
            print("4. Поработать с ассистентом")
            print("0. Выход")
            choice = input("Ваш выбор: ").strip()

            if choice == "1":
                a = build_exact_assistant()
                self.assistants.append(a)
                print(f"[LOG] Создан: {a.name}")
                print(a)
            elif choice == "2":
                a = build_approx_assistant()
                self.assistants.append(a)
                print(f"[LOG] Создан: {a.name}")
                print(a)
            elif choice == "3":
                self.show_assistants()
            elif choice == "4":
                self.work_with_assistant()
            elif choice == "0":
                break
            else:
                print("! Нет такого пункта.")

        print("Система завершена.")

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

        print(f"{a.name}: готов к работе.")
        print("Введите 'помощь' для списка навыков, 'выход' для возврата в меню.")
        while True:
            cmd = input("> ").strip()
            if cmd.lower() in ("выход", "exit", "quit"):
                break
            if not cmd:
                continue
            result = a.process(cmd)
            print(f"[LOG] [{a.name}] {cmd}")
            print(result)


if __name__ == "__main__":
    App().run()