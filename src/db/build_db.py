from __future__ import annotations

import sqlite3
import pandas as pd

from src.config import RAW_DIR, PROCESSED_DIR, DB_PATH
from src.ingestion.incremental import BRONZE_FILE


def build_database() -> str:
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    source = BRONZE_FILE if BRONZE_FILE.exists() else RAW_DIR / "revenue_forecast.csv"
    if not source.exists():
        from src.data.generate_data import generate
        generate()
        source = RAW_DIR / "revenue_forecast.csv"

    df = pd.read_csv(source, parse_dates=["month"])
    dim_date = pd.DataFrame({"date": sorted(df["month"].dt.strftime("%Y-%m-%d").unique())})
    dim_date["date_key"] = pd.to_datetime(dim_date["date"]).dt.strftime("%Y%m%d").astype(int)
    dt = pd.to_datetime(dim_date["date"])
    dim_date["year"] = dt.dt.year
    dim_date["month_num"] = dt.dt.month
    dim_date["month_name"] = dt.dt.month_name()
    dim_date["quarter"] = "Q" + dt.dt.quarter.astype(str)

    def dimension(col: str, key: str) -> pd.DataFrame:
        vals = sorted(df[col].unique())
        return pd.DataFrame({key: range(1, len(vals) + 1), col: vals})

    dim_region = dimension("region", "region_key")
    dim_bu = dimension("business_unit", "business_unit_key")
    dim_product = dimension("product", "product_key")

    fact = df.copy()
    fact["date"] = fact["month"].dt.strftime("%Y-%m-%d")
    fact = fact.merge(dim_date[["date", "date_key"]], on="date")
    fact = fact.merge(dim_region, on="region")
    fact = fact.merge(dim_bu, on="business_unit")
    fact = fact.merge(dim_product, on="product")
    fact["variance"] = fact["actual_revenue"] - fact["forecast_revenue"]
    fact["variance_pct"] = fact["variance"] / fact["forecast_revenue"] * 100
    fact = fact[[
        "record_id", "date_key", "region_key", "business_unit_key", "product_key",
        "actual_revenue", "forecast_revenue", "variance", "variance_pct"
    ]]

    with sqlite3.connect(DB_PATH) as conn:
        dim_date.to_sql("dim_date", conn, if_exists="replace", index=False)
        dim_region.to_sql("dim_region", conn, if_exists="replace", index=False)
        dim_bu.to_sql("dim_business_unit", conn, if_exists="replace", index=False)
        dim_product.to_sql("dim_product", conn, if_exists="replace", index=False)
        fact.to_sql("fact_financial_performance", conn, if_exists="replace", index=False)
        conn.executescript("""
        CREATE INDEX IF NOT EXISTS idx_fact_date ON fact_financial_performance(date_key);
        CREATE INDEX IF NOT EXISTS idx_fact_bu ON fact_financial_performance(business_unit_key);
        CREATE INDEX IF NOT EXISTS idx_fact_region ON fact_financial_performance(region_key);
        """)
    return str(DB_PATH)


if __name__ == "__main__":
    print(build_database())
