# Aplikacja bazodanowa do analizy danych o bezrobociu w Polsce

Projekt zrealizowany w ramach pracy dyplomowej **„Projekt i implementacja aplikacji bazodanowej do analizy wybranych danych o bezrobociu”**.

System pobiera dane o bezrobociu z API Banku Danych Lokalnych GUS, zapisuje je w relacyjnej bazie PostgreSQL i udostępnia ich analizę w aplikacji webowej (Streamlit).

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
