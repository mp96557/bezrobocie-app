"""Połączenie aplikacji z bazą danych (konto uzytk_app - tylko odczyt)."""
import sys
from pathlib import Path

import pandas as pd
import streamlit as st
from sqlalchemy import create_engine, text
from sqlalchemy.exc import OperationalError, SQLAlchemyError

# pozwala zaimportować config.py z głównego folderu projektu
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from config import APP_DB_PASSWORD, APP_DB_USER, db_url  # noqa: E402


@st.cache_resource
def silnik():
    """Jedna pula połączeń z bazą na całą aplikację.
    pool_pre_ping sprawdza połączenie przed użyciem - ważne dla bazy w chmurze,
    która po okresie bezczynności zamyka otwarte połączenia."""
    return create_engine(db_url(APP_DB_USER, APP_DB_PASSWORD), pool_pre_ping=True)


@st.cache_data(ttl=3600, show_spinner="Wczytywanie danych...")
def _pobierz(sql, parametry):
    """Wykonuje zapytanie i zwraca wynik jako tabelę pandas (wynik zapamiętywany na godzinę)."""
    with silnik().connect() as conn:
        df = pd.read_sql(text(sql), conn, params=parametry)
    # PostgreSQL zwraca liczby NUMERIC jako Decimal - zamieniamy na zwykłe liczby
    for kolumna in df.columns:
        if df[kolumna].dtype == object:
            try:
                df[kolumna] = pd.to_numeric(df[kolumna])
            except (ValueError, TypeError):
                pass
    return df


def zapytanie(sql, **parametry):
    """Pobiera dane z bazy. Przy problemach wyświetla czytelny komunikat
    zamiast technicznego błędu i zatrzymuje generowanie strony."""
    try:
        return _pobierz(sql, parametry)
    except OperationalError:
        st.error("**Nie można połączyć się z bazą danych.**  \n"
                 "Baza może być chwilowo niedostępna lub wybudzać się po okresie "
                 "bezczynności. Odśwież stronę za kilka sekund.", icon=":material/cloud_off:")
        st.stop()
    except SQLAlchemyError:
        st.error("**Wystąpił błąd podczas pobierania danych.**  \n"
                 "Spróbuj odświeżyć stronę. Jeśli problem się powtarza, "
                 "skontaktuj się z autorem aplikacji.", icon=":material/error:")
        st.stop()


def przycisk_csv(df, nazwa_pliku, etykieta="Pobierz dane (CSV)"):
    """Przycisk pobierania danych. Średnik i przecinek dziesiętny
    sprawiają, że plik otwiera się poprawnie w polskiej wersji Excela."""
    csv = df.to_csv(index=False, sep=";", decimal=",")
    st.download_button(etykieta, csv.encode("utf-8-sig"), file_name=nazwa_pliku,
                       mime="text/csv", icon=":material/download:", key=nazwa_pliku)