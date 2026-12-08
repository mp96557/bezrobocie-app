"""Połączenie aplikacji z bazą danych (konto uzytk_app - tylko odczyt)."""
import sys
from pathlib import Path

import pandas as pd
import streamlit as st
from sqlalchemy import create_engine, text

# pozwala zaimportować config.py z głównego folderu projektu
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from config import APP_DB_PASSWORD, APP_DB_USER, db_url  # noqa: E402


@st.cache_resource
def silnik():
    """Jedno połączenie z bazą na całą aplikację."""
    return create_engine(db_url(APP_DB_USER, APP_DB_PASSWORD))


@st.cache_data(ttl=3600)
def zapytanie(sql, **parametry):
    """Wykonuje zapytanie SQL i zwraca wynik jako tabelę pandas.
    Wyniki są zapamiętywane na godzinę (cache), żeby aplikacja działała szybko."""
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



def przycisk_csv(df, nazwa_pliku, etykieta="Pobierz dane (CSV)"):
    """Przycisk pobierania danych. Średnik i przecinek dziesiętny
    sprawiają, że plik otwiera się poprawnie w polskiej wersji Excela."""
    csv = df.to_csv(index=False, sep=";", decimal=",")
    st.download_button(etykieta, csv.encode("utf-8-sig"), file_name=nazwa_pliku,
                       mime="text/csv", icon=":material/download:", key=nazwa_pliku)