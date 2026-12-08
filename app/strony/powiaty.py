"""Bezrobocie w powiatach wybranego województwa."""
import plotly.express as px
import streamlit as st

from db import przycisk_csv, zapytanie


st.title("Bezrobocie w powiatach")
st.caption("Stopa bezrobocia rejestrowanego w powiatach wybranego województwa "
           "(stan na koniec roku). Źródło: BDL GUS.")


def ladna_nazwa(nazwa):
    """MAŁOPOLSKIE -> Małopolskie; nazwy powiatów zostają bez zmian."""
    return nazwa.capitalize() if nazwa.isupper() else nazwa


# ---------- Filtry ----------
woj = zapytanie("""
    SELECT id_jednostki, nazwa FROM dane.jednostka_terytorialna
    WHERE id_poziomu = 2 ORDER BY nazwa
""")
woj["nazwa"] = woj["nazwa"].map(ladna_nazwa)
nazwa_woj = st.sidebar.selectbox("Województwo", woj["nazwa"])
id_woj = woj.loc[woj["nazwa"] == nazwa_woj, "id_jednostki"].iloc[0]

lata = zapytanie("""
    SELECT DISTINCT rok FROM dane.v_stopa_bezrobocia WHERE id_poziomu = 5 ORDER BY rok DESC
""")["rok"].tolist()
rok = int(st.sidebar.selectbox("Rok", lata))

# ---------- Powiaty województwa (zapytanie rekurencyjne po hierarchii) ----------
powiaty = zapytanie("""
    WITH RECURSIVE drzewo AS (
        SELECT id_jednostki FROM dane.jednostka_terytorialna
        WHERE id_jednostki = :woj
        UNION ALL
        SELECT j.id_jednostki FROM dane.jednostka_terytorialna j
        JOIN drzewo d ON j.id_nadrzednej = d.id_jednostki
    )
    SELECT s.id_jednostki, s.jednostka AS powiat, s.stopa, s.zmiana_pp
    FROM dane.v_stopa_bezrobocia s
    JOIN drzewo d ON d.id_jednostki = s.id_jednostki
    WHERE s.id_poziomu = 5 AND s.rok = :rok
    ORDER BY s.stopa DESC
""", woj=id_woj, rok=rok)

if powiaty.empty:
    st.warning("Brak danych dla wybranego województwa i roku.")
    st.stop()

stopa_woj = zapytanie("""
    SELECT stopa FROM dane.v_stopa_bezrobocia WHERE id_jednostki = :j AND rok = :r
""", j=id_woj, r=rok)["stopa"].iloc[0]

# ---------- Wskaźniki ----------
k1, k2, k3, k4 = st.columns(4)
k1.metric(f"Województwo {nazwa_woj.lower()}", f"{stopa_woj:.1f}%")
k2.metric("Liczba powiatów", len(powiaty))
k3.metric("Najwyższa stopa", f"{powiaty['stopa'].max():.1f}%",
          powiaty.iloc[0]["powiat"], delta_color="off")
k4.metric("Najniższa stopa", f"{powiaty['stopa'].min():.1f}%",
          powiaty.iloc[-1]["powiat"], delta_color="off")

# ---------- Ranking powiatów ----------
st.subheader(f"Ranking powiatów w {rok} r.")
fig = px.bar(powiaty.sort_values("stopa"), x="stopa", y="powiat", orientation="h",
             text="stopa", labels={"stopa": "Stopa bezrobocia (%)", "powiat": ""})
fig.update_traces(texttemplate="%{text:.1f}%", textposition="outside")
fig.add_vline(x=stopa_woj, line_dash="dash", line_color="gray",
              annotation_text=f"województwo: {stopa_woj:.1f}%")
fig.update_layout(height=max(400, 24 * len(powiaty)))
st.plotly_chart(fig, width="stretch")

# ---------- Wybrany powiat na tle województwa i Polski ----------
st.subheader("Powiat na tle województwa i Polski")
wybrany = st.selectbox("Wybierz powiat", powiaty["powiat"])
id_pow = powiaty.loc[powiaty["powiat"] == wybrany, "id_jednostki"].iloc[0]

trend = zapytanie("""
    SELECT rok, jednostka, stopa FROM dane.v_stopa_bezrobocia
    WHERE id_jednostki IN (:a, :b, :c) ORDER BY rok
""", a=id_pow, b=id_woj, c="000000000000")
trend["jednostka"] = trend["jednostka"].map(ladna_nazwa)

fig = px.line(trend, x="rok", y="stopa", color="jednostka", markers=True,
              labels={"rok": "Rok", "stopa": "Stopa bezrobocia (%)", "jednostka": ""})
fig.update_layout(legend=dict(orientation="h", y=-0.2))
st.plotly_chart(fig, width="stretch")
przycisk_csv(powiaty.drop(columns="id_jednostki"), f"powiaty_{nazwa_woj}_{rok}.csv")