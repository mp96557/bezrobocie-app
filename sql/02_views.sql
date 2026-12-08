-- =====================================================
-- 02_views.sql - widoki analityczne
-- Uruchamiać po 01_schema.sql (i po imporcie danych)
-- =====================================================
SET search_path TO dane;

DROP MATERIALIZED VIEW IF EXISTS mv_podsumowanie_jednostek;
DROP VIEW IF EXISTS v_rynek_pracy, v_rejestrowane_vs_bael, v_bezrobocie_dlugotrwale,
                    v_struktura, v_stopa_bezrobocia, v_wartosci CASCADE;

-- 1. Widok podstawowy: wszystkie wartości z opisami ---------------------
CREATE VIEW v_wartosci AS
SELECT w.id_zmiennej, z.wymiar, z.kategoria, z.plec, z.opis_pelny,
       jm.nazwa  AS jednostka_miary,
       j.id_jednostki, j.nazwa AS jednostka, j.id_poziomu, p.nazwa AS poziom, j.id_nadrzednej,
       o.rok, w.wartosc, a.opis AS atrybut
FROM wartosc w
JOIN zmienna z                    ON z.id_zmiennej = w.id_zmiennej
LEFT JOIN jednostka_miary jm      ON jm.id_jednostki_miary = z.id_jednostki_miary
JOIN jednostka_terytorialna j     ON j.id_jednostki = w.id_jednostki
JOIN poziom_terytorialny p        ON p.id_poziomu = j.id_poziomu
JOIN okres o                      ON o.id_okresu = w.id_okresu
LEFT JOIN atrybut a               ON a.id_atrybutu = w.id_atrybutu;

-- 2. Stopa bezrobocia: zmiana rok do roku i ranking ---------------------
CREATE VIEW v_stopa_bezrobocia AS
SELECT id_jednostki, jednostka, id_poziomu, poziom, id_nadrzednej, rok,
       wartosc AS stopa,
       ROUND(wartosc - LAG(wartosc) OVER (PARTITION BY id_jednostki ORDER BY rok), 2) AS zmiana_pp,
       RANK() OVER (PARTITION BY id_poziomu, rok ORDER BY wartosc DESC)               AS miejsce_w_rankingu
FROM v_wartosci
WHERE id_zmiennej = 60270 AND wartosc IS NOT NULL;

-- 3. Struktura bezrobotnych: udział procentowy kategorii -----------------
CREATE VIEW v_struktura AS
SELECT id_jednostki, jednostka, id_poziomu, rok, wymiar, kategoria, plec,
       wartosc AS liczba,
       ROUND(100.0 * wartosc /
             NULLIF(SUM(wartosc) OVER (PARTITION BY id_jednostki, rok, wymiar, plec), 0), 2) AS udzial_proc
FROM v_wartosci
WHERE wymiar IN ('wiek', 'wykształcenie', 'czas bez pracy')
  AND kategoria <> 'ogółem'
  AND wartosc IS NOT NULL;

-- 4. Bezrobocie długotrwałe (bez pracy ponad 12 miesięcy) ----------------
CREATE VIEW v_bezrobocie_dlugotrwale AS
SELECT id_jednostki, jednostka, id_poziomu, rok, plec,
       SUM(liczba) FILTER (WHERE kategoria IN ('12-24 miesięcy', 'powyżej 24 miesięcy')) AS dlugotrwale,
       SUM(liczba) AS ogolem,
       ROUND(100.0 * SUM(liczba) FILTER (WHERE kategoria IN ('12-24 miesięcy', 'powyżej 24 miesięcy'))
             / NULLIF(SUM(liczba), 0), 2) AS udzial_proc
FROM v_struktura
WHERE wymiar = 'czas bez pracy'
GROUP BY id_jednostki, jednostka, id_poziomu, rok, plec;

-- 5. Bezrobocie rejestrowane a BAEL --------------------------------------
CREATE VIEW v_rejestrowane_vs_bael AS
SELECT r.id_jednostki, r.jednostka, r.id_poziomu, r.rok,
       r.wartosc AS stopa_rejestrowana,
       b.wartosc AS stopa_bael,
       ROUND(b.wartosc - r.wartosc, 2) AS roznica_pp
FROM v_wartosci r
JOIN v_wartosci b ON b.id_jednostki = r.id_jednostki AND b.rok = r.rok AND b.id_zmiennej = 1638738
WHERE r.id_zmiennej = 60270
  AND r.wartosc IS NOT NULL AND b.wartosc IS NOT NULL;

-- 6. Rynek pracy: stopa bezrobocia a bezrobotni na 1 ofertę ---------------
CREATE VIEW v_rynek_pracy AS
SELECT s.id_jednostki, s.jednostka, s.id_poziomu, s.rok, s.stopa,
       o.wartosc AS bezrobotni_na_oferte
FROM v_stopa_bezrobocia s
JOIN v_wartosci o ON o.id_jednostki = s.id_jednostki AND o.rok = s.rok AND o.id_zmiennej = 1702029
WHERE o.wartosc IS NOT NULL;

-- 7. Widok zmaterializowany: podsumowanie dla aplikacji ------------------
-- (przechowuje gotowy wynik - szybki odczyt; odświeżany po imporcie)
CREATE MATERIALIZED VIEW mv_podsumowanie_jednostek AS
SELECT s.id_jednostki, s.jednostka, s.id_poziomu, s.rok,
       s.stopa, s.zmiana_pp, s.miejsce_w_rankingu,
       m.udzial_proc AS udzial_mlodych_proc,
       d.udzial_proc AS udzial_dlugotrwale_proc
FROM v_stopa_bezrobocia s
LEFT JOIN v_struktura m
       ON m.id_jednostki = s.id_jednostki AND m.rok = s.rok
      AND m.wymiar = 'wiek' AND m.kategoria = '24 lata i mniej' AND m.plec = 'ogółem'
LEFT JOIN v_bezrobocie_dlugotrwale d
       ON d.id_jednostki = s.id_jednostki AND d.rok = s.rok AND d.plec = 'ogółem';

CREATE UNIQUE INDEX idx_mv_podsumowanie ON mv_podsumowanie_jednostek (id_jednostki, rok);

-- Opisy widoków
COMMENT ON VIEW v_stopa_bezrobocia IS 'Stopa bezrobocia rejestrowanego ze zmianą r/r i rankingiem';
COMMENT ON VIEW v_struktura IS 'Udział procentowy kategorii wieku, wykształcenia i czasu bez pracy';
COMMENT ON VIEW v_bezrobocie_dlugotrwale IS 'Udział bezrobotnych pozostających bez pracy ponad 12 miesięcy';
COMMENT ON VIEW v_rejestrowane_vs_bael IS 'Porównanie stopy bezrobocia rejestrowanego i wg BAEL';
COMMENT ON MATERIALIZED VIEW mv_podsumowanie_jednostek IS 'Podsumowanie wskaźników dla jednostek i lat';