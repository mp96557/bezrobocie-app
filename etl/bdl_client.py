"""Klient API Banku Danych Lokalnych (BDL) GUS."""
import time

import requests

from config import BDL_API_KEY, BDL_API_URL

MAKS_PROB = 6
PRZERWA_MIEDZY_ZAPYTANIAMI = 0.5           # sekundy
BLEDY_SERWERA = {500, 502, 503, 504}       # chwilowe błędy po stronie GUS


def _naglowki():
    naglowki = {"Accept": "application/json"}
    if BDL_API_KEY:
        naglowki["X-ClientId"] = BDL_API_KEY
    return naglowki


def _zapytanie(url, parametry):
    """Wysyła jedno zapytanie. Ponawia je przy:
    - przekroczeniu limitu zapytań (429),
    - chwilowych błędach serwera (5xx),
    - zerwanym połączeniu lub przekroczeniu czasu odpowiedzi."""
    for proba in range(1, MAKS_PROB + 1):
        try:
            odp = requests.get(url, params=parametry, headers=_naglowki(), timeout=60)
        except (requests.ConnectionError, requests.Timeout) as e:
            czekaj = 10 * proba
            print(f"  Problem z połączeniem ({type(e).__name__}) - ponawiam za {czekaj} s "
                  f"(próba {proba}/{MAKS_PROB})...")
            time.sleep(czekaj)
            continue

        if odp.status_code == 429:
            try:
                czekaj = int(odp.headers.get("Retry-After", ""))
            except ValueError:
                czekaj = 30 * proba
            print(f"  Limit zapytań API - czekam {czekaj} s (próba {proba}/{MAKS_PROB})...")
            time.sleep(czekaj)
            continue

        if odp.status_code in BLEDY_SERWERA:
            czekaj = 10 * proba
            print(f"  Błąd serwera {odp.status_code} - ponawiam za {czekaj} s "
                  f"(próba {proba}/{MAKS_PROB})...")
            time.sleep(czekaj)
            continue

        odp.raise_for_status()
        return odp.json()

    raise RuntimeError(f"API nie odpowiada poprawnie po {MAKS_PROB} próbach: {url}")


def pobierz_wszystko(endpoint, parametry=None):
    """Pobiera wszystkie strony wyników z danego endpointu API."""
    url = f"{BDL_API_URL}/{endpoint}"
    parametry = dict(parametry or {})
    parametry.setdefault("format", "json")
    parametry.setdefault("lang", "pl")
    parametry.setdefault("page-size", 100)

    wyniki = []
    while url:
        dane = _zapytanie(url, parametry)
        wyniki.extend(dane.get("results", []))

        # API dzieli wyniki na strony - link "next" prowadzi do kolejnej
        url = dane.get("links", {}).get("next")
        parametry = None  # link "next" zawiera już parametry
        time.sleep(PRZERWA_MIEDZY_ZAPYTANIAMI)

    return wyniki


def pobierz_jeden(endpoint, parametry=None):
    """Pobiera pojedynczy obiekt (np. opis zmiennej lub tematu)."""
    parametry = dict(parametry or {})
    parametry.setdefault("format", "json")
    parametry.setdefault("lang", "pl")
    dane = _zapytanie(f"{BDL_API_URL}/{endpoint}", parametry)
    time.sleep(PRZERWA_MIEDZY_ZAPYTANIAMI)
    return dane