import subprocess
import sys
import threading
import time
from pathlib import Path
from types import SimpleNamespace

import pytest

from ZADANIE1 import zadanie1

KATALOG = Path(__file__).resolve().parents[2]
KONIEC = "  Dziennik: koniec"


class ZdarzeniePoProbach:
    """Zastępuje threading.Event: zostaje ustawione podczas wywołania wait()
    o podanym numerze; nie czeka, tylko zapamiętuje czasy czekania."""

    def __init__(self, ktore):
        self.ktore = ktore
        self.czasy = []
        self.sprawdzenia = 0
        self.ustawione = False

    def wait(self, timeout=None):
        self.czasy.append(timeout)
        if len(self.czasy) > 50:
            pytest.fail("dziennik wywołuje wait() w pętli bez końca: po "
                        "sygnale wait() zwraca True i pętlę trzeba przerwać")
        if len(self.czasy) >= self.ktore:
            self.ustawione = True
        return self.ustawione

    def is_set(self):
        self.sprawdzenia += 1
        if self.sprawdzenia > 50:
            pytest.fail("dziennik sprawdza is_set() w pętli bez końca")
        return self.ustawione


class Szpieg:
    """Zastępuje funkcję dziennik(): zapamiętuje swój wątek i zdarzenie."""

    def __init__(self):
        self.watek = None
        self.argumenty = None
        self.sygnal = False
        self.zakonczony = False
        self.wystartowal = threading.Event()

    def __call__(self, koniec, odstep):
        self.watek = threading.current_thread()
        self.argumenty = (koniec, odstep)
        self.wystartowal.set()
        self.sygnal = koniec.wait(1)
        koniec.set()
        time.sleep(0.3)
        self.zakonczony = True


@pytest.fixture(scope="module")
def szpieg():
    """Jeden przebieg serwera ze szpiegiem zamiast dziennika; pierwsze
    zadanie serwera sprawdza tylko, czy wątek w tle już działa."""
    szpieg = Szpieg()

    def zadanie(numer, czas_zadania):
        if numer == 1:
            szpieg.przed_zadaniem = szpieg.wystartowal.wait(1)

    with pytest.MonkeyPatch.context() as podmiana:
        podmiana.setattr(zadanie1, "dziennik", szpieg)
        podmiana.setattr(zadanie1, "zadanie_serwera", zadanie)
        podmiana.setattr(zadanie1, "time", SimpleNamespace(sleep=lambda czas: None))
        try:
            zadanie1.uruchom_serwer(odstep=0.25, czas_zadania=0)
        except RuntimeError as blad:
            pytest.fail(f"wątek dziennika nie działa ({blad}): po utworzeniu "
                        "wątku wywołaj start(), a dopiero po zadaniach join()")
        szpieg.przed_powrotem = szpieg.zakonczony
    return szpieg


def uruchom_w_programie(odstep, czas_zadania, limit=8):
    """Wykonuje uruchom_serwer() w osobnym programie; None, gdy funkcja nie
    kończy pracy. Limit odlicza strażnik wewnątrz programu, więc nie
    obejmuje on czasu uruchomienia interpretera na obciążonym komputerze."""
    kod = ("import os, threading\n"
           "from ZADANIE1 import zadanie1\n"
           f"straznik = threading.Timer({limit}, os._exit, args=(99,))\n"
           "straznik.daemon = True\n"
           "straznik.start()\n"
           f"zadanie1.uruchom_serwer({odstep}, {czas_zadania})\n")
    program = subprocess.run([sys.executable, "-X", "utf8", "-c", kod],
                             cwd=KATALOG, capture_output=True,
                             encoding="utf-8", timeout=120)
    return None if program.returncode == 99 else program


