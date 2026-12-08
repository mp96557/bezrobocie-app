"""Import danych o bezrobociu z API BDL GUS do bazy PostgreSQL.

Uruchomienie:
    python -m etl.run_import          - pełny import
    python -m etl.run_import --test   - tylko 3 pierwsze zmienne (test)
"""
import sys
import time
import traceback

from etl import load, transform
from etl.bdl_client import pobierz_jeden, pobierz_wszystko
from etl.katalog_zmiennych import ZMIENNE

POZIOMY_JEDNOSTEK = [0, 1, 2, 3, 4, 5]  # Polska ... powiaty (cała hierarchia)
POZIOMY_DANYCH = [0, 2, 5]              # dane pobieramy dla: Polski, województw, powiatów


def importuj_slowniki(conn):
    print("[1/3] Słowniki")
    load.zapisz_atrybuty(conn, transform.atrybuty_z_api(pobierz_wszystko("attributes")))
    print("  atrybuty: OK")
    for poziom in POZIOMY_JEDNOSTEK:  # od góry, żeby jednostki nadrzędne były już w bazie
        jednostki = pobierz_wszystko("units", {"level": poziom})
        load.zapisz_jednostki(conn, transform.jednostki_z_api(jednostki))
        print(f"  jednostki terytorialne, poziom {poziom}: {len(jednostki)}")
    conn.commit()


def importuj_zmienne(conn, zmienne):
    print("[2/3] Opisy zmiennych")
    tematy = set()
    for wpis in zmienne:
        meta = pobierz_jeden(f"variables/{wpis['id']}")
        if meta["subjectId"] not in tematy:
            t = pobierz_jeden(f"subjects/{meta['subjectId']}")
            load.zapisz_temat(conn, (t["id"], t["name"][:500], t.get("parentId")))
            tematy.add(meta["subjectId"])
        if meta.get("measureUnitId") is not None:
            load.zapisz_jednostke_miary(conn, (meta["measureUnitId"], meta.get("measureUnitName") or "-"))
        load.zapisz_zmienna(conn, transform.zmienna_z_api(meta, wpis))
    conn.commit()
    print(f"  zmienne: {len(zmienne)}, tematy: {len(tematy)}")


def importuj_wartosci(conn, zmienne, id_importu):
    print("[3/3] Wartości")
    razem = 0
    for i, wpis in enumerate(zmienne, 1):
        for poziom in POZIOMY_DANYCH:
            wyniki = pobierz_wszystko(f"data/by-variable/{wpis['id']}", {"unit-level": poziom})
            load.uzupelnij_jednostki(conn, [(w["id"], w["name"], poziom) for w in wyniki])
            razem += load.zapisz_wartosci(conn, transform.wartosci_z_api(wpis["id"], wyniki), id_importu)
        conn.commit()  # zapis po każdej zmiennej - przerwany import nie traci postępu
        print(f"  [{i}/{len(zmienne)}] {wpis['id']}: {wpis['wymiar']} | {wpis['kategoria']} | "
              f"{wpis['plec']}  (łącznie: {razem})")
    return razem


def main():
    zmienne = ZMIENNE[:3] if "--test" in sys.argv else ZMIENNE
    start = time.time()
    with load.polacz() as conn:
        id_importu = load.rozpocznij_import(conn)
        conn.commit()
        try:
            importuj_slowniki(conn)
            importuj_zmienne(conn, zmienne)
            liczba = importuj_wartosci(conn, zmienne, id_importu)
            load.odswiez_widoki(conn)
            load.zakoncz_import(conn, id_importu, liczba, "sukces",
                                f"Zmiennych: {len(zmienne)}, czas: {time.time() - start:.0f} s")
            conn.commit()
            print(f"\nGotowe! Zapisano {liczba} wartości w {time.time() - start:.0f} s.")
        except Exception:
            conn.rollback()
            load.zakoncz_import(conn, id_importu, 0, "blad", traceback.format_exc()[-2000:])
            conn.commit()
            raise


if __name__ == "__main__":
    main()