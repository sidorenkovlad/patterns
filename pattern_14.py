# ============================================================
# Лабораторная работа №14. Архитектурные паттерны.
# Вариант: Приложение «ИИ-ассистент с навыками».
# Паттерн: «Репозиторий» (Repository).
# Python 3.10+
# ============================================================

from abc import ABC, abstractmethod
from datetime import datetime
from typing import List, Optional, Generic, TypeVar


# ============================================================
# ПАТТЕРН «РЕПОЗИТОРИЙ» (Repository)
# ============================================================

T = TypeVar("T")


class Repository(ABC, Generic[T]):
    """Базовый репозиторий: единая точка доступа к данным."""

    @abstractmethod
    def add(self, item: T) -> None: ...
    @abstractmethod
    def get_all(self) -> List[T]: ...
    @abstractmethod
    def clear(self) -> None: ...
    @abstractmethod
    def count(self) -> int: ...


class InMemoryRepository(Repository[T]):
    """Репозиторий в памяти: данные хранятся в списке."""

    def __init__(self):
        self._items: List[T] = []

    def add(self, item: T) -> None:
        self._items.append(item)

    def get_all(self) -> List[T]:
        return list(self._items)

    def clear(self) -> None:
        self._items.clear()

    def count(self) -> int:
        return len(self._items)


# ---------- Конкретные репозитории ----------

class NoteRepository(InMemoryRepository[str]):
    """Репозиторий заметок."""

    def find(self, substring: str) -> List[str]:
        """Найти заметки, содержащие подстроку."""
        return [n for n in self._items if substring.lower() in n.lower()]


class HistoryRepository(InMemoryRepository[str]):
    """Репозиторий истории запросов."""

    def last(self, n: int = 5) -> List[str]:
        """Вернуть последние n записей."""
        return self._items[-n:]


# ============================================================
# НАВЫКИ (используют репозитории, а не хранят данные сами)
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
    description = "Показать текущее время"

    def execute(self, args: str) -> str:
        return f"Сейчас: {datetime.now():%d.%m.%Y %H:%M:%S}"


class NoteSkill(Skill):
    name = "Заметки"
    description = "Сохранить/найти заметку: текст или 'найти <текст>'"

    def __init__(self, repo: NoteRepository):
        self.repo = repo  # зависимость от репозитория

    def execute(self, args: str) -> str:
        if not args.strip():
            notes = self.repo.get_all()
            if not notes:
                return "Заметок пока нет."
            return "Заметки:\n" + "\n".join(
                f"  {i+1}. {n}" for i, n in enumerate(notes))

        if args.lower().startswith("найти"):
            query = args[len("найти"):].strip()
            found = self.repo.find(query)
            if not found:
                return f"Заметок с «{query}» не найдено."
            return "Найдено:\n" + "\n".join(f"  - {n}" for n in found)

        note = f"[{datetime.now():%H:%M}] {args.strip()}"
        self.repo.add(note)
        return f"Заметка сохранена (всего: {self.repo.count()})."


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
    description = "Показать погоду, например: Москва"

    def execute(self, args: str) -> str:
        city = args.strip() or "Москва"
        return f"Погода в {city}: ясно, 22°C"


# ============================================================
# АССИСТЕНТ (использует репозитории)
# ============================================================

class Assistant:
    def __init__(self, note_repo: NoteRepository,
                 history_repo: HistoryRepository):
        self.note_repo = note_repo
        self.history_repo = history_repo
        self.skills = [
            CalculatorSkill(),
            TimeSkill(),
            NoteSkill(note_repo),
            UnitConverterSkill(),
            TranslatorSkill(),
            WeatherSkill(),
        ]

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
                # История записывается в репозиторий, а не хранится в ассистенте
                self.history_repo.add(
                    f"[{datetime.now():%H:%M:%S}] {skill.name}: {args}")
                return result
        return "Не понял команду."

    def show_history(self) -> str:
        entries = self.history_repo.get_all()
        if not entries:
            return "История пуста."
        return "--- История запросов ---\n" + "\n".join(
            f"  {i+1}) {e}" for i, e in enumerate(entries))

    def last_history(self, n: int = 5) -> str:
        entries = self.history_repo.last(n)
        if not entries:
            return "История пуста."
        return f"--- Последние {len(entries)} записей ---\n" + "\n".join(
            f"  - {e}" for e in entries)

    def clear_history(self) -> str:
        self.history_repo.clear()
        return "История очищена."


# ---------- Клиент с меню ----------

class App:
    def __init__(self):
        self.note_repo = NoteRepository()
        self.history_repo = HistoryRepository()
        self.assistant = Assistant(self.note_repo, self.history_repo)

    def run(self):
        print("========================================")
        print("   ИИ-ассистент с навыками (ЛР №14)")
        print("   Паттерн: Repository")
        print("========================================")
        print("Команды: калькулятор ..., время, заметки ...,")
        print("         конвертер единиц ..., переводчик ..., погода ...")
        print("Служебные: 'история', 'последние', 'очистить', 'стат', 'выход'.\n")

        while True:
            cmd = input("> ").strip()
            low = cmd.lower()
            if low in ("выход", "exit", "quit"):
                break
            if not cmd:
                continue
            if low == "история":
                print(self.assistant.show_history())
            elif low == "последние":
                print(self.assistant.last_history())
            elif low == "очистить":
                print(self.assistant.clear_history())
            elif low == "стат":
                print(f"Заметок: {self.note_repo.count()}, "
                      f"записей истории: {self.history_repo.count()}")
            else:
                print(self.assistant.process(cmd))

        print("\n--- Итоги ---")
        print(f"Заметок: {self.note_repo.count()}, "
              f"записей истории: {self.history_repo.count()}")
        print("Система завершена.")


if __name__ == "__main__":
    App().run()