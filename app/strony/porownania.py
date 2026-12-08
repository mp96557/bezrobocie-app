"""Porównania: bezrobocie rejestrowane a BAEL oraz rynek pracy."""
import plotly.express as px
import streamlit as st

from db import przycisk_csv, zapytanie


st.title("Porównania wskaźników")


def ladna_nazwa(nazwa):
    return nazwa.capitalize() if nazwa.isupper() else nazwa


def opis_korelacji(r):
    """Słowna interpretacja współczynnika korelacji Pearsona."""
    a = abs(r)
    sila = ("bardzo silna" if a >= 0.8 else "silna" if a >= 0.6 else
            "umiarkowana" if a >= 0.4 else "słaba" if a >= 0.2 else "brak lub bardzo słaba")
    kierunek = "dodatnia" if r > 0 else "ujemna"
    return f"{sila} {kierunek}" if a >= 0.2 else sila


zakl_bael, zakl_rynek = st.tabs(["Rejestrowane a BAEL", "Rynek pracy"])

# ========== 1. Bezrobocie rejestrowane a BAEL ==========
with zakl_bael:
    st.caption("Bezrobocie rejestrowane (dane urzędów pracy) a bezrobocie wg Badania "
               "Aktywności Ekonomicznej Ludności (BAEL, badanie ankietowe wg definicji ILO).")
    bael = zapytanie("""
        SELECT jednostka, rok, stopa_rejestrowana, stopa_bael, roznica_pp
        FROM dane.v_rejestrowane_vs_bael WHERE id_poziomu = 2
    """)
    bael["jednostka"] = bael["jednostka"].map(ladna_nazwa)
    rok_b = int(st.selectbox("Rok", sorted(bael["rok"].unique(), reverse=True), key="rok_bael"))
    d = bael[bael["rok"] == rok_b].sort_values("stopa_rejestrowana")

    k1, k2, k3 = st.columns(3)
    k1.metric("Województw z danymi", len(d))
    k2.metric("Średnia różnica (BAEL − rejestr.)", f"{d['roznica_pp'].mean():+.1f} pp")
    r = d["stopa_rejestrowana"].corr(d["stopa_bael"])
    k3.metric("Korelacja obu stóp (r Pearsona)", f"{r:.2f}", opis_korelacji(r), delta_color="off")

    dl = d.melt(id_vars="jednostka", value_vars=["stopa_rejestrowana", "stopa_bael"],
                var_name="metoda", value_name="stopa")
    dl["metoda"] = dl["metoda"].map({"stopa_rejestrowana": "Rejestrowana (urzędy pracy)",
                                     "stopa_bael": "BAEL (badanie ankietowe)"})
    fig = px.bar(dl, x="stopa", y="jednostka", color="metoda", barmode="group",
                 orientation="h", category_orders={"jednostka": d["jednostka"].tolist()},
                 labels={"stopa": "Stopa bezrobocia (%)", "jednostka": "", "metoda": ""})
    fig.update_layout(height=650, legend=dict(orientation="h", y=-0.12))
    st.plotly_chart(fig, width="stretch")
    przycisk_csv(d, f"rejestrowane_vs_bael_{rok_b}.csv")
# ========== 2. Rynek pracy ==========
with zakl_rynek:
    st.caption("Zależność między stopą bezrobocia a liczbą zarejestrowanych "
               "bezrobotnych przypadających na jedną ofertę pracy.")
    poziom = st.radio("Poziom", ["Województwa", "Powiaty"], horizontal=True)
    rp = zapytanie("""
        SELECT jednostka, rok, stopa, bezrobotni_na_oferte
        FROM dane.v_rynek_pracy WHERE id_poziomu = :p
    """, p=2 if poziom == "Województwa" else 5)
    rp["jednostka"] = rp["jednostka"].map(ladna_nazwa)
    rok_r = int(st.selectbox("Rok", sorted(rp["rok"].unique(), reverse=True), key="rok_rynek"))
    d = rp[rp["rok"] == rok_r]

    r = d["stopa"].corr(d["bezrobotni_na_oferte"])
    k1, k2 = st.columns(2)
    k1.metric("Liczba jednostek", len(d))
    k2.metric("Korelacja (r Pearsona)", f"{r:.2f}", opis_korelacji(r), delta_color="off")

    skala_log = st.checkbox("Skala logarytmiczna osi X (dla dużych różnic między powiatami)")
    fig = px.scatter(d, x="bezrobotni_na_oferte", y="stopa", hover_name="jednostka",
                     log_x=skala_log,
                     labels={"bezrobotni_na_oferte": "Bezrobotni na 1 ofertę pracy",
                             "stopa": "Stopa bezrobocia (%)"})
    st.plotly_chart(fig, width="stretch")
    przycisk_csv(d, f"rynek_pracy_{poziom.lower()}_{rok_r}.csv")