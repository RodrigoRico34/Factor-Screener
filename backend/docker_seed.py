from sqlalchemy import text

from app.data.database import SessionLocal
from seed import seed

db = SessionLocal()
try:
    # factors is filled last, rows here mean the seed finished
    # scalar() returns the COUNT value directly, not a row
    already_seeded = db.execute(text("SELECT COUNT(*) FROM factors")).scalar() > 0
finally:
    db.close()

if already_seeded:
    print("Database already seeded, nothing to do.")
else:
    print("Empty database, seeding (this takes a few minutes)...")
    seed()
    print("Seed finished, the app is ready.")