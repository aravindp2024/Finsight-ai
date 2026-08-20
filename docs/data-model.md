# Data Model

## Fact grain

`fact_financial_performance` contains one row per:

**month × region × business unit × product**

The synthetic source currently generates three regions, four business units, and two products per business unit for each month in the configured date range.

## Dimensions

### `dim_date`

| Column | Description |
|---|---|
| `date_key` | Integer key in `YYYYMMDD` form |
| `date` | Month-start date |
| `year` | Calendar year |
| `month_num` | Calendar month number |
| `month_name` | Calendar month name |
| `quarter` | Calendar quarter |

### `dim_region`

| Column | Description |
|---|---|
| `region_key` | Surrogate key |
| `region` | Region name |

### `dim_business_unit`

| Column | Description |
|---|---|
| `business_unit_key` | Surrogate key |
| `business_unit` | Business unit name |

### `dim_product`

| Column | Description |
|---|---|
| `product_key` | Surrogate key |
| `product` | Product name |

## Fact table

### `fact_financial_performance`

| Column | Description |
|---|---|
| `record_id` | Synthetic source record identifier |
| `date_key` | Foreign key to `dim_date` |
| `region_key` | Foreign key to `dim_region` |
| `business_unit_key` | Foreign key to `dim_business_unit` |
| `product_key` | Foreign key to `dim_product` |
| `actual_revenue` | Synthetic actual revenue |
| `forecast_revenue` | Synthetic forecast revenue |
| `variance` | `actual_revenue - forecast_revenue` |
| `variance_pct` | `(actual_revenue - forecast_revenue) / forecast_revenue * 100` |

A negative variance indicates actual revenue below forecast. A positive variance indicates actual revenue above forecast.

## Modeling choices

The schema uses separate dimensions even though the local dataset is small. This keeps query patterns representative of analytical systems and makes the model easy to replace with a cloud warehouse later.

The local implementation rebuilds the SQLite schema from deterministic source data. Production systems would typically use managed schema migrations, durable surrogate-key handling, incremental fact loading, and explicit slowly changing dimension strategies.
