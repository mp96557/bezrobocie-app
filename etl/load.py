"""Zapis danych do bazy PostgreSQL (schemat "dane")."""
import psycopg

from config import DB_HOST, DB_NAME, DB_PASSWORD, DB_PORT, DB_USER


def polacz():
    return psycopg.connect(host=DB_HOST, port=DB_PORT, dbname=DB_NAME, user=DB_USER,
                           password=DB_PASSWORD, options="-c search_path=dane")


# ---------- Historia importów ----------
def rozpocznij_import(conn):
    with conn.cursor() as cur:
        cur.execute("INSERT INTO import_log DEFAULT VALUES RETURNING id_importu")
        return cur.fetchone()[0]


def zakoncz_import(conn, id_importu, liczba, status, komunikat):
    with conn.cursor() as cur:
        cur.execute("""UPDATE import_log
                       SET data_koniec = now(), liczba_rekordow = %s, status = %s, komunikat = %s
                       WHERE id_importu = %s""", (liczba, status, komunikat, id_importu))


# ---------- Słowniki ----------
def zapisz_atrybuty(conn, wiersze):
    with conn.cursor() as cur:
        cur.executemany("""INSERT INTO atrybut (id_atrybutu, symbol, opis) VALUES (%s, %s, %s)
                           ON CONFLICT (id_atrybutu) DO UPDATE
                           SET symbol = EXCLUDED.symbol, opis = EXCLUDED.opis""", wiersze)


def zapisz_jednostki(conn, wiersze):
    with conn.cursor() as cur:
        cur.executemany("""INSERT INTO jednostka_terytorialna (id_jednostki, nazwa, id_poziomu, id_nadrzednej)
                           VALUES (%s, %s, %s, %s)
                           ON CONFLICT (id_jednostki) DO UPDATE
                           SET nazwa = EXCLUDED.nazwa, id_poziomu = EXCLUDED.id_poziomu,
                               id_nadrzednej = EXCLUDED.id_nadrzednej""", wiersze)


def uzupelnij_jednostki(conn, wiersze):
    """Dodaje jednostki, które pojawiły się w danych, a nie ma ich w słowniku
    (np. powiaty, które już nie istnieją). -> [(id, nazwa, poziom)]"""
    with conn.cursor() as cur:
        cur.executemany("""INSERT INTO jednostka_terytorialna (id_jednostki, nazwa, id_poziomu)
                           VALUES (%s, %s, %s) ON CONFLICT (id_jednostki) DO NOTHING""", wiersze)


def zapisz_temat(conn, wiersz):
    with conn.cursor() as cur:
        cur.execute("""INSERT INTO temat (id_tematu, nazwa, id_tematu_nadrz) VALUES (%s, %s, %s)
                       ON CONFLICT (id_tematu) DO UPDATE
                       SET nazwa = EXCLUDED.nazwa, id_tematu_nadrz = EXCLUDED.id_tematu_nadrz""", wiersz)


def zapisz_jednostke_miary(conn, wiersz):
    with conn.cursor() as cur:
        cur.execute("""INSERT INTO jednostka_miary (id_jednostki_miary, nazwa) VALUES (%s, %s)
                       ON CONFLICT (id_jednostki_miary) DO UPDATE SET nazwa = EXCLUDED.nazwa""", wiersz)


def zapisz_zmienna(conn, wiersz):
    with conn.cursor() as cur:
        cur.execute("""INSERT INTO zmienna (id_zmiennej, id_tematu, id_jednostki_miary,
                                            opis_pelny, plec, wymiar, kategoria)
                       VALUES (%s, %s, %s, %s, %s, %s, %s)
                       ON CONFLICT (id_zmiennej) DO UPDATE
                       SET id_tematu = EXCLUDED.id_tematu, id_jednostki_miary = EXCLUDED.id_jednostki_miary,
                           opis_pelny = EXCLUDED.opis_pelny, plec = EXCLUDED.plec,
                           wymiar = EXCLUDED.wymiar, kategoria = EXCLUDED.kategoria""", wiersz)


# ---------- Okresy i wartości ----------
def mapa_okresow(conn, lata):
    """Zwraca słownik {rok: id_okresu}, dodając brakujące lata."""
    with conn.cursor() as cur:
        cur.execute("SELECT rok, id_okresu FROM okres WHERE typ = 'rok'")
        mapa = dict(cur.fetchall())
        for rok in sorted(set(lata) - set(mapa)):
            cur.execute("INSERT INTO okres (rok, typ) VALUES (%s, 'rok') RETURNING id_okresu", (rok,))
            mapa[rok] = cur.fetchone()[0]
    return mapa


def zapisz_wartosci(conn, wiersze, id_importu):
    """wiersze: [(id_zmiennej, id_jednostki, rok, wartosc, id_atrybutu)] -> liczba zapisanych"""
    if not wiersze:
        return 0
    mapa = mapa_okresow(conn, [w[2] for w in wiersze])
    dane = [(z, j, mapa[rok], val, atr, id_importu) for z, j, rok, val, atr in wiersze]
    with conn.cursor() as cur:
        cur.executemany("""INSERT INTO wartosc (id_zmiennej, id_jednostki, id_okresu,
                                                wartosc, id_atrybutu, id_importu)
                           VALUES (%s, %s, %s, %s, %s, %s)
                           ON CONFLICT (id_zmiennej, id_jednostki, id_okresu) DO UPDATE
                           SET wartosc = EXCLUDED.wartosc, id_atrybutu = EXCLUDED.id_atrybutu,
                               id_importu = EXCLUDED.id_importu""", dane)
    return len(dane)



def odswiez_widoki(conn):
    """Odświeża widok zmaterializowany po imporcie (jeśli już istnieje)."""
    with conn.cursor() as cur:
        cur.execute("SELECT to_regclass('dane.mv_podsumowanie_jednostek')")
        if cur.fetchone()[0]:
            cur.execute("REFRESH MATERIALIZED VIEW dane.mv_podsumowanie_jednostek")