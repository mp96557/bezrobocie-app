"""Katalog zmiennych BDL GUS wybranych do analizy.

Każda zmienna ma opis w ustandaryzowanej postaci:
płeć, wymiar (np. wiek) i kategoria (np. 25-34 lata).
"""

PLCIE = ("ogółem", "mężczyźni", "kobiety")


def _wg_plci(temat, wymiar, kategorie):
    """Rozpisuje kategorie na zmienne dla: ogółem, mężczyźni, kobiety."""
    wynik = []
    for kategoria, ids in kategorie.items():
        for plec, id_zm in zip(PLCIE, ids):
            wynik.append({"id": id_zm, "temat": temat, "plec": plec,
                          "wymiar": wymiar, "kategoria": kategoria})
    return wynik


ZMIENNE = []

# --- Stopa bezrobocia rejestrowanego (dane roczne, %, 2004-2025) ---
ZMIENNE.append({"id": 60270, "temat": None, "plec": "ogółem",
                "wymiar": "stopa bezrobocia", "kategoria": "rejestrowana"})

# --- Bezrobotni zarejestrowani wg wieku i płci (osoby) ---
ZMIENNE += _wg_plci("P1946", "wiek", {
    "ogółem":          (34041, 34042, 34043),
    "24 lata i mniej": (8813, 33573, 8814),
    "25-34 lata":      (8815, 33576, 8816),
    "35-44 lata":      (8817, 33579, 8818),
    "45-54 lata":      (8819, 33582, 8820),
    "55 lat i więcej": (8821, 33585, 8822),
})

# --- Bezrobotni zarejestrowani wg wykształcenia i płci (osoby) ---
ZMIENNE += _wg_plci("P1947", "wykształcenie", {
    "wyższe":                                       (47053, 47067, 47057),
    "policealne i średnie zawodowe":                (47062, 47047, 47048),
    "średnie ogólnokształcące":                     (47060, 47055, 47051),
    "zasadnicze zawodowe/branżowe":                 (47063, 47050, 47054),
    "gimnazjalne, podstawowe i niepełne podstawowe": (47049, 47059, 47064),
})

# --- Bezrobotni zarejestrowani wg czasu pozostawania bez pracy i płci (osoby) ---
ZMIENNE += _wg_plci("P1948", "czas bez pracy", {
    "do 3 miesięcy":       (47085, 47074, 47073),
    "3-6 miesięcy":        (47071, 47083, 47070),
    "6-12 miesięcy":       (47081, 47080, 47069),
    "12-24 miesięcy":      (47077, 47079, 47072),
    "powyżej 24 miesięcy": (47076, 47068, 47078),
})

# --- Rynek pracy: bezrobotni na 1 ofertę ---
for id_zm, kategoria in [(1702029, "bezrobotni na 1 ofertę pracy"),
                         (1702030, "bezrobotni - suma stanów miesięcznych"),
                         (1702031, "oferty pracy w ciągu roku")]:
    ZMIENNE.append({"id": id_zm, "temat": "P4334", "plec": "ogółem",
                    "wymiar": "oferty pracy", "kategoria": kategoria})

# --- BAEL (badanie ankietowe) - do porównania ---
for id_zm, kategoria in [(1638738, "stopa bezrobocia"),
                         (1638739, "stopa bezrobocia - wskaźnik precyzji"),
                         (1638736, "bezrobotni (tys. osób)")]:
    ZMIENNE.append({"id": id_zm, "temat": "P4159", "plec": "ogółem",
                    "wymiar": "BAEL", "kategoria": kategoria})


if __name__ == "__main__":
    print(f"Liczba zmiennych w katalogu: {len(ZMIENNE)}")
    ids = [z["id"] for z in ZMIENNE]
    print("Duplikaty:", "brak" if len(ids) == len(set(ids)) else "SĄ!")