# ============================================================
# Лабораторная работа №7. Поведенческие паттерны.
# Вариант: Приложение «ИИ-ассистент с навыками».
# Паттерны: «Команда» (Command), «Итератор» (Iterator).
# Python 3.10+
# ============================================================

from abc import ABC, abstractmethod
from datetime import datetime
from typing import List, Optional


# ============================================================
# ПАТТЕРН «КОМАНДА» (Command)
# ============================================================

class Command(ABC):
    """Абстрактная команда: execute() + undo() + описание."""

    name: str = "Команда"

    @abstractmethod
    def execute(self) -> str: ...

    @abstractmethod
    def undo(self) -> str: ...

    def description(self) -> str:
        return self.name


class CalculatorCommand(Command):
    name = "Калькулятор"

    def __init__(self, expression: str):
        self.expression = expression
        self._result: Optional[str] = None

    def execute(self) -> str:
        allowed = set("0123456789+-*/(). ")
        if not set(self.expression) <= allowed:
            self._result = "Ошибка: допустимы только цифры и + - * / ( )."
            return self._result
        try:
            self._result = f"Результат: {eval(self.expression, {'__builtins__': {}}, {})}"
        except Exception as e:
            self._result = f"Ошибка вычисления: {e}"
        return self._result

    def undo(self) -> str:
        return f"Отменено вычисление: {self.expression}"


class TimeCommand(Command):
    name = "Время"

    def __init__(self):
        self._result: Optional[str] = None

    def execute(self) -> str:
        self._result = f"Сейчас: {datetime.now():%d.%m.%Y %H:%M:%S}"
        return self._result

    def undo(self) -> str:
        return "Отменён показ времени (нечего отменять)"


class NoteCommand(Command):
    name = "Заметки"

    def __init__(self, notes: List[str], text: str):
        self.notes = notes
        self.text = text
        self._added: Optional[str] = None

    def execute(self) -> str:
        if not self.text.strip():
            if not self.notes:
                return "Заметок пока нет."
            return "Заметки:\n" + "\n".join(
                f"  {i+1}. {n}" for i, n in enumerate(self.notes))
        self._added = f"[{datetime.now():%H:%M}] {self.text.strip()}"
        self.notes.append(self._added)
        return f"Заметка сохранена (всего: {len(self.notes)})."

    def undo(self) -> str:
        if self._added and self._added in self.notes:
            self.notes.remove(self._added)
            return f"Отменено добавление заметки: {self.text.strip()}"
        return "Нечего отменять (заметка не добавлялась)"


class ConvertCommand(Command):
    name = "Конвертер единиц"

    _units = {
        ("км", "м"): 1000, ("м", "км"): 0.001,
        ("кг", "г"): 1000, ("г", "кг"): 0.001,
        ("ч", "мин"): 60, ("мин", "ч"): 1 / 60,
    }

    def __init__(self, args: str):
        self.args = args
        self._result: Optional[str] = None

    def execute(self) -> str:
        parts = self.args.split()
        if len(parts) != 3:
            self._result = "Формат: <число> <из> <в>, например: 10 км м"
            return self._result
        try:
            value = float(parts[0])
        except ValueError:
            self._result = "Ошибка: первое значение должно быть числом."
            return self._result
        key = (parts[1].lower(), parts[2].lower())
        if key not in self._units:
            self._result = f"Ошибка: не знаю перевод {parts[1]} -> {parts[2]}."
            return self._result
        self._result = f"{value} {parts[1]} = {value * self._units[key]:g} {parts[2]}"
        return self._result

    def undo(self) -> str:
        return f"Отменён перевод: {self.args}"


class TranslateCommand(Command):
    name = "Переводчик"

    def __init__(self, args: str):
        self.args = args

    def execute(self) -> str:
        parts = self.args.rsplit(maxsplit=2)
        if len(parts) != 3:
            return "Формат: <текст> <из> <в>, например: Привет ru en"
        text, src, dst = parts
        return f"[{src}->{dst}] {text}"

    def undo(self) -> str:
        return f"Отменён перевод: {self.args}"


class WeatherCommand(Command):
    name = "Погода"

    def __init__(self, city: str):
        self.city = city.strip() or "Москва"

    def execute(self) -> str:
        return f"Погода в {self.city}: ясно, 22°C"

    def undo(self) -> str:
        return f"Отменён показ погоды: {self.city}"


# ============================================================
# ПАТТЕРН «ИТЕРАТОР» (Iterator)
# ============================================================

class CommandIterator(ABC):
    @abstractmethod
    def has_next(self) -> bool: ...
    @abstractmethod
    def next(self) -> Command: ...
    @abstractmethod
    def has_prev(self) -> bool: ...
    @abstractmethod
    def prev(self) -> Command: ...


