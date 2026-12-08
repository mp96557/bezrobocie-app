"""Sprawdza, za jakie lata są dane dla każdej zmiennej z katalogu (poziom: Polska)."""
from etl.bdl_client import pobierz_wszystko
from etl.katalog_zmiennych import ZMIENNE

POLSKA = "000000000000"
KANDYDACI = {60270: "KANDYDAT: stopa bezrobocia rejestrowanego (roczna)"}

opisy = {z["id"]: f'{z["wymiar"]} | {z["kategoria"]} | {z["plec"]}' for z in ZMIENNE}
opisy.update(KANDYDACI)
ids = list(opisy)

znalezione = set()
for i in range(0, len(ids), 20):  # po 20 zmiennych w jednym zapytaniu
    wyniki = pobierz_wszystko(f"data/by-unit/{POLSKA}", {"var-id": ids[i:i + 20]})
    for w in wyniki:
        lata = sorted(int(v["year"]) for v in w["values"])
        znalezione.add(w["id"])
        zakres = f"{lata[0]}-{lata[-1]} ({len(lata)} lat)" if lata else "brak danych"
        print(f'{w["id"]:>8} | {zakres:22} | {opisy.get(w["id"], "?")}')

brak = [i for i in ids if i not in znalezione]
print("\nBez danych dla Polski:", brak if brak else "brak")