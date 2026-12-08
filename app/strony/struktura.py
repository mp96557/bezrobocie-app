"""Struktura bezrobocia: wiek, wykształcenie, czas pozostawania bez pracy."""
import plotly.express as px
import streamlit as st

from db import przycisk_csv, zapytanie


st.title("Struktura bezrobocia")
st.caption("Bezrobotni zarejestrowani według wieku, wykształcenia i czasu pozostawania "
           "bez pracy (stan na koniec roku). Źródło: BDL GUS.")

# Kolejność kategorii na wykresach
KOLEJNOSC = {
    "wiek": ["24 lata i mniej", "25-34 lata", "35-44 lata", "45-54 lata", "55 lat i więcej"],
    "wykształcenie": ["wyższe", "policealne i średnie zawodowe", "średnie ogólnokształcące",
                      "zasadnicze zawodowe/branżowe",
                      "gimnazjalne, podstawowe i niepełne podstawowe"],
    "czas bez pracy": ["do 3 miesięcy", "3-6 miesięcy", "6-12 miesięcy",
                       "12-24 miesięcy", "powyżej 24 miesięcy"],
}
ETYKIETY = {"udzial_proc": "Udział (%)", "kategoria": "", "rok": "Rok", "plec": "Płeć"}

# ---------- Filtry ----------
jednostki = zapytanie("""
    SELECT id_jednostki, nazwa FROM dane.jednostka_terytorialna
    WHERE id_poziomu IN (0, 2) ORDER BY id_poziomu, nazwa
""")
jednostki["nazwa"] = jednostki["nazwa"].str.capitalize()
obszar = st.sidebar.selectbox("Obszar", jednostki["nazwa"])
id_jedn = jednostki.loc[jednostki["nazwa"] == obszar, "id_jednostki"].iloc[0]

# od 2004 r. dostępne są wszystkie kategorie (wcześniej dane niepełne)
dane = zapytanie("""
    SELECT rok, wymiar, kategoria, plec, liczba, udzial_proc
    FROM dane.v_struktura
    WHERE id_jednostki = :j AND rok >= 2004
""", j=id_jedn)

rok = int(st.sidebar.selectbox("Rok", sorted(dane["rok"].unique(), reverse=True)))
plec = st.sidebar.radio("Płeć", ["ogółem", "mężczyźni", "kobiety"])

# ---------- Wskaźniki ----------
podsum = zapytanie("""
    SELECT stopa, udzial_mlodych_proc, udzial_dlugotrwale_proc
    FROM dane.mv_podsumowanie_jednostek
    WHERE id_jednostki = :j AND rok = :r
""", j=id_jedn, r=rok)

if not podsum.empty:
    p = podsum.iloc[0]
    k1, k2, k3 = st.columns(3)
    k1.metric(f"Stopa bezrobocia ({rok})", f"{p['stopa']:.1f}%")
    k2.metric("Udział młodych (do 24 lat)", f"{p['udzial_mlodych_proc']:.1f}%")
    k3.metric("Bez pracy ponad 12 miesięcy", f"{p['udzial_dlugotrwale_proc']:.1f}%")

# ---------- Zakładki: wiek / wykształcenie / czas bez pracy ----------
zakladki = st.tabs(["Wiek", "Wykształcenie", "Czas bez pracy"])

for zakladka, wymiar in zip(zakladki, KOLEJNOSC):
    with zakladka:
        d = dane[dane["wymiar"] == wymiar]
        kolejnosc = {"kategoria": KOLEJNOSC[wymiar]}
        lewa, prawa = st.columns(2)

        with lewa:
            st.subheader(f"Struktura w {rok} r. ({plec})")
            d_rok = d[(d["rok"] == rok) & (d["plec"] == plec)]
            fig = px.bar(d_rok, x="udzial_proc", y="kategoria", orientation="h",
                         text="udzial_proc", category_orders=kolejnosc, labels=ETYKIETY)
            fig.update_traces(texttemplate="%{text:.1f}%", textposition="outside")
            st.plotly_chart(fig, width="stretch", key=f"{wymiar}_rok")

        with prawa:
            st.subheader(f"Zmiany w latach 2004–{d['rok'].max()} ({plec})")
            d_trend = d[d["plec"] == plec].sort_values("rok")
            fig = px.area(d_trend, x="rok", y="udzial_proc", color="kategoria",
                          category_orders=kolejnosc, labels=ETYKIETY)
            fig.update_layout(yaxis_range=[0, 100], legend_title_text="",
                              legend=dict(orientation="h", y=-0.25))
            st.plotly_chart(fig, width="stretch", key=f"{wymiar}_trend")

        st.subheader(f"Kobiety a mężczyźni w {rok} r.")
        d_plec = d[(d["rok"] == rok) & (d["plec"] != "ogółem")]
        fig = px.bar(d_plec, x="kategoria", y="udzial_proc", color="plec", barmode="group",
                     text="udzial_proc", category_orders=kolejnosc, labels=ETYKIETY)
        fig.update_traces(texttemplate="%{text:.1f}%", textposition="outside")
        fig.update_layout(legend_title_text="")
        st.plotly_chart(fig, width="stretch", key=f"{wymiar}_plec")
przycisk_csv(dane, f"struktura_bezrobocia_{obszar}.csv", "Pobierz wszystkie dane obszaru (CSV)")