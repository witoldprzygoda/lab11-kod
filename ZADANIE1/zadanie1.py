"""Serwer z dziennikiem w tle: uruchomienie i zatrzymanie wątku."""
import threading
import time


def dziennik(koniec, odstep):
    """Wypisuje najwyżej 15 wpisów, po jednym co odstep sekund.

    Argument koniec jest zdarzeniem (threading.Event). Po wywołaniu
    koniec.set() dziennik nie wypisuje już żadnego wpisu „ping” i od razu
    kończy pracę wierszem „Dziennik: koniec”.
    """
    for numer in range(1, 16):
        # UZUPEŁNIJ (1): czekaj metodą wait() na sygnał,
        # najwyżej odstep sekund; gdy sygnał nadszedł,
        # przerwij pętlę
        ...
        print(f"  Dziennik: ping {numer}")
    print("  Dziennik: koniec")


def zadanie_serwera(numer, czas_zadania):
    """Symuluje zadanie serwera, które trwa czas_zadania sekund."""
    print(f"Serwer: zadanie {numer}")
    time.sleep(czas_zadania)


def uruchom_serwer(odstep, czas_zadania):
    """Wykonuje w bieżącym wątku trzy zadania serwera.

    W tym samym czasie dziennik działa w tle, w wątku demonicznym.
    Po ostatnim zadaniu funkcja zatrzymuje dziennik i czeka na jego koniec.
    """
    koniec = threading.Event()
    # UZUPEŁNIJ (2): utwórz wątek demoniczny, który wykona
    # dziennik(koniec, odstep), i uruchom ten wątek
    ...
    for numer in range(1, 4):
        zadanie_serwera(numer, czas_zadania)
    # UZUPEŁNIJ (3): ustaw zdarzenie koniec i poczekaj,
    # aż wątek dziennika zakończy pracę
    ...


if __name__ == "__main__":
    print("=== START PROGRAMU ===")
    uruchom_serwer(odstep=0.35, czas_zadania=1.0)
    print("=== KONIEC PROGRAMU ===")
