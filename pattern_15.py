# ============================================================
# Лабораторная работа №15. Архитектурные паттерны.
# Вариант: Приложение «ИИ-ассистент с навыками».
# Паттерн: «Будущее / Обещание» (Future / Promise).
# Python 3.10+
# ============================================================

import threading
import time
from abc import ABC, abstractmethod
from datetime import datetime
from typing import Any, Callable, List, Optional


# ============================================================
# ПАТТЕРН «БУДУЩЕЕ / ОБЕЩАНИЕ» (Future / Promise)
# ============================================================

class Future:
    """Обещание результата: результат появится позже."""

    def __init__(self, name: str):
        self.name = name
        self._result: Optional[Any] = None
        self._error: Optional[Exception] = None
        self._done = threading.Event()
        self._callbacks: List[Callable[["Future"], None]] = []

    def set_result(self, result: Any):
        self._result = result
        self._done.set()
        self._run_callbacks()

    def set_error(self, error: Exception):
        self._error = error
        self._done.set()
        self._run_callbacks()

    def done(self) -> bool:
        return self._done.is_set()

    def result(self, timeout: Optional[float] = None) -> Any:
        if not self._done.wait(timeout):
            raise TimeoutError(f"Задача «{self.name}» не завершилась за {timeout} с")
        if self._error is not None:
            raise self._error
        return self._result

    def add_done_callback(self, callback: Callable[["Future"], None]):
        if self.done():
            callback(self)
        else:
            self._callbacks.append(callback)

    def _run_callbacks(self):
        for cb in self._callbacks:
            try:
                cb(self)
            except Exception as e:
                print(f"[Future] Ошибка в колбэке: {e}")
        self._callbacks.clear()


class TaskRunner:
    """Запускает задачи в отдельных потоках и возвращает Future."""

    def submit(self, name: str, func: Callable[[], Any]) -> Future:
        future = Future(name)

        def worker():
            try:
                result = func()
                future.set_result(result)
            except Exception as e:
                future.set_error(e)

        thread = threading.Thread(target=worker, daemon=True)
        thread.start()
        return future


# ============================================================
# ДОЛГИЕ ЗАДАЧИ (имитация)
# ============================================================

def translation_task(text: str, src: str, dst: str) -> str:
    time.sleep(2.0)  # имитация долгого перевода
    return f"[{src}->{dst}] {text} (переведено за 2 сек)"


def analysis_task(notes: List[str]) -> str:
    time.sleep(1.5)
    if not notes:
        return "Анализ: заметок нет."
    total_chars = sum(len(n) for n in notes)
    return (f"Анализ заметок: {len(notes)} шт., "
            f"{total_chars} символов, "
            f"средняя длина {total_chars // len(notes)} симв.")


def weather_task(city: str) -> str:
    time.sleep(1.0)
    return f"Погода в {city}: ясно, 22°C (получено за 1 сек)"


# ============================================================
# АССИСТЕНТ (использует Future)
# ============================================================

class Assistant:
    def __init__(self):
        self.runner = TaskRunner()
        self.notes: List[str] = []
        self.pending: List[Future] = []  # незавершённые задачи

    def start_translation(self, text: str, src: str, dst: str) -> Future:
        f = self.runner.submit(
            f"Перевод «{text}»",
            lambda: translation_task(text, src, dst)
        )
        self.pending.append(f)
        f.add_done_callback(lambda fut: print(
            f"\n[Callback] Задача «{fut.name}» завершена: {fut.result()}"))
        return f

    def start_analysis(self) -> Future:
        f = self.runner.submit(
            "Анализ заметок",
            lambda: analysis_task(self.notes)
        )
        self.pending.append(f)
        f.add_done_callback(lambda fut: print(
            f"\n[Callback] Задача «{fut.name}» завершена: {fut.result()}"))
        return f

    def start_weather(self, city: str) -> Future:
        f = self.runner.submit(
            f"Погода «{city}»",
            lambda: weather_task(city)
        )
        self.pending.append(f)
        f.add_done_callback(lambda fut: print(
            f"\n[Callback] Задача «{fut.name}» завершена: {fut.result()}"))
        return f

    def add_note(self, text: str) -> str:
        self.notes.append(text)
        return f"Заметка сохранена (всего: {len(self.notes)})."

    def pending_status(self) -> str:
        if not self.pending:
            return "Нет запущенных задач."
        lines = ["--- Незавершённые задачи ---"]
        for f in self.pending:
            status = "готово" if f.done() else "выполняется"
            lines.append(f"  - {f.name}: {status}")
        return "\n".join(lines)

    def wait_all(self) -> str:
        if not self.pending:
            return "Нет задач для ожидания."
        lines = ["--- Результаты всех задач ---"]
        for f in self.pending:
            try:
                lines.append(f"  - {f.name}: {f.result(timeout=10)}")
            except Exception as e:
                lines.append(f"  - {f.name}: ошибка ({e})")
        self.pending.clear()
        return "\n".join(lines)


# ---------- Клиент с меню ----------

class App:
    def __init__(self):
        self.assistant = Assistant()

    def run(self):
        print("========================================")
        print("   ИИ-ассистент с навыками (ЛР №15)")
        print("   Паттерн: Future / Promise")
        print("========================================")
        print("1. Запустить перевод (Future)")
        print("2. Запустить анализ заметок (Future)")
        print("3. Запустить погоду (Future)")
        print("4. Добавить заметку")
        print("5. Показать статус задач")
        print("6. Дождаться всех результатов")
        print("0. Выход\n")

        while True:
            choice = input("Ваш выбор: ").strip()
            if choice == "1":
                text = input("Текст: ").strip()
                src = input("Из (en/ru): ").strip() or "en"
                dst = input("В (en/ru): ").strip() or "ru"
                f = self.assistant.start_translation(text, src, dst)
                print(f"Задача запущена: «{f.name}». Результат появится позже.")
            elif choice == "2":
                f = self.assistant.start_analysis()
                print(f"Задача запущена: «{f.name}». Результат появится позже.")
            elif choice == "3":
                city = input("Город: ").strip() or "Москва"
                f = self.assistant.start_weather(city)
                print(f"Задача запущена: «{f.name}». Результат появится позже.")
            elif choice == "4":
                text = input("Текст заметки: ").strip()
                print(self.assistant.add_note(text))
            elif choice == "5":
                print(self.assistant.pending_status())
            elif choice == "6":
                print(self.assistant.wait_all())
            elif choice == "0":
                break
            else:
                print("! Нет такого пункта.")

        # Дожидаемся всех задач перед выходом
        if self.assistant.pending:
            print("\nОжидание завершения оставшихся задач...")
            print(self.assistant.wait_all())
        print("Система завершена.")


if __name__ == "__main__":
    App().run()