from sqlalchemy import create_engine, text

from config import db_url

engine = create_engine(db_url())

with engine.connect() as conn:
    wersja = conn.execute(text("SELECT version();")).scalar()
    baza = conn.execute(text("SELECT current_database();")).scalar()

print("Połączono z bazą:", baza)
print(wersja)