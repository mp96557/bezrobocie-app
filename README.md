# Aplikacja bazodanowa do analizy danych o bezrobociu w Polsce

Projekt zrealizowany w ramach pracy dyplomowej **„Projekt i implementacja aplikacji bazodanowej do analizy wybranych danych o bezrobociu”**.

System pobiera dane o bezrobociu z API Banku Danych Lokalnych GUS, zapisuje je w relacyjnej bazie PostgreSQL i udostępnia ich analizę w aplikacji webowej (Streamlit).

**Autor:** Mateusz Pałgan
**Kierunek:** Inżynieria danych, Wydział Zarządzania i Modelowania Komputerowego, Politechnika Świętokrzyska
**Opiekun pracy:** dr inż. Michał Pajęcki

---

## Funkcjonalności

- **Akwizycja danych z API GUS (BDL)** – automatyczne pobieranie z obsługą stronicowania, limitów zapytań (HTTP 429), błędów serwera (5xx) i zerwanych połączeń.
- **Relacyjna baza danych** – schemat gwiazdy (tabela faktów + tabele wymiarów), 3. postać normalna, hierarchia jednostek terytorialnych.
- **Kontrola jakości danych** – wartości oznaczone przez GUS jako niedostępne zapisywane są jako brak danych (NULL), a nie jako zero.
- **Widoki analityczne** – zmiana rok do roku, rankingi, struktura procentowa, bezrobocie długotrwałe, porównanie z BAEL, rynek pracy.
- **Plan uprawnień** – osobne role dla administratora, procesu importu i aplikacji (zasada najmniejszych uprawnień).
- **Aplikacja** – przegląd, mapa województw, struktura bezrobocia, powiaty, porównania (korelacja Pearsona), eksport danych do CSV.

## Zakres danych

| Wskaźnik | Temat BDL | Lata |
|---|---|---|
| Stopa bezrobocia rejestrowanego | zmienna 60270 | 2004–2025 |
| Bezrobotni wg wieku i płci | P1946 | 2004–2025 |
| Bezrobotni wg wykształcenia i płci | P1947 | 2004–2025 |
| Bezrobotni wg czasu pozostawania bez pracy i płci | P1948 | 2004–2025 |
| Bezrobotni na 1 ofertę pracy | P4334 | 2020–2025 |
| Stopa bezrobocia wg BAEL | P4159 | 2019–2025 |

Poziomy terytorialne: Polska, województwa, powiaty. Łącznie 55 zmiennych i ok. 480 tys. wartości.

## Technologie

- **Python** 3.12+ (testowane na 3.15) – `requests`, `pandas`, `psycopg`, `SQLAlchemy`, `python-dotenv`
- **PostgreSQL** 17+ (testowane na 19) – wymagane m.in. ze względu na uprawnienie `MAINTAIN` i `UNIQUE NULLS NOT DISTINCT`
- **Streamlit** i **Plotly** – aplikacja i wykresy
- **API BDL GUS** – źródło danych

## Struktura projektu

```
bezrobocie_app/
├── .env                    # hasła i klucz API (nie trafia do repozytorium)
├── .env.example            # wzór pliku .env
├── config.py               # wczytywanie ustawień z .env
├── requirements.txt        # lista bibliotek
├── sql/
│   ├── 01_schema.sql       # tabele, klucze, indeksy, słowniki
│   ├── 02_views.sql        # widoki analityczne i widok zmaterializowany
│   └── 03_roles.sql        # role i uprawnienia
├── etl/
│   ├── bdl_client.py       # klient API BDL (stronicowanie, ponawianie zapytań)
│   ├── katalog_zmiennych.py# wybrane zmienne i ich ustandaryzowany opis
│   ├── transform.py        # przekształcenie odpowiedzi API na wiersze tabel
│   ├── load.py             # zapis do bazy (upsert), historia importów
│   └── run_import.py       # uruchomienie pełnego importu
├── app/
│   ├── main.py             # punkt startowy i menu aplikacji
│   ├── db.py               # połączenie z bazą (konto tylko do odczytu)
│   ├── wojewodztwa.geojson # kontury województw do mapy
│   └── strony/             # strony aplikacji
├── data/raw/               # surowe dane pomocnicze z eksploracji API
└── docs/                   # dokumentacja, diagramy, kopia bazy
```

W głównym folderze znajdują się też skrypty pomocnicze użyte na etapie rozpoznania API (wyszukiwanie tematów i zmiennych, sprawdzanie zakresu lat).

---

## Instalacja i uruchomienie (Windows)

### 1. Wymagane programy

- Python 3.12 lub nowszy (przy instalacji zaznaczyć *Add python.exe to PATH*)
- PostgreSQL 17 lub nowszy (z narzędziem pgAdmin)

### 2. Środowisko Pythona

W folderze projektu, w terminalu PowerShell:

