import os

# app.data.database creates the SQLAlchemy engine as soon as it is imported, and it needs a
# DATABASE_URL for that. The unit tests never touch a real database, so a dummy SQLite URL is
# enough
# This runs before the test files are imported
os.environ.setdefault("DATABASE_URL", "sqlite://")
