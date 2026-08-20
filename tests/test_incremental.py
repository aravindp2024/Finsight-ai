import pandas as pd

from src.data.generate_data import generate
from src.config import RAW_DIR
from src.ingestion.incremental import incremental_load, reset, get_watermark


def test_watermark_incremental_load():
    generate(seed=42)
    reset()
    first = incremental_load()
    assert first["rows_loaded"] > 400
    assert first["watermark_after"] == get_watermark()

    second = incremental_load()
    assert second["rows_loaded"] == 0

    source = RAW_DIR / "revenue_forecast.csv"
    df = pd.read_csv(source)
    extra = df.iloc[-1].copy()
    extra["record_id"] = int(df["record_id"].max()) + 1
    df = pd.concat([df, pd.DataFrame([extra])], ignore_index=True)
    df.to_csv(source, index=False)

    third = incremental_load()
    assert third["rows_loaded"] == 1
    assert third["watermark_after"] == int(extra["record_id"])

    # Restore deterministic source data for other tests/demo.
    generate(seed=42)
    reset()
