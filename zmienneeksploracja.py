"""Sprawdzamy, jakie zmienne są w tematach wybranych do pracy."""
import pandas as pd

from etl.bdl_client import pobierz_wszystko

# 1) Szukamy tematów ze stopą bezrobocia (potrzebujemy wersji rocznej)
print("=== Tematy: 'stopa bezrobocia' ===")
for t in pobierz_wszystko("subjects/search", {"name": "stopa bezrobocia"}):
    print(f"{t['id']:10} | {t['name']} | ma zmienne: {t.get('hasVariables')}")

# 2) Zmienne w wybranych tematach
TEMATY = {
    "P2471": "stopa bezrobocia rejestrowanego (kwartalne)",
    "P4159": "bezrobotni i stopa bezrobocia",
    "P1946": "wg wieku i płci",
    "P1947": "wg wykształcenia i płci",
    "P1948": "wg czasu pozostawania bez pracy i płci",
    "P4334": "bezrobotni na 1 ofertę pracy",
    "P3847": "BAEL - bezrobotni i stopa bezrobocia",
}

wiersze = []
for temat, nazwa in TEMATY.items():
    zmienne = pobierz_wszystko("variables", {"subject-id": temat})
    print(f"\n=== {temat} ({nazwa}): {len(zmienne)} zmiennych ===")
    for z in zmienne:
        opis = " / ".join(z[k] for k in ["n1", "n2", "n3", "n4", "n5"] if z.get(k))
        print(f"  {z['id']:>7} | {opis} | poziom: {z.get('level')} | {z.get('measureUnitName')}")
        wiersze.append({
            "temat": temat,
            "id_zmiennej": z["id"],
            "opis": opis,
            "poziom": z.get("level"),
            "jednostka": z.get("measureUnitName"),
        })

pd.DataFrame(wiersze).to_csv("data/raw/zmienne_kandydaci.csv", index=False, encoding="utf-8-sig")
print("\nZapisano do data/raw/zmienne_kandydaci.csv")