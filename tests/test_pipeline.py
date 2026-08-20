from pathlib import Path
import sqlite3
import pandas as pd

from src.data.generate_data import generate
from src.db.build_db import build_database
from src.config import DB_PATH


def test_generate_data():
    revenue, notes, metrics = generate(seed=42)
    assert revenue.exists() and notes.exists() and metrics.exists()
    df = pd.read_csv(revenue)
    assert len(df) > 400
    assert {"actual_revenue", "forecast_revenue", "business_unit", "region"}.issubset(df.columns)


def test_build_star_schema():
    build_database()
    assert Path(DB_PATH).exists()
    with sqlite3.connect(DB_PATH) as conn:
        tables = {r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table'")}
        assert {"dim_date", "dim_region", "dim_business_unit", "dim_product", "fact_financial_performance"}.issubset(tables)
        count = conn.execute("SELECT COUNT(*) FROM fact_financial_performance").fetchone()[0]
        assert count > 400
