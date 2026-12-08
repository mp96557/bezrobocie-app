"""Transformacja odpowiedzi API BDL na wiersze tabel bazy danych."""


def atrybuty_z_api(wyniki):
    """-> [(id_atrybutu, symbol, opis)]"""
    return [(a["id"], (a.get("symbol") or "")[:10], (a.get("name") or a.get("description") or "")[:300])
            for a in wyniki]


def jednostki_z_api(wyniki):
    """-> [(id_jednostki, nazwa, id_poziomu, id_nadrzednej)]"""
    return [(u["id"], u["name"], u["level"], u.get("parentId")) for u in wyniki]


def zmienna_z_api(meta, wpis_katalogu):
    """Łączy opis zmiennej z API z ustandaryzowanym opisem z katalogu.
    -> (id_zmiennej, id_tematu, id_jednostki_miary, opis_pelny, plec, wymiar, kategoria)"""
    opis = " / ".join(meta[k] for k in ("n1", "n2", "n3", "n4", "n5") if meta.get(k))
    return (meta["id"], meta["subjectId"], meta.get("measureUnitId"), opis[:500],
            wpis_katalogu["plec"], wpis_katalogu["wymiar"], wpis_katalogu["kategoria"])


def wartosci_z_api(id_zmiennej, wyniki):
    """-> [(id_zmiennej, id_jednostki, rok, wartosc, id_atrybutu)]
    Tylko atrybut 1 oznacza poprawną wartość. Przy pozostałych GUS zwraca 0
    w miejsce braku danych, więc zapisujemy NULL (atrybut wyjaśnia przyczynę)."""
    wiersze = []
    for jednostka in wyniki:
        for v in jednostka.get("values", []):
            atrybut = v.get("attrId")
            wartosc = v.get("val") if atrybut == 1 else None
            wiersze.append((id_zmiennej, jednostka["id"], int(v["year"]), wartosc, atrybut))
    return wiersze