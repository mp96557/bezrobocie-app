"""Podgląd danych: stopa bezrobocia (IV kwartał) dla województw."""
from etl.bdl_client import pobierz_wszystko

dane = pobierz_wszystko("data/by-variable/63578", {"unit-level": 2})
print("Liczba województw:", len(dane))

pierwsze = dane[0]
print("\nPrzykład:", pierwsze["id"], pierwsze["name"])
for v in pierwsze["values"]:
    print("  ", v)