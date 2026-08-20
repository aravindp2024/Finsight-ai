from __future__ import annotations

import random
from pathlib import Path
import pandas as pd

from src.config import RAW_DIR, DOCS_DIR

REGIONS = ["North America", "Europe", "Asia Pacific"]
BUSINESS_UNITS = ["Cloud", "Data & AI", "Security", "Productivity"]
PRODUCTS = {
    "Cloud": ["Compute", "Storage"],
    "Data & AI": ["Analytics", "AI Platform"],
    "Security": ["Identity", "Threat Protection"],
    "Productivity": ["Collaboration", "Automation"],
}


def generate(seed: int = 42) -> tuple[Path, Path, Path]:
    random.seed(seed)
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    DOCS_DIR.mkdir(parents=True, exist_ok=True)

    dates = pd.date_range("2025-01-01", "2026-06-01", freq="MS")
    records = []
    record_id = 1
    for dt in dates:
        seasonality = 1 + (dt.month - 6) * 0.008
        for region in REGIONS:
            region_factor = {"North America": 1.25, "Europe": 0.95, "Asia Pacific": 1.05}[region]
            for bu in BUSINESS_UNITS:
                bu_factor = {"Cloud": 1.35, "Data & AI": 1.20, "Security": 0.90, "Productivity": 1.00}[bu]
                for product in PRODUCTS[bu]:
                    base = 1_000_000 * region_factor * bu_factor * seasonality
                    noise = random.uniform(0.92, 1.08)
                    actual = base * noise
                    forecast_bias = random.uniform(0.94, 1.07)
                    forecast = actual * forecast_bias
                    # Create a deliberate Cloud underperformance in Mar-2026 for demo questions.
                    if dt == pd.Timestamp("2026-03-01") and bu == "Cloud":
                        actual *= 0.82
                        forecast *= 1.03
                    records.append({
                        "record_id": record_id,
                        "month": dt.strftime("%Y-%m-%d"),
                        "region": region,
                        "business_unit": bu,
                        "product": product,
                        "actual_revenue": round(actual, 2),
                        "forecast_revenue": round(forecast, 2),
                    })
                    record_id += 1

    df = pd.DataFrame(records)
    revenue_path = RAW_DIR / "revenue_forecast.csv"
    df.to_csv(revenue_path, index=False)

    notes = [
        {
            "document_id": "FIN-2026-03-CLOUD",
            "title": "March 2026 Cloud Business Commentary",
            "content": (
                "Cloud revenue underperformed forecast in March 2026. The primary drivers were delayed "
                "enterprise migrations in North America, temporary capacity constraints in two regions, "
                "and customer optimization of compute workloads. Storage demand remained comparatively stable. "
                "Management expects part of the delayed migration demand to shift into the next quarter."
            ),
        },
        {
            "document_id": "FIN-2026-Q2-AI",
            "title": "Data and AI Quarterly Commentary",
            "content": (
                "Data & AI demand remained strong during the quarter, led by analytics modernization and AI platform adoption. "
                "Growth was strongest in Asia Pacific and North America. Key risks include longer procurement cycles for large enterprises."
            ),
        },
        {
            "document_id": "FIN-2026-Q2-SEC",
            "title": "Security Business Commentary",
            "content": (
                "Security revenue tracked close to plan. Identity products benefited from consolidation projects, while threat protection "
                "growth was moderated by competitive pricing. Renewal rates were stable across major regions."
            ),
        },
        {
            "document_id": "FIN-2026-Q2-PROD",
            "title": "Productivity Business Commentary",
            "content": (
                "Productivity revenue was supported by collaboration renewals and automation adoption. Europe showed modest softness "
                "because of delayed seat expansion, partially offset by stronger North American automation demand."
            ),
        },
    ]
    notes_df = pd.DataFrame(notes)
    notes_path = DOCS_DIR / "financial_commentary.csv"
    notes_df.to_csv(notes_path, index=False)

    metrics = (
        df.groupby(["month", "business_unit"], as_index=False)[["actual_revenue", "forecast_revenue"]]
        .sum()
    )
    metrics["variance"] = metrics["actual_revenue"] - metrics["forecast_revenue"]
    metrics["variance_pct"] = (metrics["variance"] / metrics["forecast_revenue"] * 100).round(2)
    metrics_path = RAW_DIR / "monthly_business_unit_metrics.csv"
    metrics.to_csv(metrics_path, index=False)
    return revenue_path, notes_path, metrics_path


if __name__ == "__main__":
    paths = generate()
    print("Generated:")
    for p in paths:
        print(f" - {p}")
