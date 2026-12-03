# ============================================================
# Лабораторная работа №13. Архитектурные паттерны.
# Вариант: Приложение «ИИ-ассистент с навыками».
# Паттерн: «Предохранитель» (Circuit Breaker).
# Python 3.10+
# ============================================================

import random
from abc import ABC, abstractmethod
from datetime import datetime
from enum import Enum
from typing import Optional


# ============================================================
# Внешние сервисы (имитация)
# ============================================================

class ExternalTranslator:
    """Внешний переводчик. Иногда «падает»."""

    def __init__(self, fail_chance: float = 0.3):
        self.fail_chance = fail_chance

    def translate_text(self, text: str, src: str, dst: str) -> str:
        if random.random() < self.fail_chance:
            raise RuntimeError("Сервис перевода недоступен")
        return f"[{src}->{dst}] {text}"


class ExternalWeather:
    """Внешний сервис погоды. Иногда «падает»."""

    def __init__(self, fail_chance: float = 0.3):
        self.fail_chance = fail_chance

    def get_weather(self, city: str) -> str:
        if random.random() < self.fail_chance:
            raise RuntimeError("Сервис погоды недоступен")
        return f"Погода в {city}: ясно, 22°C"


# ============================================================
# ПАТТЕРН «ПРЕДОХРАНИТЕЛЬ» (Circuit Breaker)
# ============================================================

class BreakerState(Enum):
    CLOSED = "Замкнут"
    OPEN = "Разомкнут"
    HALF_OPEN = "Полуоткрыт"


class CircuitBreaker:
    """Предохранитель: оборачивает вызов внешнего сервиса."""

    def __init__(self, name: str, failure_threshold: int = 3,
                 recovery_timeout: float = 5.0):
        self.name = name
        self.failure_threshold = failure_threshold
        self.recovery_timeout = recovery_timeout
        self.state = BreakerState.CLOSED
        self.failures = 0
        self.last_failure_time: Optional[float] = None
        self.successes = 0
        self.total_calls = 0

    def _now(self) -> float:
        import time
        return time.time()

    def call(self, func, *args, **kwargs) -> str:
        """Выполнить вызов через предохранитель."""
        self.total_calls += 1

        if self.state == BreakerState.OPEN:
            if self._now() - (self.last_failure_time or 0) >= self.recovery_timeout:
                self.state = BreakerState.HALF_OPEN
                print(f"[CB:{self.name}] Переход в Half-Open: пробуем восстановиться.")
            else:
                print(f"[CB:{self.name}] OPEN: запрос заблокирован (сервис недоступен).")
                return f"Сервис «{self.name}» временно недоступен (предохранитель разомкнут)."

        try:
            result = func(*args, **kwargs)
            self._on_success()
            return result
        except Exception as e:
            self._on_failure()
            return f"Ошибка сервиса «{self.name}»: {e}"

    def _on_success(self):
        self.failures = 0
        self.successes += 1
        if self.state == BreakerState.HALF_OPEN:
            self.state = BreakerState.CLOSED
            print(f"[CB:{self.name}] Сервис восстановлен, предохранитель замкнут.")

    def _on_failure(self):
        self.failures += 1
        self.last_failure_time = self._now()
        print(f"[CB:{self.name}] Ошибка ({self.failures}/{self.failure_threshold}).")
        if self.failures >= self.failure_threshold:
            self.state = BreakerState.OPEN
            print(f"[CB:{self.name}] Порог превышен — предохранитель разомкнут!")

    def status(self) -> str:
        return (f"CB «{self.name}»: состояние={self.state.value}, "
                f"ошибок={self.failures}/{self.failure_threshold}, "
                f"всего вызовов={self.total_calls}")


# ============================================================
# НАВЫКИ, ИСПОЛЬЗУЮЩИЕ ПРЕДОХРАНИТЕЛЬ
# ============================================================

class TranslatorSkill:
    name = "Переводчик"
    description = "Перевести текст, например: Привет ru en"

    def __init__(self, external: ExternalTranslator, breaker: CircuitBreaker):
        self.external = external
        self.breaker = breaker

    def execute(self, args: str) -> str:
        parts = args.rsplit(maxsplit=2)
        if len(parts) != 3:
            return "Формат: <текст> <из> <в>, например: Привет ru en"
        text, src, dst = parts
        return self.breaker.call(self.external.translate_text, text, src, dst)


class WeatherSkill:
    name = "Погода"
    description = "Показать погоду, например: Москва"

    def __init__(self, external: ExternalWeather, breaker: CircuitBreaker):
        self.external = external
        self.breaker = breaker

    def execute(self, args: str) -> str:
        city = args.strip() or "Москва"
        return self.breaker.call(self.external.get_weather, city)


class CalculatorSkill:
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


class TimeSkill:
    name = "Время"
    description = "Показать текущее время"

    def execute(self, args: str) -> str:
        return f"Сейчас: {datetime.now():%d.%m.%Y %H:%M:%S}"


# ============================================================
# АССИСТЕНТ
# ============================================================

class Assistant:
    def __init__(self):
        translator_breaker = CircuitBreaker("Переводчик", failure_threshold=3, recovery_timeout=5)
        weather_breaker = CircuitBreaker("Погода", failure_threshold=3, recovery_timeout=5)

        self.skills = [
            CalculatorSkill(),
            TimeSkill(),
            TranslatorSkill(ExternalTranslator(fail_chance=0.4), translator_breaker),
            WeatherSkill(ExternalWeather(fail_chance=0.4), weather_breaker),
        ]
        self.breakers = [translator_breaker, weather_breaker]

    def process(self, command: str) -> str:
        if not command.strip():
            return "Пустая команда."
        if command.strip().lower() in ("help", "помощь"):
            return "Доступные навыки:\n" + "\n".join(
                f"  - {s.name}: {s.description}" for s in self.skills)
        for skill in self.skills:
            if command.lower().startswith(skill.name.lower()):
                return skill.execute(command[len(skill.name):].strip())
        return "Не понял команду."

    def breaker_status(self) -> str:
        return "\n".join(b.status() for b in self.breakers)


# ---------- Клиент с меню ----------

class App:
    def __init__(self):
        self.assistant = Assistant()

    def run(self):
        print("========================================")
        print("   ИИ-ассистент с навыками (ЛР №13)")
        print("   Паттерн: Circuit Breaker")
        print("========================================")
        print("Команды: калькулятор ..., время, переводчик ..., погода ...")
        print("         'выход' — завершение.\n")

        while True:
            cmd = input("> ").strip()
            if cmd.lower() in ("выход", "exit", "quit"):
                break
            if not cmd:
                continue
            if cmd.lower() == "статус":
                print(self.assistant.breaker_status())
                continue
            print(self.assistant.process(cmd))

        print("\n--- Статус предохранителей ---")
        print(self.assistant.breaker_status())
        print("Система завершена.")


if __name__ == "__main__":
    App().run()