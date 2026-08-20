from __future__ import annotations

import json
from pathlib import Path
import pandas as pd

from src.config import RAW_DIR, DATA_DIR

BRONZE_DIR = DATA_DIR / "bronze"
STATE_DIR = DATA_DIR / "state"
BRONZE_FILE = BRONZE_DIR / "revenue_forecast_bronze.csv"
WATERMARK_FILE = STATE_DIR / "watermark.json"


def get_watermark() -> int:
    if not WATERMARK_FILE.exists():
        return 0
    return int(json.loads(WATERMARK_FILE.read_text()).get("last_record_id", 0))


def set_watermark(value: int) -> None:
    STATE_DIR.mkdir(parents=True, exist_ok=True)
    WATERMARK_FILE.write_text(json.dumps({"last_record_id": int(value)}, indent=2))


def reset() -> None:
    if BRONZE_FILE.exists():
        BRONZE_FILE.unlink()
    if WATERMARK_FILE.exists():
        WATERMARK_FILE.unlink()


def incremental_load() -> dict:
    source = RAW_DIR / "revenue_forecast.csv"
    if not source.exists():
        from src.data.generate_data import generate
        generate()
    df = pd.read_csv(source)
    watermark_before = get_watermark()
    new_rows = df[df["record_id"] > watermark_before].copy().sort_values("record_id")
    BRONZE_DIR.mkdir(parents=True, exist_ok=True)
    if not new_rows.empty:
        new_rows.to_csv(BRONZE_FILE, mode="a", header=not BRONZE_FILE.exists(), index=False)
        set_watermark(int(new_rows["record_id"].max()))
    return {
        "watermark_before": watermark_before,
        "watermark_after": get_watermark(),
        "rows_loaded": int(len(new_rows)),
        "bronze_file": str(BRONZE_FILE),
    }


if __name__ == "__main__":
    print(incremental_load())
