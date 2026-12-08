"""Test połączenia z bazą w Neon jako uzytk_app (dane z pliku .env)."""
import os

from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL

load_dotenv()
host = os.getenv("NEON_HOST", "").strip()
haslo = os.getenv("NEON_APP_PASSWORD", "")

if not host or not haslo:
    raise SystemExit("Uzupełnij NEON_HOST i NEON_APP_PASSWORD w pliku .env")
if "@" in host:  # wklejono cały connection string - wyciągamy sam host
    host = host.split("@", 1)[1].split("/", 1)[0]

print("Łączę z:", host)
url = URL.create("postgresql+psycopg", username="uzytk_app", password=haslo,
                 host=host, port=5432, database="bezrobocie", query={"sslmode": "require"})

with create_engine(url).connect() as conn:
    print("Połączono z Neon jako:", conn.execute(text("SELECT current_user")).scalar())
    wynik = conn.execute(text("""
        SELECT jednostka, stopa FROM dane.v_stopa_bezrobocia
        WHERE id_poziomu = 2 AND rok = 2025 ORDER BY stopa DESC LIMIT 3
    """)).fetchall()
    for wiersz in wynik:
        print(wiersz)