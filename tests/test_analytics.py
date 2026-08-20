from src.analytics.engine import query_business_unit_variance, query_month_business_unit


def test_q1_2026_variance():
    rows = query_business_unit_variance(2026, "Q1")
    assert len(rows) == 4
    assert rows[0]["variance"] <= rows[-1]["variance"]


def test_march_cloud_has_negative_variance():
    row = query_month_business_unit("2026-03", "Cloud")
    assert row is not None
    assert row["variance"] < 0
