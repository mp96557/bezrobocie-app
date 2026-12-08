"""Szukamy w API GUS tematów związanych z bezrobociem."""
from etl.bdl_client import pobierz_wszystko

for fraza in ["bezrobocie", "bezrobotni"]:
    print(f"\n=== Tematy zawierające: '{fraza}' ===")
    tematy = pobierz_wszystko("subjects/search", {"name": fraza})
    for t in tematy:
        print(f"{t['id']:10} | {t['name']} | ma zmienne: {t.get('hasVariables')}")