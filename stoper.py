"""Stoper: menedżer kontekstu, który mierzy czas bloku with."""
import time


class Stoper:
    """Mierzy czas wykonania bloku with.

    Zmienna po as wskazuje sam stoper. Po bloku – także przerwanym
    wyjątkiem – atrybut czas zawiera liczbę sekund (float), a wyjątek
    z bloku przechodzi dalej (nie jest tłumiony).
    """

    def __init__(self):
        self.czas = None

    def __enter__(self):
        self.poczatek = time.perf_counter()
        return self

    def __exit__(self, typ, wartosc, slad):
        self.czas = time.perf_counter() - self.poczatek
