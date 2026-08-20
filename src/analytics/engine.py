from __future__ import annotations

import re
import sqlite3
from typing import Any

from src.config import DB_PATH


def _ensure_db() -> None:
    if not DB_PATH.exists():
        from src.db.build_db import build_database
        build_database()


def query_business_unit_variance(year: int | None = None, quarter: str | None = None) -> list[dict[str, Any]]:
    _ensure_db()
    where, params = [], []
    if year:
        where.append("d.year = ?")
        params.append(year)
    if quarter:
        where.append("d.quarter = ?")
        params.append(quarter.upper())
    predicate = "WHERE " + " AND ".join(where) if where else ""
    sql = f"""
    SELECT b.business_unit,
           ROUND(SUM(f.actual_revenue), 2) AS actual_revenue,
           ROUND(SUM(f.forecast_revenue), 2) AS forecast_revenue,
           ROUND(SUM(f.actual_revenue - f.forecast_revenue), 2) AS variance,
           ROUND(100.0 * SUM(f.actual_revenue - f.forecast_revenue) / SUM(f.forecast_revenue), 2) AS variance_pct
    FROM fact_financial_performance f
    JOIN dim_date d ON f.date_key = d.date_key
    JOIN dim_business_unit b ON f.business_unit_key = b.business_unit_key
    {predicate}
    GROUP BY b.business_unit
    ORDER BY variance ASC
    """
    with sqlite3.connect(DB_PATH) as conn:
        conn.row_factory = sqlite3.Row
        return [dict(r) for r in conn.execute(sql, params).fetchall()]


def query_month_business_unit(month: str, business_unit: str) -> dict[str, Any] | None:
    _ensure_db()
    sql = """
    SELECT d.date, b.business_unit,
           ROUND(SUM(f.actual_revenue), 2) actual_revenue,
           ROUND(SUM(f.forecast_revenue), 2) forecast_revenue,
           ROUND(SUM(f.actual_revenue - f.forecast_revenue), 2) variance,
           ROUND(100.0 * SUM(f.actual_revenue - f.forecast_revenue) / SUM(f.forecast_revenue), 2) variance_pct
    FROM fact_financial_performance f
    JOIN dim_date d ON f.date_key = d.date_key
    JOIN dim_business_unit b ON f.business_unit_key = b.business_unit_key
    WHERE d.date LIKE ? AND LOWER(b.business_unit) = LOWER(?)
    GROUP BY d.date, b.business_unit
    """
    with sqlite3.connect(DB_PATH) as conn:
        conn.row_factory = sqlite3.Row
        row = conn.execute(sql, (f"{month}%", business_unit)).fetchone()
        return dict(row) if row else None


def extract_period(question: str) -> tuple[int | None, str | None]:
    y = re.search(r"20\d{2}", question)
    q = re.search(r"\bQ([1-4])\b", question, re.I)
    return (int(y.group()) if y else None, f"Q{q.group(1)}" if q else None)


def analytical_context(question: str) -> str:
    q = question.lower()
    year, quarter = extract_period(question)
    if "march" in q and "2026" in q and "cloud" in q:
        row = query_month_business_unit("2026-03", "Cloud")
        if row:
            return (
                "Structured financial metrics:\n"
                f"Cloud March 2026 actual=${row['actual_revenue']:,.0f}; forecast=${row['forecast_revenue']:,.0f}; "
                f"variance=${row['variance']:,.0f} ({row['variance_pct']}%)."
            )
    if "variance" in q or "business unit" in q or "underperform" in q:
        rows = query_business_unit_variance(year, quarter)
        if rows:
            lines = [
                f"{r['business_unit']}: actual=${r['actual_revenue']:,.0f}, forecast=${r['forecast_revenue']:,.0f}, "
                f"variance=${r['variance']:,.0f} ({r['variance_pct']}%)"
                for r in rows
            ]
            return "Structured financial metrics:\n" + "\n".join(lines)
    return ""
