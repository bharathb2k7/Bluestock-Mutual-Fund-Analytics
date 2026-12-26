PRAGMA foreign_keys = ON;

CREATE TABLE "dim_fund" ("amfi_code" TEXT NOT NULL, "fund_house" TEXT, "scheme_name" TEXT, "category" TEXT, "sub_category" TEXT, "plan" TEXT, "launch_date" TEXT, "benchmark" TEXT, "expense_ratio_pct" REAL, "exit_load_pct" REAL, "min_sip_amount" INTEGER, "min_lumpsum_amount" INTEGER, "fund_manager" TEXT, "risk_category" TEXT, "sebi_category_code" TEXT, PRIMARY KEY ("amfi_code"));

CREATE TABLE "fact_aum" ("date" TEXT NOT NULL, "fund_house" TEXT NOT NULL, "aum_lakh_crore" REAL, "aum_crore" INTEGER, "num_schemes" INTEGER, PRIMARY KEY ("fund_house", "date"));

CREATE TABLE "fact_benchmark" ("date" TEXT NOT NULL, "index_name" TEXT NOT NULL, "close_value" REAL, PRIMARY KEY ("index_name", "date"));

CREATE TABLE "fact_category_inflows" ("month" TEXT NOT NULL, "category" TEXT NOT NULL, "net_inflow_crore" REAL, PRIMARY KEY ("month", "category"));

CREATE TABLE "fact_folios" ("month" TEXT NOT NULL, "total_folios_crore" REAL, "equity_folios_crore" REAL, "debt_folios_crore" REAL, "hybrid_folios_crore" REAL, "others_folios_crore" REAL, PRIMARY KEY ("month"));

CREATE TABLE "fact_holdings" ("amfi_code" TEXT NOT NULL, "stock_symbol" TEXT NOT NULL, "stock_name" TEXT, "sector" TEXT, "weight_pct" REAL, "market_value_cr" REAL, "current_price_inr" REAL, "portfolio_date" TEXT NOT NULL, PRIMARY KEY ("amfi_code", "stock_symbol", "portfolio_date"), FOREIGN KEY (amfi_code) REFERENCES dim_fund(amfi_code));

CREATE TABLE "fact_nav" ("date" TIMESTAMP NOT NULL, "amfi_code" TEXT NOT NULL, "nav" REAL, "is_observed_nav" INTEGER, "daily_return" REAL, PRIMARY KEY ("amfi_code", "date"), FOREIGN KEY (amfi_code) REFERENCES dim_fund(amfi_code));

CREATE TABLE "fact_performance" ("amfi_code" TEXT NOT NULL, "scheme_name" TEXT, "fund_house" TEXT, "category" TEXT, "plan" TEXT, "return_1yr_pct" REAL, "return_3yr_pct" REAL, "return_5yr_pct" REAL, "benchmark_3yr_pct" REAL, "alpha" REAL, "beta" REAL, "sharpe_ratio" REAL, "sortino_ratio" REAL, "std_dev_ann_pct" REAL, "max_drawdown_pct" REAL, "aum_crore" INTEGER, "expense_ratio_pct" REAL, "morningstar_rating" INTEGER, "risk_grade" TEXT, "negative_sharpe_flag" INTEGER, PRIMARY KEY ("amfi_code"), FOREIGN KEY (amfi_code) REFERENCES dim_fund(amfi_code));

CREATE TABLE "fact_sip" ("month" TEXT NOT NULL, "sip_inflow_crore" INTEGER, "active_sip_accounts_crore" REAL, "new_sip_accounts_lakh" REAL, "sip_aum_lakh_crore" REAL, "yoy_growth_pct" REAL, PRIMARY KEY ("month"));

CREATE TABLE "fact_transactions" (transaction_id INTEGER PRIMARY KEY, "investor_id" TEXT, "transaction_date" TIMESTAMP, "amfi_code" TEXT, "transaction_type" TEXT, "amount_inr" INTEGER, "state" TEXT, "city" TEXT, "city_tier" TEXT, "age_group" TEXT, "gender" TEXT, "annual_income_lakh" REAL, "payment_mode" TEXT, "kyc_status" TEXT, FOREIGN KEY (amfi_code) REFERENCES dim_fund(amfi_code));
