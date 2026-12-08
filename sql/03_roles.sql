-- =====================================================
-- 03_roles.sql - role i plan uprawnień
-- Uruchamiać po 01_schema.sql i 02_views.sql
-- (po każdym ponownym utworzeniu widoków - uruchomić ponownie)
-- =====================================================

-- ---------- Role grupowe (bez logowania) i użytkownicy ----------
DO $$
BEGIN
    IF NOT EXISTS (SELECT FROM pg_roles WHERE rolname = 'rola_admin') THEN
        CREATE ROLE rola_admin NOLOGIN;
    END IF;
    IF NOT EXISTS (SELECT FROM pg_roles WHERE rolname = 'rola_etl') THEN
        CREATE ROLE rola_etl NOLOGIN;
    END IF;
    IF NOT EXISTS (SELECT FROM pg_roles WHERE rolname = 'rola_analityk') THEN
        CREATE ROLE rola_analityk NOLOGIN;
    END IF;
    IF NOT EXISTS (SELECT FROM pg_roles WHERE rolname = 'uzytk_etl') THEN
        CREATE ROLE uzytk_etl LOGIN IN ROLE rola_etl;
    END IF;
    IF NOT EXISTS (SELECT FROM pg_roles WHERE rolname = 'uzytk_app') THEN
        CREATE ROLE uzytk_app LOGIN IN ROLE rola_analityk;
    END IF;
END $$;

-- ---------- Dostęp do bazy i schematu ----------
REVOKE ALL ON DATABASE bezrobocie FROM PUBLIC;
GRANT CONNECT ON DATABASE bezrobocie TO rola_admin, rola_etl, rola_analityk;
GRANT USAGE ON SCHEMA dane TO rola_admin, rola_etl, rola_analityk;

-- ---------- Administrator: pełne prawa ----------
GRANT CREATE ON SCHEMA dane TO rola_admin;
GRANT ALL ON ALL TABLES    IN SCHEMA dane TO rola_admin;
GRANT ALL ON ALL SEQUENCES IN SCHEMA dane TO rola_admin;

-- ---------- ETL: odczyt i zapis (bez DELETE), odświeżanie widoku ----------
GRANT SELECT, INSERT, UPDATE ON ALL TABLES IN SCHEMA dane TO rola_etl;
GRANT USAGE ON ALL SEQUENCES IN SCHEMA dane TO rola_etl;
GRANT MAINTAIN ON dane.mv_podsumowanie_jednostek TO rola_etl;

-- ---------- Analityk (aplikacja): tylko odczyt widoków i słowników ----------
GRANT SELECT ON
    dane.v_wartosci,
    dane.v_stopa_bezrobocia,
    dane.v_struktura,
    dane.v_bezrobocie_dlugotrwale,
    dane.v_rejestrowane_vs_bael,
    dane.v_rynek_pracy,
    dane.mv_podsumowanie_jednostek,
    dane.jednostka_terytorialna,
    dane.poziom_terytorialny,
    dane.zmienna,
    dane.okres
TO rola_analityk;
-- Brak dostępu do: dane.wartosc (surowe dane), dane.import_log (dane techniczne)