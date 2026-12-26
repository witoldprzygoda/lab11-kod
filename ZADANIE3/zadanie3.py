"""Kasa biletowa: sprzedaż ostatnich biletów z wielu wątków."""
import time
from threading import Lock, Thread


def drukuj_bilet(klient):
    """Drukuje bilet i zwraca jego opis; trwa to chwilę.

    Pusta nazwa klienta powoduje wyjątek ValueError.
    """
    if klient == "":
        raise ValueError("brak nazwy klienta")
    time.sleep(0.05)
    return f"bilet: {klient}"


class Kasa:
    """Kasa, w której bilety sprzedaje jednocześnie wiele wątków.

    Atrybut wolne przechowuje liczbę biletów, które można jeszcze sprzedać.
    Każda metoda, która go sprawdza albo zmienia, zajmuje tę samą blokadę.
    """

    def __init__(self, wolne):
        self.wolne = wolne
        # UZUPEŁNIJ (1): utwórz blokadę w self.blokada
        ...

    def sprzedaj(self, klient):
        """Sprzedaje jeden bilet i zwraca jego opis.

        Gdy nie ma wolnych biletów, zwraca None. Gdy drukowanie zakończy
        się wyjątkiem, liczba wolnych biletów się nie zmienia.
        """
        # UZUPEŁNIJ (2): w jednym bloku with z blokadą
        # kasy: gdy self.wolne wynosi 0, zwróć None;
        # wynik drukuj_bilet(klient) zapisz w zmiennej
        # bilet; na końcu zmniejsz self.wolne o 1
        ...
        return bilet

    def zwroc_bilet(self):
        """Przyjmuje zwrot biletu: zwiększa liczbę wolnych o 1."""
        # UZUPEŁNIJ (3): zajmij tę samą blokadę
        # i zwiększ liczbę wolnych biletów o 1
        ...


def obsluz(kasa, klient, wyniki):
    """Praca jednego wątku: sprzedaje bilet i dopisuje wynik do listy."""
    wyniki.append(kasa.sprzedaj(klient))


def obsluz_wszystkich(kasa, klienci):
    """Obsługuje każdego klienta w osobnym wątku i zwraca listę wyników."""
    wyniki = []
    watki = []
    for klient in klienci:
        watek = Thread(target=obsluz, args=(kasa, klient, wyniki))
        watki.append(watek)
    for watek in watki:
        watek.start()
    for watek in watki:
        watek.join()
    return wyniki


if __name__ == "__main__":
    kasa = Kasa(3)
    wyniki = obsluz_wszystkich(kasa, ["Anna", "Jan", "Ewa", "Piotr", "Ola"])
    odmowy = wyniki.count(None)
    print("klienci:", len(wyniki))
    print("sprzedane bilety:", len(wyniki) - odmowy)
    print("odmowy:", odmowy)
    print("wolne bilety:", kasa.wolne)
    kasa.zwroc_bilet()
    print("wolne po zwrocie:", kasa.wolne)
