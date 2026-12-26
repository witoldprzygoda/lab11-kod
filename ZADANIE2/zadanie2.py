"""Odliczanie w jednym wątku, w dwóch wątkach i w dwóch procesach."""
import os
from multiprocessing import Pool
from threading import Thread

from stoper import Stoper

ILE = 100_000_000


def odliczaj(ile):
    """Odlicza od ile do zera i zwraca numer procesu, w którym odlicza."""
    while ile > 0:
        ile -= 1
    return os.getpid()


def podziel(ile):
    """Dzieli pracę na dwie części: zwraca listę dwóch liczb całkowitych.

    Suma części jest równa ile, a części różnią się najwyżej o 1:
    podziel(10) zwraca [5, 5], a podziel(7) zwraca [3, 4].
    """
    # UZUPEŁNIJ (1): pierwsza część to połowa pracy
    # (dzielenie całkowite), a druga – pozostała praca
    ...


def w_watkach(ile):
    """Odlicza w dwóch wątkach; wraca, gdy oba skończą pracę."""
    watki = []
    for czesc in podziel(ile):
        watek = Thread(target=odliczaj, args=(czesc,))
        watki.append(watek)
    # UZUPEŁNIJ (2): uruchom wszystkie wątki z listy,
    # a potem poczekaj na zakończenie każdego z nich
    ...


def w_procesach(ile):
    """Odlicza w puli dwóch procesów; zwraca listę wyników odliczaj()."""
    # UZUPEŁNIJ (3): utwórz pulę dwóch procesów, zleć
    # jej odliczaj() dla obu części z podziel(ile)
    # i zwróć listę wyników
    ...


if __name__ == "__main__":
    print("proces główny:", os.getpid())
    with Stoper() as stoper:
        odliczaj(ILE)
    print(f"1 wątek:   {stoper.czas:.2f} s")
    with Stoper() as stoper:
        w_watkach(ILE)
    print(f"2 wątki:   {stoper.czas:.2f} s")
    with Stoper() as stoper:
        numery = w_procesach(ILE)
    print(f"2 procesy: {stoper.czas:.2f} s")
    print("numery procesów:", numery)
