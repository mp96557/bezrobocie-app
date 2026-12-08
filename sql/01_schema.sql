-- =====================================================
-- 01_schema.sql - struktura bazy danych o bezrobociu
-- =====================================================

-- Osobny schemat "dane" - ułatwi później nadawanie uprawnień
DROP SCHEMA IF EXISTS dane CASCADE;
CREATE SCHEMA dane;
SET search_path TO dane;

-- ---------- Słowniki terytorialne ----------
CREATE TABLE poziom_terytorialny (
    id_poziomu  SMALLINT    PRIMARY KEY,
    nazwa       VARCHAR(50) NOT NULL UNIQUE
);

CREATE TABLE jednostka_terytorialna (
    id_jednostki   CHAR(12)     PRIMARY KEY,          -- kod jednostki z BDL
    nazwa          VARCHAR(150) NOT NULL,
    id_poziomu     SMALLINT     NOT NULL REFERENCES poziom_terytorialny (id_poziomu),
    id_nadrzednej  CHAR(12)     REFERENCES jednostka_terytorialna (id_jednostki)
);

-- ---------- Słowniki opisujące zmienne ----------
CREATE TABLE temat (
    id_tematu        VARCHAR(10)  PRIMARY KEY,         -- np. P1946
    nazwa            VARCHAR(500) NOT NULL,
    id_tematu_nadrz  VARCHAR(10)                       -- np. G12 (grupa w BDL)
);

CREATE TABLE jednostka_miary (
    id_jednostki_miary  INTEGER      PRIMARY KEY,
    nazwa               VARCHAR(100) NOT NULL
);

CREATE TABLE zmienna (
    id_zmiennej         INTEGER      PRIMARY KEY,      -- id zmiennej z BDL
    id_tematu           VARCHAR(10)  NOT NULL REFERENCES temat (id_tematu),
    id_jednostki_miary  INTEGER      REFERENCES jednostka_miary (id_jednostki_miary),
    opis_pelny          VARCHAR(500) NOT NULL,         -- pełny opis z GUS
    plec                VARCHAR(20),                   -- ogółem / mężczyźni / kobiety
    wymiar              VARCHAR(50),                   -- np. wiek, wykształcenie
    kategoria           VARCHAR(150)                   -- np. 25-34 lata
);

CREATE TABLE okres (
    id_okresu  INTEGER     GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    rok        SMALLINT    NOT NULL CHECK (rok BETWEEN 1990 AND 2100),
    kwartal    SMALLINT    CHECK (kwartal BETWEEN 1 AND 4),
    miesiac    SMALLINT    CHECK (miesiac BETWEEN 1 AND 12),
    typ        VARCHAR(10) NOT NULL CHECK (typ IN ('rok', 'kwartal', 'miesiac')),
    UNIQUE NULLS NOT DISTINCT (rok, kwartal, miesiac)
);

CREATE TABLE atrybut (
    id_atrybutu  SMALLINT     PRIMARY KEY,
    symbol       VARCHAR(10),
    opis         VARCHAR(300)
);

-- ---------- Historia importów ----------
CREATE TABLE import_log (
    id_importu       INTEGER     GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    data_start       TIMESTAMP   NOT NULL DEFAULT now(),
    data_koniec      TIMESTAMP,
    liczba_rekordow  INTEGER     NOT NULL DEFAULT 0,
    status           VARCHAR(20) NOT NULL DEFAULT 'w toku'
                     CHECK (status IN ('w toku', 'sukces', 'blad')),
    komunikat        TEXT
);

-- ---------- Tabela faktów ----------
CREATE TABLE wartosc (
    id_zmiennej   INTEGER       NOT NULL REFERENCES zmienna (id_zmiennej),
    id_jednostki  CHAR(12)      NOT NULL REFERENCES jednostka_terytorialna (id_jednostki),
    id_okresu     INTEGER       NOT NULL REFERENCES okres (id_okresu),
    wartosc       NUMERIC(18,4),
    id_atrybutu   SMALLINT      REFERENCES atrybut (id_atrybutu),
    id_importu    INTEGER       REFERENCES import_log (id_importu),
    PRIMARY KEY (id_zmiennej, id_jednostki, id_okresu)
);

-- ---------- Indeksy przyspieszające analizy ----------
CREATE INDEX idx_wartosc_jednostka  ON wartosc (id_jednostki);
CREATE INDEX idx_wartosc_okres      ON wartosc (id_okresu);
CREATE INDEX idx_jednostka_poziom   ON jednostka_terytorialna (id_poziomu);
CREATE INDEX idx_jednostka_nadrz    ON jednostka_terytorialna (id_nadrzednej);
CREATE INDEX idx_zmienna_temat      ON zmienna (id_tematu);

-- ---------- Dane słownikowe (stałe) ----------
INSERT INTO poziom_terytorialny (id_poziomu, nazwa) VALUES
    (0, 'Polska'),
    (1, 'Makroregion'),
    (2, 'Województwo'),
    (3, 'Region'),
    (4, 'Podregion'),
    (5, 'Powiat'),
    (6, 'Gmina');

-- ---------- Opisy tabel (dokumentacja w samej bazie) ----------
COMMENT ON TABLE wartosc IS 'Tabela faktów: wartości wskaźników bezrobocia';
COMMENT ON TABLE zmienna IS 'Zmienne (wskaźniki) pobrane z API BDL GUS';
COMMENT ON TABLE jednostka_terytorialna IS 'Hierarchia jednostek: Polska, województwa, powiaty';
COMMENT ON TABLE okres IS 'Okresy sprawozdawcze: lata, kwartały, miesiące';
COMMENT ON TABLE import_log IS 'Historia importów danych z API';