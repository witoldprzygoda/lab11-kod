import functools
import json
import os
import subprocess
import sys
import threading
import time
from pathlib import Path

import pytest

from ZADANIE2 import zadanie2

KATALOG = Path(__file__).resolve().parents[2]
PROGRAM = """
import json, os
from ZADANIE2 import zadanie2
from ZADANIE2.tests.test_zadanie2 import opis_procesu, dwie_czesci
zadanie2.odliczaj = opis_procesu
zadanie2.podziel = dwie_czesci
wynik = zadanie2.w_procesach(1001)
print(json.dumps({"glowny": os.getpid(), "wynik": wynik}))
"""


def dwie_czesci(ile):
    """Poprawny podział: testy wątków i procesów nie zależą od miejsca (1)."""
    return [ile // 2, ile - ile // 2]


def opis_procesu(ile):
    """Zastępuje odliczaj() w puli: czeka na drugi proces (najwyżej 10 s)
    i zwraca numer procesu, otrzymaną część oraz informację o spotkaniu."""
    katalog = Path(os.environ["LAB11_SPOTKANIE"])
    (katalog / str(ile)).touch()
    granica = time.monotonic() + 10
    while len(os.listdir(katalog)) < 2 and time.monotonic() < granica:
        time.sleep(0.01)
    return [os.getpid(), ile, len(os.listdir(katalog)) == 2]


class Szpieg:
    """Zastępuje odliczaj() w wątkach. Dwa wątki spotykają się na barierze:
    jeśli drugi wątek nie rusza, dopóki pierwszy pracuje, spotkania nie ma."""

    def __init__(self, dluzsza):
        self.dluzsza = dluzsza
        self.bariera = threading.Barrier(2)
        self.watki = []
        self.czesci = []
        self.spotkania = []
        self.zakonczone = []

    def __call__(self, ile):
        self.watki.append(threading.current_thread())
        self.czesci.append(ile)
        try:
            self.bariera.wait(timeout=2)
            self.spotkania.append(ile)
        except threading.BrokenBarrierError:
            pass
        if ile == self.dluzsza:
            time.sleep(0.3)
        self.zakonczone.append(ile)


@functools.cache
def przebieg(dluzsza):
    """Jedno wywołanie w_watkach(1001) ze szpiegiem zamiast odliczaj();
    wątek, który dostał część dluzsza, kończy pracę 0,3 s po drugim."""
    szpieg = Szpieg(dluzsza)
    with pytest.MonkeyPatch.context() as podmiana:
        podmiana.setattr(zadanie2, "podziel", dwie_czesci)
        podmiana.setattr(zadanie2, "odliczaj", szpieg)
        zadanie2.w_watkach(1001)
        szpieg.przed_powrotem = sorted(szpieg.zakonczone)
        for watek in threading.enumerate():
            if watek is not threading.current_thread():
                watek.join(5)
    return szpieg


@pytest.fixture(scope="module")
def pula(tmp_path_factory):
    """Wynik w_procesach(1001) z osobnego programu, z limitem czasu."""
    katalog = str(tmp_path_factory.mktemp("pula"))
    try:
        program = subprocess.run([sys.executable, "-c", PROGRAM], cwd=KATALOG,
                                 capture_output=True, text=True, timeout=60,
                                 env=os.environ | {"LAB11_SPOTKANIE": katalog})
    except subprocess.TimeoutExpired:
        pytest.fail("w_procesach() nie kończy pracy w ciągu 60 s")
    assert program.returncode == 0, (
        "w_procesach() zakończyła się błędem:\n" + program.stderr[-600:])
    return json.loads(program.stdout)


def test_podzial_liczby_parzystej():
    assert zadanie2.podziel(10) == [5, 5], "podziel(10) ma zwrócić listę [5, 5]"


def test_podzial_liczby_nieparzystej():
    for ile in (1, 7, 1001, 50_000_001):
        czesci = list(zadanie2.podziel(ile))
        assert len(czesci) == 2, "podziel() ma zwrócić dwie części"
        assert all(isinstance(czesc, int) for czesc in czesci), (
            "części mają być liczbami całkowitymi: dzielimy operatorem //")
        assert sum(czesci) == ile, (
            f"suma części {czesci} ma być równa {ile}: druga część to "
            "cała pozostała praca, a nie druga taka sama połowa")
        assert abs(czesci[0] - czesci[1]) <= 1, "części mają się różnić najwyżej o 1"


def test_dwa_watki_pracuja_jednoczesnie():
    szpieg = przebieg(501)
    assert len(szpieg.watki) == 2, (
        "odliczaj() ma się wykonać dwa razy: raz w każdym wątku")
    assert threading.main_thread() not in szpieg.watki, (
        "odliczaj() wykonał wątek główny: wątki uruchamia start(), nie run()")
    assert len(szpieg.spotkania) == 2, (
        "wątki pracowały jeden po drugim: najpierw wywołaj start() dla "
        "wszystkich wątków, a dopiero w drugiej pętli join()")


def test_czesci_w_watkach():
    assert sorted(przebieg(501).czesci) == [500, 501], (
        "każdy wątek ma dostać jedną część z listy podziel(ile)")


@pytest.mark.parametrize("dluzsza", [500, 501])
def test_watki_zakonczone_po_powrocie(dluzsza):
    assert przebieg(dluzsza).przed_powrotem == [500, 501], (
        "w_watkach() ma wrócić dopiero po zakończeniu obu wątków: join() "
        "wywołujemy dla każdego wątku z listy")


def test_wyniki_z_innych_procesow(pula):
    assert pula["wynik"] is not None, (
        "w_procesach() zwróciła None: sprawdź return i nie wstawiaj do "
        "funkcji warunku if __name__, bo wywołuje ją gotowy blok na końcu pliku")
    assert isinstance(pula["wynik"], list) and len(pula["wynik"]) == 2, (
        "w_procesach() ma zwrócić listę dwóch wyników: return pula.map(…)")
    assert pula["glowny"] not in [numer for numer, _, _ in pula["wynik"]], (
        "odliczaj() wykonał proces główny: zadania zlecamy puli procesów")


def test_czesci_w_procesach(pula):
    assert pula["wynik"] is not None, (
        "w_procesach() zwróciła None: sprawdź return i nie wstawiaj do "
        "funkcji warunku if __name__, bo wywołuje ją gotowy blok na końcu pliku")
    assert sorted(ile for _, ile, _ in pula["wynik"]) == [500, 501], (
        "pula ma dostać dwie części pracy: pula.map(odliczaj, podziel(ile))")


def test_procesy_pracuja_jednoczesnie(pula):
    assert pula["wynik"] is not None, (
        "w_procesach() zwróciła None: sprawdź return i nie wstawiaj do "
        "funkcji warunku if __name__, bo wywołuje ją gotowy blok na końcu pliku")
    assert all(spotkanie for _, _, spotkanie in pula["wynik"]), (
        "części pracy liczono jedną po drugiej: tworzymy pulę dwóch procesów "
        "i zlecamy jej obie części jednym wywołaniem pula.map(…)")
