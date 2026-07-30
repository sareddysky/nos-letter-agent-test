"""
Standalone seeding script, for re-seeding without starting the whole app:

    python scripts/seed.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.core.config import get_settings  # noqa: E402
from app.core.database import Base, SessionLocal, engine  # noqa: E402
from app.seed.seeder import seed_database  # noqa: E402

import app.models  # noqa: E402,F401

if __name__ == "__main__":
    settings = get_settings()
    Base.metadata.create_all(engine)
    db = SessionLocal()
    try:
        created = seed_database(db, case_count=settings.seed_case_count)
        print(f"Seeded {created} cases." if created else "Cases already exist; skipped seeding.")
    finally:
        db.close()
