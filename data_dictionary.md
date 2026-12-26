# Bluestock Mutual Fund Data Dictionary

## dim_fund

| Table    | Column             | Data Type   | Nullable   | Primary Key   | Foreign Key   | Description                         |
|:---------|:-------------------|:------------|:-----------|:--------------|:--------------|:------------------------------------|
| dim_fund | amfi_code          | TEXT        | No         | Yes           | -             | Unique AMFI mutual fund scheme code |
| dim_fund | fund_house         | TEXT        | Yes        | No            | -             | Asset management company name       |
| dim_fund | scheme_name        | TEXT        | Yes        | No            | -             | Mutual fund scheme name             |
| dim_fund | category           | TEXT        | Yes        | No            | -             | Mutual fund investment category     |
| dim_fund | sub_category       | TEXT        | Yes        | No            | -             | Detailed fund classification        |
| dim_fund | plan               | TEXT        | Yes        | No            | -             | Direct or regular investment plan   |
| dim_fund | launch_date        | TEXT        | Yes        | No            | -             | Scheme launch date                  |
| dim_fund | benchmark          | TEXT        | Yes        | No            | -             | Reference benchmark index           |
| dim_fund | expense_ratio_pct  | REAL        | Yes        | No            | -             | Annual expense ratio in percent     |
| dim_fund | exit_load_pct      | REAL        | Yes        | No            | -             | Applicable exit load percentage     |
| dim_fund | min_sip_amount     | INTEGER     | Yes        | No            | -             | Minimum SIP investment amount       |
| dim_fund | min_lumpsum_amount | INTEGER     | Yes        | No            | -             | Minimum lump sum investment         |
| dim_fund | fund_manager       | TEXT        | Yes        | No            | -             | Fund manager name                   |
| dim_fund | risk_category      | TEXT        | Yes        | No            | -             | Scheme risk classification          |
| dim_fund | sebi_category_code | TEXT        | Yes        | No            | -             | SEBI fund category code             |

## fact_nav

| Table    | Column          | Data Type   | Nullable   | Primary Key   | Foreign Key        | Description                         |
|:---------|:----------------|:------------|:-----------|:--------------|:-------------------|:------------------------------------|
| fact_nav | date            | TIMESTAMP   | No         | Yes           | -                  | Observation date                    |
| fact_nav | amfi_code       | TEXT        | No         | Yes           | dim_fund.amfi_code | Unique AMFI mutual fund scheme code |
| fact_nav | nav             | REAL        | Yes        | No            | -                  | Net asset value per unit            |
| fact_nav | is_observed_nav | INTEGER     | Yes        | No            | -                  | Actual NAV observation indicator    |
| fact_nav | daily_return    | REAL        | Yes        | No            | -                  | Daily NAV return as a decimal       |

## fact_performance

