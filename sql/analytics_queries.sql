
-- Q1. Top 10 funds by 5-year returns
SELECT scheme_name, fund_house, category,
       return_5yr_pct, risk_grade
FROM fact_performance
ORDER BY return_5yr_pct DESC
LIMIT 10;


-- Q2. Average NAV by mutual fund scheme
SELECT f.scheme_name, ROUND(AVG(n.nav), 2) AS average_nav
FROM fact_nav n
JOIN dim_fund f ON n.amfi_code = f.amfi_code
GROUP BY f.amfi_code, f.scheme_name
ORDER BY average_nav DESC;


-- Q3. Monthly SIP inflows and growth
SELECT month, sip_inflow_crore, yoy_growth_pct
FROM fact_sip_inflows
ORDER BY month;


-- Q4. Latest AUM by fund house
SELECT a.fund_house, a.date, a.aum_crore
FROM fact_aum a
JOIN (
    SELECT fund_house, MAX(date) AS latest_date
    FROM fact_aum
    GROUP BY fund_house
) latest
ON a.fund_house = latest.fund_house
AND a.date = latest.latest_date
ORDER BY a.aum_crore DESC;


-- Q5. Category-wise total net inflows
SELECT category,
       ROUND(SUM(net_inflow_crore), 2) AS total_inflow_crore
FROM fact_category_inflows
GROUP BY category
ORDER BY total_inflow_crore DESC;


-- Q6. Transaction analysis by transaction type
SELECT transaction_type,
       COUNT(*) AS transaction_count,
       ROUND(SUM(amount_inr), 2) AS total_amount_inr
FROM fact_transactions
GROUP BY transaction_type
ORDER BY total_amount_inr DESC;


-- Q7. Investor payment mode analysis
SELECT payment_mode,
       COUNT(*) AS transaction_count,
       ROUND(SUM(amount_inr), 2) AS total_amount_inr
FROM fact_transactions
GROUP BY payment_mode
ORDER BY transaction_count DESC;


-- Q8. KYC verification analysis
SELECT kyc_status,
       COUNT(*) AS investor_transactions,
       ROUND(100.0 * COUNT(*) /
       (SELECT COUNT(*) FROM fact_transactions), 2) AS percentage
FROM fact_transactions
GROUP BY kyc_status;


-- Q9. Sector-wise portfolio holdings
SELECT sector,
       COUNT(*) AS holding_records,
       ROUND(SUM(market_value_cr), 2) AS total_market_value_cr
FROM fact_holdings
GROUP BY sector
ORDER BY total_market_value_cr DESC;


-- Q10. Fund returns versus benchmark
SELECT scheme_name, fund_house, category,
       return_3yr_pct, benchmark_3yr_pct,
       ROUND(return_3yr_pct - benchmark_3yr_pct, 2) AS excess_return_pct
FROM fact_performance
ORDER BY excess_return_pct DESC;
