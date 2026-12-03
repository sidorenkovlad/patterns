# ============================================================
# Лабораторная работа №8. Поведенческие паттерны.
# Вариант: Приложение «ИИ-ассистент с навыками».
# Паттерн: «Цепочка обязанностей» (Chain of Responsibility).
# Python 3.10+
# ============================================================

from abc import ABC, abstractmethod
from datetime import datetime
from typing import List, Optional


# ============================================================
# ПАТТЕРН «ЦЕПОЧКА ОБЯЗАННОСТЕЙ» (Chain of Responsibility)
# ============================================================

class Handler(ABC):
    """Базовый обработчик: хранит ссылку на следующего в цепочке."""

    def __init__(self):
        self._next: Optional["Handler"] = None

    def set_next(self, handler: "Handler") -> "Handler":
        self._next = handler
        return handler  # удобно строить цепочку: h1.set_next(h2).set_next(h3)

    def handle(self, request: str) -> Optional[str]:
        """Обработать запрос или передать следующему."""
        result = self._try_handle(request)
        if result is not None:
            return result
        if self._next is not None:
            return self._next.handle(request)
        return None

    @abstractmethod
    def _try_handle(self, request: str) -> Optional[str]:
        """Вернуть результат, если запрос «свой», иначе None."""
        ...


# ---------- Конкретные обработчики ----------

class CalculatorHandler(Handler):
    def _try_handle(self, request: str) -> Optional[str]:
        # Считаем «своим», если есть арифметические операторы и цифры
        if not any(op in request for op in "+-*/"):
            return None
        allowed = set("0123456789+-*/(). ")
        expr = request.strip()
        if not set(expr) <= allowed:
            return None  # не чистое выражение — пусть решает другой
        try:
            return f"Результат: {eval(expr, {'__builtins__': {}}, {})}"
        except Exception as e:
            return f"Ошибка вычисления: {e}"


class UnitConverterHandler(Handler):
    _units = {
        ("км", "м"): 1000, ("м", "км"): 0.001,
        ("кг", "г"): 1000, ("г", "кг"): 0.001,
        ("ч", "мин"): 60, ("мин", "ч"): 1 / 60,
    }

    def _try_handle(self, request: str) -> Optional[str]:
        parts = request.split()
        if len(parts) != 3:
            return None
        try:
            value = float(parts[0])
        except ValueError:
            return None
        key = (parts[1].lower(), parts[2].lower())
        if key not in self._units:
            return None
        return f"{value} {parts[1]} = {value * self._units[key]:g} {parts[2]}"


class TranslateHandler(Handler):
    def _try_handle(self, request: str) -> Optional[str]:
        low = request.lower()
        if not low.startswith("переведи") and not low.startswith("перевод"):
            return None
        body = request
        for prefix in ("переведи", "перевод"):
            if body.lower().startswith(prefix):
                body = body[len(prefix):].strip()
                break
        parts = body.rsplit(maxsplit=2)
        if len(parts) != 3:
            return "Формат: переведи <текст> <из> <в>, например: переведи Привет ru en"
        text, src, dst = parts
        return f"[{src}->{dst}] {text}"


class WeatherHandler(Handler):
    def _try_handle(self, request: str) -> Optional[str]:
        low = request.lower()
        if "погод" not in low:
            return None
        city = request
        for w in ("погода", "погоду", "погоды", "погоде"):
            city = city.replace(w, "").replace(w.capitalize(), "")
        city = city.strip(" вВ,") or "Москва"
        return f"Погода в {city}: ясно, 22°C"


class TimeHandler(Handler):
    def _try_handle(self, request: str) -> Optional[str]:
        low = request.lower()
        if "время" not in low and "дата" not in low and "который час" not in low:
            return None
        return f"Сейчас: {datetime.now():%d.%m.%Y %H:%M:%S}"


class NoteHandler(Handler):
    def __init__(self):
        super().__init__()
        self.notes: List[str] = []

    def _try_handle(self, request: str) -> Optional[str]:
        low = request.lower()
        if "заметк" not in low:
            return None
        body = request
        for w in ("заметка", "заметку", "заметки", "заметок"):
            if body.lower().startswith(w):
                body = body[len(w):].strip()
                break
        if not body:
            if not self.notes:
                return "Заметок пока нет."
            return "Заметки:\n" + "\n".join(
                f"  {i+1}. {n}" for i, n in enumerate(self.notes))
        self.notes.append(f"[{datetime.now():%H:%M}] {body}")
        return f"Заметка сохранена (всего: {len(self.notes)})."


class FallbackHandler(Handler):
    """Последний в цепочке: если никто не обработал — отвечает сам."""

    def _try_handle(self, request: str) -> Optional[str]:
        return ("Не понял запрос. Попробуйте, например:\n"
                "  - 2+3*4\n"
                "  - 10 км м\n"
                "  - переведи Привет ru en\n"
                "  - погода Москва\n"
                "  - время\n"
                "  - заметка купить хлеб")


# ---------- Сборка цепочки ----------

def build_chain() -> Handler:
    calc = CalculatorHandler()
    units = UnitConverterHandler()
    translate = TranslateHandler()
    weather = WeatherHandler()
    time = TimeHandler()
    notes = NoteHandler()
    fallback = FallbackHandler()

    # Строим цепочку: calc -> units -> translate -> weather -> time -> notes -> fallback
    calc.set_next(units).set_next(translate).set_next(weather) \
        .set_next(time).set_next(notes).set_next(fallback)
    return calc


# ---------- Клиент с меню ----------

class App:
    def __init__(self):
        self.chain = build_chain()

    def run(self):
        print("========================================")
        print("   ИИ-ассистент с навыками (ЛР №8)")
        print("   Паттерн: Цепочка обязанностей")
        print("========================================")
        print("Введите запрос в свободной форме.")
        print("Например: 2+3*4 | 10 км м | переведи Привет ru en |")
        print("         погода Москва | время | заметка купить хлеб")
        print("Команда 'выход' — завершение.\n")

        while True:
            req = input("> ").strip()
            if req.lower() in ("выход", "exit", "quit"):
                break
            if not req:
                continue
            result = self.chain.handle(req)
            if result is None:
                print("(никто не обработал запрос)")
            else:
                print(result)

        print("Система завершена.")


if __name__ == "__main__":
    App().run()