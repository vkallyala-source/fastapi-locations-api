from sqlalchemy import text
from app.database import engine

with engine.connect() as conn:
    rows = conn.execute(text("SELECT id,street,city FROM addresses ORDER BY rowid")).fetchall()
    for r in rows:
        print(r)
