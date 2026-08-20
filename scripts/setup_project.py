from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.data.generate_data import generate
from src.db.build_db import build_database
from src.ingestion.incremental import incremental_load, reset

if __name__ == "__main__":
    generate()
    reset()
    load = incremental_load()
    db = build_database()
    print(f"Incremental load: {load}")
    print(f"Project data initialized. Database: {db}")