```
py -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

Jeśli aktywacja zgłasza błąd *running scripts is disabled*, jednorazowo wykonać:

```
Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
```

### 3. Plik konfiguracyjny `.env`

Skopiować `.env.example` jako `.env` i uzupełnić:

```
DB_HOST=localhost
DB_PORT=5432
DB_NAME=bezrobocie
DB_USER=postgres
DB_PASSWORD=haslo_uzytkownika_postgres
BDL_API_KEY=klucz_api_gus
APP_DB_USER=uzytk_app
APP_DB_PASSWORD=haslo_konta_aplikacji
```

Klucz API BDL można bezpłatnie uzyskać na stronie api.stat.gov.pl (bez klucza API działa z niższymi limitami zapytań).

### 4. Baza danych

W pgAdminie utworzyć pustą bazę o nazwie **`bezrobocie`**. Następnie wybrać **jeden** z wariantów:

#### Wariant A – odtworzenie z kopii (szybki, bez pobierania danych)

```
& "C:\Program Files\PostgreSQL\19\bin\pg_restore.exe" -U postgres -d bezrobocie --no-owner --no-privileges docs\bezrobocie.dump
```

(numer wersji w ścieżce dostosować do zainstalowanego PostgreSQL), a potem wykonać krok 5.

#### Wariant B – budowa od zera z pobraniem danych z API GUS

1. W pgAdminie (Query Tool) uruchomić `sql/01_schema.sql`.
2. W terminalu uruchomić import (ok. 10 minut):
   ```
   python -m etl.run_import
   ```
   Do szybkiego testu: `python -m etl.run_import --test` (tylko 3 zmienne).
3. W pgAdminie uruchomić `sql/02_views.sql`.
4. Wykonać krok 5.

### 5. Role i uprawnienia

W pgAdminie uruchomić `sql/03_roles.sql`, a następnie ustawić hasła kont (takie same jak w pliku `.env`):

```sql
ALTER ROLE uzytk_etl PASSWORD 'haslo_konta_importu';
ALTER ROLE uzytk_app PASSWORD 'haslo_konta_aplikacji';
```

### 6. Uruchomienie aplikacji

```
streamlit run app/main.py
```

Aplikacja otworzy się w przeglądarce pod adresem http://localhost:8501.

---

## Aktualizacja danych

Gdy GUS opublikuje nowe dane, wystarczy ponownie uruchomić:

```
python -m etl.run_import
```

Import działa w trybie *upsert* – dopisuje nowe wartości i aktualizuje istniejące bez tworzenia duplikatów, a na końcu odświeża widok zmaterializowany. Przebieg każdego importu zapisywany jest w tabeli `dane.import_log`. Aplikacja przechowuje wyniki zapytań w pamięci podręcznej przez godzinę – aby od razu zobaczyć nowe dane, należy ją zrestartować lub wybrać w menu aplikacji *Clear cache*.

**Uwaga:** ponowne uruchomienie `01_schema.sql` usuwa wszystkie dane z bazy.

## Obiekty bazy danych (schemat `dane`)

| Obiekt | Typ | Opis |
|---|---|---|
| `wartosc` | tabela faktów | wartości wskaźników (zmienna × jednostka × okres) |
| `zmienna`, `temat`, `jednostka_miary` | wymiary | opis wskaźników |
| `jednostka_terytorialna`, `poziom_terytorialny` | wymiary | hierarchia Polska → województwa → powiaty |
| `okres`, `atrybut` | wymiary | lata oraz status wartości z GUS |
| `import_log` | tabela techniczna | historia importów |
| `v_wartosci` | widok | wszystkie dane z opisami |
| `v_stopa_bezrobocia` | widok | stopa bezrobocia, zmiana r/r, ranking |
| `v_struktura` | widok | udział procentowy kategorii |
| `v_bezrobocie_dlugotrwale` | widok | udział bezrobotnych bez pracy ponad 12 miesięcy |
| `v_rejestrowane_vs_bael` | widok | porównanie bezrobocia rejestrowanego i BAEL |
| `v_rynek_pracy` | widok | stopa bezrobocia a bezrobotni na 1 ofertę |
| `mv_podsumowanie_jednostek` | widok zmaterializowany | podsumowanie wskaźników dla aplikacji |

## Role i uprawnienia

| Rola | Użytkownik | Uprawnienia |
|---|---|---|
| `rola_admin` | – | pełne prawa do schematu `dane` |
| `rola_etl` | `uzytk_etl` | odczyt i zapis tabel (bez usuwania), odświeżanie widoku zmaterializowanego |
| `rola_analityk` | `uzytk_app` | wyłącznie odczyt widoków i słowników (bez dostępu do tabel `wartosc` i `import_log`) |

## Źródła i licencje

- Dane: **Bank Danych Lokalnych GUS**, API BDL (bdl.stat.gov.pl).
- Kontury województw: zbiór **polska-geojson** (github.com/ppatrzyk/polska-geojson), licencja MIT.
