"""Mapa województw: kartogram wybranego wskaźnika."""
import json
from pathlib import Path

import plotly.express as px
import streamlit as st

from db import przycisk_csv, zapytanie

PLIK_MAPY = Path(__file__).resolve().parent.parent / "wojewodztwa.geojson"

WSKAZNIKI = {
    "Stopa bezrobocia (%)": "stopa",
    "Zmiana stopy rok do roku (pp)": "zmiana_pp",
    "Udział młodych do 24 lat (%)": "udzial_mlodych_proc",
    "Udział bez pracy ponad 12 mies. (%)": "udzial_dlugotrwale_proc",
}


def normalizuj(nazwa):
    """'województwo małopolskie' / 'MAŁOPOLSKIE' -> 'małopolskie'"""
    return str(nazwa).lower().replace("województwo", "").strip()


@st.cache_data
def wczytaj_mape(nazwy_wojewodztw):
    """Wczytuje kontury i dopisuje do każdego województwa nazwę zgodną z danymi GUS."""
    geo = json.loads(PLIK_MAPY.read_text(encoding="utf-8"))
    cel = {normalizuj(n) for n in nazwy_wojewodztw}
    for obiekt in geo["features"]:
        for wartosc in obiekt["properties"].values():
            if normalizuj(wartosc) in cel:
                obiekt["properties"]["nazwa_gus"] = normalizuj(wartosc)
                break
    return geo


st.title("Mapa województw")
st.caption("Wybrane wskaźniki bezrobocia rejestrowanego w województwach. "
           "Źródło danych: BDL GUS; kontury województw: polska-geojson (licencja MIT).")

if not PLIK_MAPY.exists():
    st.error("Brak pliku app/wojewodztwa.geojson - pobierz go zgodnie z instrukcją.")
    st.stop()

# ---------- Dane i filtry ----------
dane = zapytanie("""
    SELECT jednostka, rok, stopa, zmiana_pp, udzial_mlodych_proc, udzial_dlugotrwale_proc
    FROM dane.mv_podsumowanie_jednostek
    WHERE id_poziomu = 2
""")
rok = int(st.sidebar.selectbox("Rok", sorted(dane["rok"].unique(), reverse=True)))
nazwa_wsk = st.sidebar.radio("Wskaźnik", list(WSKAZNIKI))
kolumna = WSKAZNIKI[nazwa_wsk]

d = dane[dane["rok"] == rok].copy()
d["nazwa_gus"] = d["jednostka"].map(normalizuj)
d["Województwo"] = d["jednostka"].str.capitalize()

geo = wczytaj_mape(tuple(d["jednostka"]))
dopasowane = sum("nazwa_gus" in o["properties"] for o in geo["features"])
if dopasowane < 16:
    st.warning(f"Dopasowano {dopasowane} z 16 województw do konturów mapy.")

# ---------- Mapa + ranking ----------
lewa, prawa = st.columns([3, 1])

with lewa:
    zmiana = kolumna == "zmiana_pp"
    fig = px.choropleth(
        d, geojson=geo, locations="nazwa_gus", featureidkey="properties.nazwa_gus",
        color=kolumna, hover_name="Województwo",
        color_continuous_scale="RdBu_r" if zmiana else "Reds",
        color_continuous_midpoint=0 if zmiana else None,
        labels={kolumna: nazwa_wsk},
    )
    fig.update_geos(fitbounds="locations", visible=False)
    fig.update_layout(height=620, margin=dict(l=0, r=0, t=10, b=0))
    st.plotly_chart(fig, width="stretch")

with prawa:
    st.subheader(f"Ranking {rok}")
    ranking = (d[["Województwo", kolumna]].dropna()
               .sort_values(kolumna, ascending=False)
               .rename(columns={kolumna: nazwa_wsk}))
    st.dataframe(ranking, hide_index=True, height=600,
                 column_config={nazwa_wsk: st.column_config.NumberColumn(format="%.1f")})

przycisk_csv(d[["Województwo", "rok", "stopa", "zmiana_pp", "udzial_mlodych_proc",
                "udzial_dlugotrwale_proc"]], f"wojewodztwa_wskazniki_{rok}.csv")