def test_dziennik_wypisuje_do_sygnalu(capsys):
    zadanie1.dziennik(ZdarzeniePoProbach(4), 0.01)
    wiersze = capsys.readouterr().out.splitlines()
    assert wiersze[-1:] == [KONIEC], (
        "dziennik zawsze kończy pracę wierszem „Dziennik: koniec”: po "
        "sygnale przerywamy tylko pętlę (break), a nie całą funkcję")
    assert wiersze[:-1] == [f"  Dziennik: ping {n}" for n in (1, 2, 3)], (
        "zdarzenie zostało ustawione podczas czwartego czekania, więc mają "
        "powstać trzy wpisy: sprawdź wartość, którą zwraca "
        "koniec.wait(odstep), i po sygnale przerwij pętlę przed wpisem")


def test_dziennik_czeka_podany_odstep(capsys):
    zdarzenie = ZdarzeniePoProbach(3)
    zadanie1.dziennik(zdarzenie, 0.01)
    assert zdarzenie.czasy, (
        "dziennik nie czeka na zdarzenie: użyj koniec.wait(odstep) zamiast "
        "time.sleep(odstep), którego sygnał nie przerywa")
    assert set(zdarzenie.czasy) == {0.01}, (
        "koniec.wait() dostaje odstep, czyli najdłuższy czas czekania; bez "
        "argumentu czekałoby na sygnał bez końca")


def test_dziennik_w_watku_demonicznym(szpieg):
    assert szpieg.watek is not None, "funkcja dziennik() nie została uruchomiona"
    assert szpieg.watek is not threading.main_thread(), (
        "dziennik() ma działać w nowym wątku: przekaż funkcję bez nawiasów "
        "(target=dziennik) i wywołaj start(), a nie run()")
    assert szpieg.przed_zadaniem, (
        "wątek dziennika uruchamiamy przed pierwszym zadaniem serwera")
    assert szpieg.watek.daemon, "wątek dziennika ma być demoniczny: daemon=True"


def test_argumenty_dziennika(szpieg):
    assert szpieg.argumenty is not None, "funkcja dziennik() nie została uruchomiona"
    koniec, odstep = szpieg.argumenty
    assert isinstance(koniec, threading.Event) and odstep == 0.25, (
        "dziennik() ma dostać zdarzenie i odstęp: args=(koniec, odstep)")


def test_zatrzymanie_dziennika(szpieg):
    assert szpieg.watek not in (None, threading.main_thread()), (
        "dziennik() nie działa w nowym wątku: najpierw popraw miejsce (2)")
    assert szpieg.sygnal, (
        "dziennik nie dostał sygnału: po zadaniach serwera wywołaj "
        "koniec.set(), a dopiero potem join()")
    assert szpieg.przed_powrotem, (
        "uruchom_serwer() ma wrócić dopiero po zakończeniu wątku dziennika: "
        "po koniec.set() wywołaj join()")


def test_przebieg_serwera():
    wynik = uruchom_w_programie(odstep=0.5, czas_zadania=0.02)
    assert wynik is not None, "uruchom_serwer() nie kończy pracy"
    wiersze = wynik.stdout.splitlines()
    serwer = [wiersz for wiersz in wiersze if wiersz.startswith("Serwer")]
    assert serwer == [f"Serwer: zadanie {numer}" for numer in (1, 2, 3)], (
        "uruchom_serwer() zakończyła się błędem; " + wynik.stderr[-300:])
    assert wiersze[-1] == KONIEC, (
        "ostatni wiersz ma pochodzić z dziennika: uruchom_serwer() ma "
        "ustawić zdarzenie koniec i poczekać na zakończenie wątku")


def test_dlugi_odstep_nie_opoznia_konca():
    wynik = uruchom_w_programie(odstep=60, czas_zadania=0)
    assert wynik is not None, (
        "sygnał nie przerwał czekania dziennika (odstęp 60 s): czekamy "
        "przez koniec.wait(odstep), a przed join() wywołujemy koniec.set()")
    assert KONIEC in wynik.stdout.splitlines(), (
        "dziennik nie zakończył pracy po sygnale; " + wynik.stderr[-300:])