| Table            | Column               | Data Type   | Nullable   | Primary Key   | Foreign Key        | Description                                 |
|:-----------------|:---------------------|:------------|:-----------|:--------------|:-------------------|:--------------------------------------------|
| fact_performance | amfi_code            | TEXT        | No         | Yes           | dim_fund.amfi_code | Unique AMFI mutual fund scheme code         |
| fact_performance | scheme_name          | TEXT        | Yes        | No            | -                  | Mutual fund scheme name                     |
| fact_performance | fund_house           | TEXT        | Yes        | No            | -                  | Asset management company name               |
| fact_performance | category             | TEXT        | Yes        | No            | -                  | Mutual fund investment category             |
| fact_performance | plan                 | TEXT        | Yes        | No            | -                  | Direct or regular investment plan           |
| fact_performance | return_1yr_pct       | REAL        | Yes        | No            | -                  | One-year return percentage                  |
| fact_performance | return_3yr_pct       | REAL        | Yes        | No            | -                  | Three-year return percentage                |
| fact_performance | return_5yr_pct       | REAL        | Yes        | No            | -                  | Five-year return percentage                 |
| fact_performance | benchmark_3yr_pct    | REAL        | Yes        | No            | -                  | Three-year benchmark return                 |
| fact_performance | alpha                | REAL        | Yes        | No            | -                  | Reported risk-adjusted excess performance   |
| fact_performance | beta                 | REAL        | Yes        | No            | -                  | Sensitivity to benchmark movements          |
| fact_performance | sharpe_ratio         | REAL        | Yes        | No            | -                  | Risk-adjusted return using total volatility |
| fact_performance | sortino_ratio        | REAL        | Yes        | No            | -                  | Risk-adjusted return using downside risk    |
| fact_performance | std_dev_ann_pct      | REAL        | Yes        | No            | -                  | Annualized standard deviation percentage    |
| fact_performance | max_drawdown_pct     | REAL        | Yes        | No            | -                  | Maximum peak-to-trough decline percentage   |
| fact_performance | aum_crore            | INTEGER     | Yes        | No            | -                  | Assets under management in crore            |
| fact_performance | expense_ratio_pct    | REAL        | Yes        | No            | -                  | Annual expense ratio in percent             |
| fact_performance | morningstar_rating   | INTEGER     | Yes        | No            | -                  | Morningstar fund rating                     |
| fact_performance | risk_grade           | TEXT        | Yes        | No            | -                  | Reported fund risk grade                    |
| fact_performance | negative_sharpe_flag | INTEGER     | Yes        | No            | -                  | Indicator of negative Sharpe ratio          |

## fact_aum

| Table    | Column         | Data Type   | Nullable   | Primary Key   | Foreign Key   | Description                           |
|:---------|:---------------|:------------|:-----------|:--------------|:--------------|:--------------------------------------|
| fact_aum | date           | TEXT        | No         | Yes           | -             | Observation date                      |
| fact_aum | fund_house     | TEXT        | No         | Yes           | -             | Asset management company name         |
| fact_aum | aum_lakh_crore | REAL        | Yes        | No            | -             | Assets under management in lakh crore |
| fact_aum | aum_crore      | INTEGER     | Yes        | No            | -             | Assets under management in crore      |
| fact_aum | num_schemes    | INTEGER     | Yes        | No            | -             | Number of mutual fund schemes         |

## fact_sip

| Table    | Column                    | Data Type   | Nullable   | Primary Key   | Foreign Key   | Description                      |
|:---------|:--------------------------|:------------|:-----------|:--------------|:--------------|:---------------------------------|
| fact_sip | month                     | TEXT        | No         | Yes           | -             | Monthly reporting period         |
| fact_sip | sip_inflow_crore          | INTEGER     | Yes        | No            | -             | Monthly SIP inflows in crore     |
| fact_sip | active_sip_accounts_crore | REAL        | Yes        | No            | -             | Active SIP accounts in crore     |
| fact_sip | new_sip_accounts_lakh     | REAL        | Yes        | No            | -             | New SIP accounts in lakh         |
| fact_sip | sip_aum_lakh_crore        | REAL        | Yes        | No            | -             | SIP assets in lakh crore         |
| fact_sip | yoy_growth_pct            | REAL        | Yes        | No            | -             | Year-over-year growth percentage |

## fact_category_inflows

| Table                 | Column           | Data Type   | Nullable   | Primary Key   | Foreign Key   | Description                     |
|:----------------------|:-----------------|:------------|:-----------|:--------------|:--------------|:--------------------------------|
| fact_category_inflows | month            | TEXT        | No         | Yes           | -             | Monthly reporting period        |
| fact_category_inflows | category         | TEXT        | No         | Yes           | -             | Mutual fund investment category |
| fact_category_inflows | net_inflow_crore | REAL        | Yes        | No            | -             | Net investment inflow in crore  |

## fact_folios

