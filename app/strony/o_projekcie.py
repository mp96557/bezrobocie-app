"""O projekcie: źródła danych, definicje wskaźników, ograniczenia."""
import streamlit as st

from db import zapytanie

st.title("O projekcie")
st.markdown(
    "Aplikacja powstała w ramach pracy dyplomowej **„Projekt i implementacja aplikacji "
    "bazodanowej do analizy wybranych danych o bezrobociu”**. Umożliwia gromadzenie, "
    "przetwarzanie i analizę danych o bezrobociu w Polsce pobranych z API GUS."
)

# ---------- Statystyki bazy (na żywo) ----------
stat = zapytanie("""
    SELECT COUNT(*) FILTER (WHERE wartosc IS NOT NULL) AS wartosci,
           COUNT(DISTINCT id_zmiennej)                 AS zmienne,
           MIN(rok) AS od_roku, MAX(rok) AS do_roku
    FROM dane.v_wartosci
""").iloc[0]
jednostki = zapytanie("SELECT COUNT(*) AS n FROM dane.jednostka_terytorialna")["n"].iloc[0]

k1, k2, k3, k4 = st.columns(4)
k1.metric("Wartości w bazie", f"{int(stat['wartosci']):,}".replace(",", " "))
k2.metric("Zmienne (wskaźniki)", int(stat["zmienne"]))
k3.metric("Jednostki terytorialne", int(jednostki))
k4.metric("Zakres lat", f"{int(stat['od_roku'])}–{int(stat['do_roku'])}")

# ---------- Źródło danych ----------
st.header("Źródło danych")
st.markdown(
    "- **Bank Danych Lokalnych GUS (BDL)**: dane pobierane automatycznie przez API "
    "(`bdl.stat.gov.pl/api/v1`) w formacie JSON.\n"
    "- Poziomy terytorialne: **Polska, województwa, powiaty**.\n"
    "- Dane roczne; bezrobocie rejestrowane: stan na koniec roku.\n"
    "- Kontury województw na mapie: zbiór *polska-geojson* (licencja MIT)."
)

# ---------- Definicje ----------
st.header("Definicje wskaźników")

with st.expander("Stopa bezrobocia rejestrowanego", expanded=True):
    st.markdown(
        "Stosunek liczby **bezrobotnych zarejestrowanych w powiatowych urzędach pracy** "
        "do liczby cywilnej ludności aktywnej zawodowo, w procentach. Opiera się na danych "
        "administracyjnych: obejmuje osoby, które zarejestrowały się jako bezrobotne "
        "i spełniają warunki określone w przepisach o rynku pracy."
    )

with st.expander("Stopa bezrobocia wg BAEL"):
    st.markdown(
        "Wynik **Badania Aktywności Ekonomicznej Ludności**, czyli reprezentacyjnego "
        "badania ankietowego. Bezrobotnym jest osoba, która nie pracowała, **aktywnie "
        "poszukiwała pracy** (w ciągu 4 tygodni) i była **gotowa ją podjąć** (w ciągu "
        "2 tygodni), zgodnie z definicją Międzynarodowej Organizacji Pracy (ILO). "
        "Ponieważ to badanie na próbie, GUS publikuje też **wskaźnik precyzji** szacunku."
    )

with st.expander("Struktura bezrobotnych"):
    st.markdown(
        "Udział procentowy bezrobotnych zarejestrowanych według **wieku**, "
        "**wykształcenia** i **czasu pozostawania bez pracy**, liczony w bazie danych "
        "(widok `v_struktura`) względem sumy kategorii w danym roku i obszarze."
    )

with st.expander("Bezrobotni pozostający bez pracy ponad 12 miesięcy"):
    st.markdown(
        "Suma kategorii *12–24 miesięcy* i *powyżej 24 miesięcy* w relacji do wszystkich "
        "bezrobotnych (widok `v_bezrobocie_dlugotrwale`). Jest to przybliżenie "
        "bezrobocia długotrwałego. Definicja ustawowa uwzględnia łączny czas "
        "pozostawania w rejestrze w ciągu ostatnich 2 lat, więc wartości mogą się różnić "
        "od oficjalnych statystyk."
    )

with st.expander("Bezrobotni na 1 ofertę pracy"):
    st.markdown(
        "Liczba zarejestrowanych bezrobotnych przypadająca na jedną ofertę pracy "
        "zgłoszoną do urzędów pracy. Wyższa wartość oznacza trudniejszą sytuację "
        "osób szukających pracy na lokalnym rynku."
    )

# ---------- Architektura ----------
st.header("Architektura systemu")
st.markdown(
    "1. **Akwizycja (ETL, Python):** pobieranie danych z API BDL z obsługą stronicowania, "
    "limitów zapytań i błędów sieciowych; zapis metodą *upsert*.\n"
    "2. **Baza danych (PostgreSQL):** schemat gwiazdy (tabela faktów `wartosc` "
    "i tabele wymiarów), widoki analityczne, widok zmaterializowany, role i uprawnienia.\n"
    "3. **Aplikacja (Streamlit, Plotly):** łączy się z bazą kontem z prawem wyłącznie "
    "do odczytu widoków."
)

# ---------- Ograniczenia ----------
st.header("Ograniczenia danych")
st.markdown(
    "- **Różne serie mają różny zakres lat:** bezrobocie rejestrowane od 2004 r., "
    "dane BAEL od 2019 r., oferty pracy od 2020 r.\n"
    "- **Braki danych:** wartości oznaczone w GUS jako niedostępne (atrybut inny "
    "niż „wartość”) są przechowywane jako brak danych, a nie jako zero.\n"
    "- **Dane BAEL** dostępne są dla województw; nie wszystkie województwa mają "
    "wartości w każdym roku.\n"
    "- **Bezrobocie rejestrowane zależy od przepisów i decyzji o rejestracji**, dlatego "
    "różni się od bezrobocia mierzonego w BAEL.\n"
    "- **Zmiany podziału administracyjnego:** niektóre powiaty nie mają danych "
    "za cały okres."
)
# ---------- Autor ----------
st.header("Autor")
st.markdown(
    "**Mateusz Pałgan**  \n"
    "Kierunek: Inżynieria danych (Inżynieria zasobów danych)  \n"
    "Opiekun pracy: dr inż. Michał Pajęcki  \n"
    "Wydział Zarządzania i Modelowania Komputerowego  \n"
    "Politechnika Świętokrzyska, Kielce 2027"
)