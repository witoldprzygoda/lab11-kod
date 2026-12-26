# Lab. 11 – wątki i procesy

Pliki początkowe zadań. W plikach `zadanie1.py`, `zadanie2.py` i `zadanie3.py` uzupełniamy tylko miejsca oznaczone komentarzem `# UZUPEŁNIJ`: wielokropek `...` zastępujemy kodem. Pozostałych części plików, nazw klas i funkcji, pliku `stoper.py` oraz plików z katalogów `tests` nie zmieniamy.

| Zadanie | Plik | Temat |
|---|---|---|
| 1 | `ZADANIE1/zadanie1.py` | Serwer z dziennikiem w tle: wątek demoniczny i zdarzenie `Event` |
| 2 | `ZADANIE2/zadanie2.py` | Odliczanie w wątkach i w procesach: `start()`, `join()` i `Pool` |
| 3 | `ZADANIE3/zadanie3.py` | Sprzedaż ostatnich biletów: klasa `Kasa` z blokadą `Lock` |

Plik `stoper.py` jest gotowy: klasa `Stoper` mierzy czas wykonania bloku `with`. Używa jej przykład z zadania 2.

## Środowisko i testy

Polecenia wydajemy w katalogu głównym repozytorium.

```bash title="Terminal"
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m pytest
```

W Windows środowisko aktywujemy poleceniem `.venv\Scripts\Activate.ps1`. Testy jednego zadania uruchamiamy np. poleceniem `python -m pytest ZADANIE1`.

## Przykłady

Przykład z pliku zadania uruchamiamy z katalogu głównego opcją `-m`, z kropką zamiast ukośnika i bez rozszerzenia `.py`:

```bash title="Terminal"
python -m ZADANIE2.zadanie2
```

Polecenie `python ZADANIE2/zadanie2.py` kończy się błędem `ModuleNotFoundError: No module named 'stoper'`, bo Python szuka
wtedy pliku `stoper.py` w katalogu `ZADANIE2`, a nie w katalogu głównym.
