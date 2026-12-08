"""Aplikacja do analizy danych o bezrobociu w Polsce - strona główna."""
import pandas as pd
import plotly.express as px
import streamlit as st

from db import przycisk_csv, zapytanie



st.title("Bezrobocie w Polsce – analiza danych GUS")
st.caption("Źródło: Bank Danych Lokalnych GUS (API BDL). "
           "Stopa bezrobocia rejestrowanego, stan na koniec roku.")

# ---------- Wybór roku ----------
lata = zapytanie("SELECT DISTINCT rok FROM dane.v_stopa_bezrobocia ORDER BY rok")["rok"].tolist()
rok = st.sidebar.selectbox("Rok", lata[::-1])  # najnowszy rok na górze

# ---------- Dane ----------
polska = zapytanie("""
    SELECT rok, stopa, zmiana_pp
    FROM dane.v_stopa_bezrobocia
    WHERE id_poziomu = 0
    ORDER BY rok
""")
pl_rok = polska[polska["rok"] == rok].iloc[0]

woj = zapytanie("""
    SELECT jednostka, stopa, zmiana_pp, miejsce_w_rankingu
    FROM dane.v_stopa_bezrobocia
    WHERE id_poziomu = 2 AND rok = :rok
    ORDER BY stopa DESC
""", rok=rok)
woj["jednostka"] = woj["jednostka"].str.capitalize()  # MAŁOPOLSKIE -> Małopolskie

# ---------- Wskaźniki (KPI) ----------
k1, k2, k3, k4 = st.columns(4)
k1.metric("Stopa bezrobocia – Polska", f"{pl_rok['stopa']:.1f}%",
          f"{pl_rok['zmiana_pp']:+.1f} pp r/r" if pd.notna(pl_rok["zmiana_pp"]) else None,
          delta_color="inverse")  # wzrost bezrobocia = na czerwono
k2.metric("Najwyższa (województwo)", f"{woj['stopa'].max():.1f}%",
          woj.iloc[0]["jednostka"], delta_color="off")
k3.metric("Najniższa (województwo)", f"{woj['stopa'].min():.1f}%",
          woj.iloc[-1]["jednostka"], delta_color="off")
k4.metric("Rozpiętość regionalna", f"{woj['stopa'].max() / woj['stopa'].min():.1f}×",
          "najwyższa / najniższa", delta_color="off")

# ---------- Wykresy ----------
lewa, prawa = st.columns(2)

with lewa:
    st.subheader("Trend w Polsce")
    fig = px.line(polska, x="rok", y="stopa", markers=True,
                  labels={"rok": "Rok", "stopa": "Stopa bezrobocia (%)"})
    fig.add_vline(x=rok, line_dash="dash", line_color="gray")
    st.plotly_chart(fig, width="stretch")

with prawa:
    st.subheader(f"Ranking województw w {rok} r.")
    fig = px.bar(woj.sort_values("stopa"), x="stopa", y="jednostka", orientation="h",
                 text="stopa", labels={"stopa": "Stopa bezrobocia (%)", "jednostka": ""})
    fig.update_traces(texttemplate="%{text:.1f}%", textposition="outside")
    fig.update_layout(height=520)
    st.plotly_chart(fig, width="stretch")

# ---------- Tabela ----------
with st.expander("Pokaż dane w tabeli"):
    st.dataframe(woj.rename(columns={"jednostka": "Województwo", "stopa": "Stopa (%)",
                                     "zmiana_pp": "Zmiana r/r (pp)",
                                     "miejsce_w_rankingu": "Miejsce"}),
                 hide_index=True, width="stretch")
    przycisk_csv(woj, f"stopa_bezrobocia_wojewodztwa_{rok}.csv")