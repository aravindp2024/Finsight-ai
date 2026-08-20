-- Example analytical queries for the SQLite star schema.

-- 1. Forecast variance by business unit
SELECT
    b.business_unit,
    ROUND(SUM(f.actual_revenue), 2) AS actual_revenue,
    ROUND(SUM(f.forecast_revenue), 2) AS forecast_revenue,
    ROUND(SUM(f.actual_revenue - f.forecast_revenue), 2) AS variance,
    ROUND(100.0 * SUM(f.actual_revenue - f.forecast_revenue) / SUM(f.forecast_revenue), 2) AS variance_pct
FROM fact_financial_performance f
JOIN dim_business_unit b ON f.business_unit_key = b.business_unit_key
GROUP BY b.business_unit
ORDER BY variance;

-- 2. Monthly actual vs forecast trend
SELECT
    d.date,
    ROUND(SUM(f.actual_revenue), 2) AS actual_revenue,
    ROUND(SUM(f.forecast_revenue), 2) AS forecast_revenue
FROM fact_financial_performance f
JOIN dim_date d ON f.date_key = d.date_key
GROUP BY d.date
ORDER BY d.date;

-- 3. Region performance
SELECT
    r.region,
    ROUND(SUM(f.actual_revenue), 2) AS actual_revenue,
    ROUND(SUM(f.variance), 2) AS variance
FROM fact_financial_performance f
JOIN dim_region r ON f.region_key = r.region_key
GROUP BY r.region
ORDER BY actual_revenue DESC;