class HistoryIterator(CommandIterator):
    """Итератор по истории команд: вперёд и назад."""

    def __init__(self, history: List[Command]):
        self._history = history
        self._index = 0

    def has_next(self) -> bool:
        return self._index < len(self._history)

    def next(self) -> Command:
        cmd = self._history[self._index]
        self._index += 1
        return cmd

    def has_prev(self) -> bool:
        return self._index > 0

    def prev(self) -> Command:
        self._index -= 1
        return self._history[self._index]

    def reset(self):
        self._index = 0


class CommandHistory:
    """Коллекция команд с поддержкой итератора."""

    def __init__(self):
        self._commands: List[Command] = []

    def add(self, command: Command):
        self._commands.append(command)

    def __len__(self):
        return len(self._commands)

    def iterator(self) -> HistoryIterator:
        return HistoryIterator(self._commands)

    def last(self) -> Optional[Command]:
        return self._commands[-1] if self._commands else None

    def pop_last(self) -> Optional[Command]:
        return self._commands.pop() if self._commands else None


# ---------- Ассистент ----------

class Assistant:
    def __init__(self, name: str):
        self.name = name
        self.notes: List[str] = []
        self.history = CommandHistory()

    def execute_command(self, command: Command) -> str:
        result = command.execute()
        self.history.add(command)
        return result

    def undo_last(self) -> str:
        last = self.history.pop_last()
        if last is None:
            return "История пуста — нечего отменять."
        return last.undo()


# ---------- Клиент с меню ----------

class App:
    def __init__(self):
        self.assistant = Assistant("Умный ассистент")

    def run(self):
        print("========================================")
        print("   ИИ-ассистент с навыками (ЛР №7)")
        print("   Паттерны: Команда + Итератор")
        print("========================================")

        while True:
            print("\n--- Меню ---")
            print("1. Выполнить команду")
            print("2. Отменить последнюю команду (undo)")
            print("3. Показать историю (Итератор)")
            print("4. Обойти историю вперёд/назад (Итератор)")
            print("0. Выход")
            choice = input("Ваш выбор: ").strip()

            if choice == "1":
                self.run_command()
            elif choice == "2":
                print(self.assistant.undo_last())
            elif choice == "3":
                self.show_history()
            elif choice == "4":
                self.walk_history()
            elif choice == "0":
                break
            else:
                print("! Нет такого пункта.")

        print("Система завершена.")

    def run_command(self):
        print("Доступные команды:")
        print("  1. Калькулятор <выражение>")
        print("  2. Время")
        print("  3. Заметки <текст>")
        print("  4. Конвертер единиц <число> <из> <в>")
        print("  5. Переводчик <текст> <из> <в>")
        print("  6. Погода <город>")
        raw = input("Команда: ").strip()

        cmd = self._parse_command(raw)
        if cmd is None:
            print("! Неизвестная команда.")
            return
        print(self.assistant.execute_command(cmd))

    def _parse_command(self, raw: str) -> Optional[Command]:
        if not raw:
            return None
        low = raw.lower()
        if low.startswith("калькулятор"):
            return CalculatorCommand(raw[len("калькулятор"):].strip())
        if low.startswith("время"):
            return TimeCommand()
        if low.startswith("заметки"):
            return NoteCommand(self.assistant.notes, raw[len("заметки"):].strip())
        if low.startswith("конвертер единиц"):
            return ConvertCommand(raw[len("конвертер единиц"):].strip())
        if low.startswith("переводчик"):
            return TranslateCommand(raw[len("переводчик"):].strip())
        if low.startswith("погода"):
            return WeatherCommand(raw[len("погода"):].strip())
        return None

    def show_history(self):
        if len(self.assistant.history) == 0:
            print("История пуста.")
            return
        print("--- История команд ---")
        it = self.assistant.history.iterator()
        i = 1
        while it.has_next():
            cmd = it.next()
            print(f"  {i}) {cmd.description()}")
            i += 1

    def walk_history(self):
        if len(self.assistant.history) == 0:
            print("История пуста.")
            return
        it = self.assistant.history.iterator()
        print("Итератор: вперёд (Enter — следующий, 'b' — назад, 'q' — выход)")
        while it.has_next():
            cmd = it.next()
            print(f"  -> {cmd.description()}")
            key = input("  [Enter/b/q]: ").strip().lower()
            if key == "q":
                break
            if key == "b" and it.has_prev():
                prev_cmd = it.prev()
                print(f"  <- {prev_cmd.description()}")


if __name__ == "__main__":
    App().run()