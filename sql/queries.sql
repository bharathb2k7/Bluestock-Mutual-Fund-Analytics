-- Bluestock Mutual Fund Analytics
-- Day 2: Analytical SQL Queries

-- 01. Top 5 Funds by AUM
SELECT scheme_name, fund_house, aum_crore
        FROM fact_performance
        ORDER BY aum_crore DESC
        LIMIT 5;

-- 02. Average NAV per Month
SELECT SUBSTR(date, 1, 7) AS month,
               ROUND(AVG(nav), 2) AS average_nav
        FROM fact_nav
        WHERE is_observed_nav = 1
        GROUP BY month
        ORDER BY month;

-- 03. SIP Inflow YoY Growth
SELECT month, sip_inflow_crore,
               yoy_growth_pct
        FROM fact_sip
        ORDER BY month;

-- 04. Transactions by State
SELECT state,
               COUNT(*) AS total_transactions,
               ROUND(SUM(amount_inr), 2) AS total_amount
        FROM fact_transactions
        GROUP BY state
        ORDER BY total_amount DESC;

-- 05. Funds with Expense Ratio Below 1 Percent
SELECT scheme_name, category, expense_ratio_pct
        FROM dim_fund
        WHERE expense_ratio_pct < 1
        ORDER BY expense_ratio_pct;

-- 06. Top 10 Funds by Three-Year Return
SELECT scheme_name, category, return_3yr_pct
        FROM fact_performance
        WHERE return_3yr_pct IS NOT NULL
        ORDER BY return_3yr_pct DESC
        LIMIT 10;

-- 07. Average Sharpe Ratio by Category
SELECT category,
               ROUND(AVG(sharpe_ratio), 3) AS avg_sharpe
        FROM fact_performance
        GROUP BY category
        ORDER BY avg_sharpe DESC;

-- 08. Transactions by Investment Type
SELECT transaction_type,
               COUNT(*) AS transaction_count,
               ROUND(SUM(amount_inr), 2) AS total_amount
        FROM fact_transactions
        GROUP BY transaction_type
        ORDER BY total_amount DESC;

-- 09. Sector-wise Portfolio Holdings
SELECT sector,
               COUNT(DISTINCT stock_symbol) AS stocks,
               ROUND(SUM(market_value_cr), 2) AS market_value
        FROM fact_holdings
        GROUP BY sector
        ORDER BY market_value DESC;

-- 10. Fund Performance Against Benchmark
SELECT f.scheme_name,
               f.category,
               p.return_3yr_pct,
               p.benchmark_3yr_pct,
               ROUND(
                   p.return_3yr_pct - p.benchmark_3yr_pct,
                   2
               ) AS excess_return
        FROM dim_fund f
        JOIN fact_performance p
        ON f.amfi_code = p.amfi_code
        ORDER BY excess_return DESC;

