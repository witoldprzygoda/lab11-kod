import threading

import pytest

from ZADANIE3 import zadanie3
from ZADANIE3.zadanie3 import Kasa

WYSCIG = ("dwa wątki jednocześnie drukowały ostatni bilet: sprawdzenie "
          "liczby wolnych, wydruk i zmniejszenie liczby mają stać w jednym "
          "bloku with self.blokada:, z blokadą utworzoną raz, w __init__")


def jednoczesnie(funkcja, lista_argumentow):
    """Wykonuje funkcję w kilku wątkach, po jednym na każdą krotkę
    argumentów, i zwraca listę wyników. Wyjątek z wątku zgłasza ponownie,
    a wątek, który czeka na blokadę bez końca, oznacza błąd testu."""
    wyniki, bledy = [], []

    def praca(argumenty):
        try:
            wyniki.append(funkcja(*argumenty))
        except Exception as blad:
            bledy.append(blad)

    watki = [threading.Thread(target=praca, args=(argumenty,), daemon=True)
             for argumenty in lista_argumentow]
    for watek in watki:
        watek.start()
    for watek in watki:
        watek.join(5)
        if watek.is_alive():
            pytest.fail(f"{funkcja.__name__}() czeka na blokadę bez końca: "
                        "po każdej sprzedaży, odmowie i po wyjątku blokada "
                        "ma być wolna (instrukcja with zwalnia ją sama)")
    if bledy:
        raise bledy[0]
    return wyniki


def z_limitem(funkcja, *argumenty):
    """Jedno wywołanie funkcji w osobnym wątku, z limitem czasu."""
    return jednoczesnie(funkcja, [argumenty])[0]


class DrukarkaZeSpotkaniem:
    """Zastępuje drukuj_bilet(): wydruk czeka na drugi wątek (najwyżej 0,5 s).
    Bez wspólnej blokady dwa wątki spotykają się tu zawsze, a z blokadą –
    nigdy, bo drugi wątek czeka wtedy na jej zwolnienie."""

    def __init__(self):
        self.bariera = threading.Barrier(2)
        self.spotkania = 0

    def __call__(self, klient):
        try:
            self.bariera.wait(timeout=0.5)
            self.spotkania += 1
        except threading.BrokenBarrierError:
            pass
        return f"bilet: {klient}"


def test_sprzedaz_w_jednym_watku():
    kasa = Kasa(2)
    assert z_limitem(kasa.sprzedaj, "Anna") == "bilet: Anna"
    assert kasa.wolne == 1, "sprzedaż ma zmniejszyć liczbę wolnych biletów o 1"
    assert z_limitem(kasa.sprzedaj, "Jan") == "bilet: Jan"
    assert z_limitem(kasa.sprzedaj, "Ewa") is None, (
        "gdy nie ma wolnych biletów, sprzedaj() ma zwrócić None")
    assert kasa.wolne == 0, "odmowa nie może zmienić liczby wolnych biletów"


def test_jedna_blokada_na_kase():
    kasa, druga = Kasa(2), Kasa(2)
    blokada = kasa.blokada
    assert not isinstance(blokada, type) and hasattr(blokada, "acquire"), (
        "self.blokada ma być obiektem blokady: Lock() z nawiasami")
    assert blokada is not druga.blokada, (
        "każda kasa ma mieć własną blokadę, utworzoną w __init__")
    z_limitem(kasa.sprzedaj, "Anna")
    z_limitem(kasa.zwroc_bilet)
    assert kasa.blokada is blokada, (
        "blokadę tworzymy raz, w __init__; metody zajmują tę samą blokadę")


def test_ostatni_bilet(monkeypatch):
    drukarka = DrukarkaZeSpotkaniem()
    monkeypatch.setattr(zadanie3, "drukuj_bilet", drukarka)
    kasa = Kasa(1)
    wyniki = jednoczesnie(kasa.sprzedaj, [("Anna",), ("Jan",)])
    assert drukarka.spotkania == 0, WYSCIG
    assert len(wyniki) == 2 and wyniki.count(None) == 1, (
        "jest jeden wolny bilet: jeden klient ma dostać bilet, a drugi None")
    assert kasa.wolne == 0


def test_wielu_klientow():
    kasa = Kasa(5)
    klienci = [(f"klient {numer}",) for numer in range(1, 9)]
    wyniki = jednoczesnie(kasa.sprzedaj, klienci)
    assert (len(wyniki), wyniki.count(None), kasa.wolne) == (8, 3, 0), (
        "ośmiu klientów i pięć biletów: ma być pięć sprzedanych, trzy "
        "odmowy i zero wolnych. Typowa przyczyna: " + WYSCIG)


def test_wyjatek_zwalnia_blokade():
    kasa = Kasa(2)
    try:
        z_limitem(kasa.sprzedaj, "")
    except ValueError:
        pass
    else:
        pytest.fail("dla pustej nazwy klienta sprzedaj() ma zakończyć się "
                    "wyjątkiem ValueError: opis biletu zwraca gotowa funkcja "
                    "drukuj_bilet(klient), a wyjątku nie przechwytujemy")
    assert kasa.wolne == 2, (
        "nieudany wydruk nie może zmniejszyć liczby wolnych: najpierw wydruk, "
        "potem zmniejszenie")
    assert z_limitem(kasa.sprzedaj, "Anna") == "bilet: Anna"


def test_odmowa_zwalnia_blokade():
    kasa = Kasa(0)
    assert z_limitem(kasa.sprzedaj, "Anna") is None
    z_limitem(kasa.zwroc_bilet)
    assert kasa.wolne == 1, "zwrot ma zwiększyć liczbę wolnych biletów o 1"
    assert z_limitem(kasa.sprzedaj, "Anna") == "bilet: Anna"


def test_zwrot_czeka_na_blokade():
    kasa = Kasa(0)
    watek = threading.Thread(target=kasa.zwroc_bilet, daemon=True)
    assert kasa.blokada.acquire(timeout=5), "blokada nowej kasy ma być wolna"
    watek.start()
    watek.join(0.3)
    wolne = kasa.wolne
    kasa.blokada.release()
    assert wolne == 0, (
        "zwroc_bilet() zmieniła liczbę wolnych, choć blokadę zajmował "
        "inny wątek: zwrot też ma stać w bloku with self.blokada:")
    watek.join(5)
    assert kasa.wolne == 1, "po zwolnieniu blokady zwrot ma zwiększyć liczbę wolnych"


class BlokadaZPodgladem:
    """Blokada, która przy każdym zwolnieniu zapamiętuje liczbę wolnych."""

    def __init__(self, kasa):
        self.kasa = kasa
        self.blokada = threading.Lock()
        self.wolne_przy_zwolnieniu = []

    def acquire(self, *argumenty, **nazwane):
        return self.blokada.acquire(*argumenty, **nazwane)

    def release(self):
        self.wolne_przy_zwolnieniu.append(self.kasa.wolne)
        self.blokada.release()

    def __enter__(self):
        return self.acquire()

    def __exit__(self, *wyjatek):
        self.release()


def test_zmiana_przed_zwolnieniem_blokady():
    kasa = Kasa(2)
    kasa.blokada = BlokadaZPodgladem(kasa)
    z_limitem(kasa.sprzedaj, "Anna")
    z_limitem(kasa.zwroc_bilet)
    assert kasa.blokada.wolne_przy_zwolnieniu == [1, 2], (
        "liczbę wolnych zmieniamy, zanim blokada zostanie zwolniona, a obie "
        "metody zajmują tę samą blokadę self.blokada")