| Table       | Column              | Data Type   | Nullable   | Primary Key   | Foreign Key   | Description                    |
|:------------|:--------------------|:------------|:-----------|:--------------|:--------------|:-------------------------------|
| fact_folios | month               | TEXT        | No         | Yes           | -             | Monthly reporting period       |
| fact_folios | total_folios_crore  | REAL        | Yes        | No            | -             | Total investor folios in crore |
| fact_folios | equity_folios_crore | REAL        | Yes        | No            | -             | Equity fund folios in crore    |
| fact_folios | debt_folios_crore   | REAL        | Yes        | No            | -             | Debt fund folios in crore      |
| fact_folios | hybrid_folios_crore | REAL        | Yes        | No            | -             | Hybrid fund folios in crore    |
| fact_folios | others_folios_crore | REAL        | Yes        | No            | -             | Other fund folios in crore     |

## fact_holdings

| Table         | Column            | Data Type   | Nullable   | Primary Key   | Foreign Key        | Description                         |
|:--------------|:------------------|:------------|:-----------|:--------------|:-------------------|:------------------------------------|
| fact_holdings | amfi_code         | TEXT        | No         | Yes           | dim_fund.amfi_code | Unique AMFI mutual fund scheme code |
| fact_holdings | stock_symbol      | TEXT        | No         | Yes           | -                  | Stock trading symbol                |
| fact_holdings | stock_name        | TEXT        | Yes        | No            | -                  | Company or stock name               |
| fact_holdings | sector            | TEXT        | Yes        | No            | -                  | Industry sector                     |
| fact_holdings | weight_pct        | REAL        | Yes        | No            | -                  | Portfolio allocation percentage     |
| fact_holdings | market_value_cr   | REAL        | Yes        | No            | -                  | Holding market value in crore       |
| fact_holdings | current_price_inr | REAL        | Yes        | No            | -                  | Stock price in Indian rupees        |
| fact_holdings | portfolio_date    | TEXT        | No         | Yes           | -                  | Portfolio reporting date            |

## fact_benchmark

| Table          | Column      | Data Type   | Nullable   | Primary Key   | Foreign Key   | Description                   |
|:---------------|:------------|:------------|:-----------|:--------------|:--------------|:------------------------------|
| fact_benchmark | date        | TEXT        | No         | Yes           | -             | Observation date              |
| fact_benchmark | index_name  | TEXT        | No         | Yes           | -             | Benchmark index name          |
| fact_benchmark | close_value | REAL        | Yes        | No            | -             | Benchmark closing index value |

## fact_transactions

| Table             | Column             | Data Type   | Nullable   | Primary Key   | Foreign Key        | Description                             |
|:------------------|:-------------------|:------------|:-----------|:--------------|:-------------------|:----------------------------------------|
| fact_transactions | transaction_id     | INTEGER     | No         | Yes           | -                  | Generated unique transaction identifier |
| fact_transactions | investor_id        | TEXT        | Yes        | No            | -                  | Investor identifier                     |
| fact_transactions | transaction_date   | TIMESTAMP   | Yes        | No            | -                  | Date of investment transaction          |
| fact_transactions | amfi_code          | TEXT        | Yes        | No            | dim_fund.amfi_code | Unique AMFI mutual fund scheme code     |
| fact_transactions | transaction_type   | TEXT        | Yes        | No            | -                  | Type of investment transaction          |
| fact_transactions | amount_inr         | INTEGER     | Yes        | No            | -                  | Transaction amount in Indian rupees     |
| fact_transactions | state              | TEXT        | Yes        | No            | -                  | Investor state                          |
| fact_transactions | city               | TEXT        | Yes        | No            | -                  | Investor city                           |
| fact_transactions | city_tier          | TEXT        | Yes        | No            | -                  | City classification tier                |
| fact_transactions | age_group          | TEXT        | Yes        | No            | -                  | Investor age category                   |
| fact_transactions | gender             | TEXT        | Yes        | No            | -                  | Recorded investor gender                |
| fact_transactions | annual_income_lakh | REAL        | Yes        | No            | -                  | Annual income in lakh rupees            |
| fact_transactions | payment_mode       | TEXT        | Yes        | No            | -                  | Transaction payment method              |
| fact_transactions | kyc_status         | TEXT        | Yes        | No            | -                  | Know Your Customer verification status  |

