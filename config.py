"""Ustawienia projektu wczytywane z pliku .env."""
import os

from dotenv import load_dotenv
from sqlalchemy.engine import URL

load_dotenv()

# --- Baza danych (administrator / import) ---
DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = int(os.getenv("DB_PORT", "5432"))
DB_NAME = os.getenv("DB_NAME", "bezrobocie")
DB_USER = os.getenv("DB_USER", "postgres")
DB_PASSWORD = os.getenv("DB_PASSWORD", "")
DB_SSLMODE = os.getenv("DB_SSLMODE", "prefer")  # "require" dla bazy w chmurze (Neon)

# --- Konto aplikacji (tylko odczyt widoków) ---
APP_DB_USER = os.getenv("APP_DB_USER", "uzytk_app")
APP_DB_PASSWORD = os.getenv("APP_DB_PASSWORD", "")

# --- API GUS (Bank Danych Lokalnych) ---
BDL_API_URL = "https://bdl.stat.gov.pl/api/v1"
BDL_API_KEY = os.getenv("BDL_API_KEY", "")


def db_url(uzytkownik=None, haslo=None):
    """Adres połączenia z bazą dla SQLAlchemy (domyślnie konto administratora)."""
    return URL.create(
        drivername="postgresql+psycopg",
        username=uzytkownik or DB_USER,
        password=haslo if haslo is not None else DB_PASSWORD,
        host=DB_HOST,
        port=DB_PORT,
        database=DB_NAME,
        query={"sslmode": DB_SSLMODE},
    )