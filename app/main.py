"""Aplikacja do analizy danych o bezrobociu w Polsce - punkt startowy i menu."""
import streamlit as st

st.set_page_config(page_title="Bezrobocie w Polsce", page_icon="📊", layout="wide")

strony = [
    st.Page("strony/przeglad.py",   title="Przegląd",             icon=":material/dashboard:", default=True),
    st.Page("strony/mapa.py",       title="Mapa województw",      icon=":material/map:"),
    st.Page("strony/struktura.py",  title="Struktura bezrobocia", icon=":material/groups:"),
    st.Page("strony/powiaty.py",    title="Powiaty",              icon=":material/location_city:"),
    st.Page("strony/porownania.py", title="Porównania",           icon=":material/compare_arrows:"),
    st.Page("strony/o_projekcie.py", title="O projekcie",          icon=":material/info:"),
]

st.navigation(strony).run()

st.sidebar.divider()
st.sidebar.caption("Źródło danych: Bank Danych Lokalnych GUS (API BDL)")