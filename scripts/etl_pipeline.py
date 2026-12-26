
import pandas as pd
import numpy as np
import sqlite3
import argparse
import sys
import build_database as loader
from pathlib import Path

def run_etl(project):

    PROJECT = Path(project).resolve()

    RAW = PROJECT / "data/raw"
    PROCESSED = PROJECT / "data/processed"
    DB = PROJECT / "data/db"
    REPORTS = PROJECT / "reports"
    SQL = PROJECT / "sql"

    for folder in [PROCESSED, DB, REPORTS]:
        folder.mkdir(parents=True, exist_ok=True)

    print("STARTING ETL PIPELINE")

    datasets = {}

    for file in sorted(RAW.glob("[0-9][0-9]_*.csv")):
        datasets[file.stem] = pd.read_csv(file)
        print(file.name, datasets[file.stem].shape)

    assert len(datasets) == 10

    cleaned = {}

    for name, df in datasets.items():
        df = df.copy()

        df.columns = (
            df.columns.str.strip()
            .str.lower()
            .str.replace(" ", "_")
        )

        df = df.drop_duplicates()

        for col in df.select_dtypes(include="object").columns:
            df[col] = df[col].str.strip()
            df[col] = df[col].replace("", np.nan)

        if "amfi_code" in df.columns:
            df["amfi_code"] = (
                df["amfi_code"].astype("string")
                .str.replace(r"\\.0$", "", regex=True)
            )

        cleaned[name] = df

        print(name, ":", df.shape)

    nav = cleaned["02_nav_history"].copy()

    date_col = "date" if "date" in nav.columns else "nav_date"

    nav[date_col] = pd.to_datetime(
        nav[date_col], errors="coerce"
    )

    nav["nav"] = pd.to_numeric(
        nav["nav"], errors="coerce"
    )

    nav = nav.dropna(subset=["amfi_code", date_col])
    nav = nav.sort_values(["amfi_code", date_col])

    nav = nav.drop_duplicates(
        subset=["amfi_code", date_col],
        keep="last"
    )

    nav.loc[nav["nav"] <= 0, "nav"] = np.nan

    parts = []

    for code, group in nav.groupby("amfi_code"):
        group = group.set_index(date_col).sort_index()

        full_dates = pd.date_range(
            group.index.min(),
            group.index.max(),
            freq="D"
        )

        group["is_observed_nav"] = group["nav"].notna()

        group = group.reindex(full_dates)
        group["amfi_code"] = code

        group["is_observed_nav"] = (
            group["is_observed_nav"].eq(True)
        )

        group["nav"] = group["nav"].ffill()
        group = group.dropna(subset=["nav"])

        group.index.name = date_col

        group["daily_return"] = group["nav"].pct_change()

        parts.append(group.reset_index())

    nav = pd.concat(parts, ignore_index=True)

    cleaned["02_nav_history"] = nav

    print("Cleaned NAV records:", len(nav))

    transactions = cleaned["08_investor_transactions"].copy()

    if "transaction_type" in transactions.columns:
        transactions["transaction_type"] = (
            transactions["transaction_type"]
            .astype("string")
            .str.strip()
            .str.lower()
            .str.replace(" ", "")
            .str.replace("-", "")
            .replace({
                "sip": "SIP",
                "lumpsum": "Lumpsum",
                "redemption": "Redemption"
            })
        )

    for col in transactions.columns:
        if "date" in col:
            transactions[col] = pd.to_datetime(
                transactions[col], errors="coerce"
            )

    amount_col = next(
        (c for c in ["amount", "amount_inr", "transaction_amount"]
         if c in transactions.columns),
        None
    )

    if amount_col:
        transactions[amount_col] = pd.to_numeric(
            transactions[amount_col], errors="coerce"
        )

        transactions = transactions[
            transactions[amount_col] > 0
        ]
    else:
        print("Review transaction amount column manually")

    if "kyc_status" in transactions.columns:
        print("KYC status values:")
        print(transactions["kyc_status"].value_counts(dropna=False))

    cleaned["08_investor_transactions"] = transactions

    performance = cleaned["07_scheme_performance"].copy()

    for col in performance.columns:
        if any(x in col for x in [
            "return", "sharpe", "beta",
            "alpha", "expense_ratio", "cagr"
        ]):
            performance[col] = pd.to_numeric(
                performance[col], errors="coerce"
            )

    if "sharpe_ratio" in performance.columns:
        performance["negative_sharpe_flag"] = (
            performance["sharpe_ratio"] < 0
        )

    if "expense_ratio" in performance.columns:
        print("Expense ratio statistics:")
        print(performance["expense_ratio"].describe())

    cleaned["07_scheme_performance"] = performance

    file_names = {
        "01_fund_master": "clean_fund_master",
        "02_nav_history": "clean_nav_history",
        "03_aum_by_fund_house": "clean_aum",
        "04_monthly_sip_inflows": "clean_sip",
        "05_category_inflows": "clean_category_inflows",
        "06_industry_folio_count": "clean_folios",
        "07_scheme_performance": "clean_performance",
        "08_investor_transactions": "clean_transactions",
        "09_portfolio_holdings": "clean_holdings",
        "10_benchmark_indices": "clean_benchmark"
    }



    for name, df in cleaned.items():

        output = PROCESSED / (file_names[name] + ".csv")

        df.to_csv(output, index=False)

        print("Saved:", output.name)

    summary = []

    for name, df in cleaned.items():
        summary.append({
            "Dataset": name,
            "Original Rows": len(datasets[name]),
            "Processed Rows": len(df),
            "Remaining Missing Values": df.isna().sum().sum(),
            "Duplicates": df.duplicated().sum()
        })

    report = pd.DataFrame(summary)

    report.to_csv(
        REPORTS / "data_cleaning_summary.csv",
        index=False
    )

    print(report.to_string(index=False))

    loader.PROJECT = PROJECT

    db_path = DB / "bluestock_mf.db"
    temp_db = DB / "bluestock_mf_temp.db"

    if temp_db.exists():
        temp_db.unlink()

    try:
        loader.build_database(temp_db)

        with sqlite3.connect(str(temp_db)) as conn:

            tables = conn.execute("""
                SELECT name FROM sqlite_master
                WHERE type = 'table'
                AND name NOT LIKE 'sqlite_%'
            """).fetchall()

            total = sum(
                conn.execute(
                    f'SELECT COUNT(*) FROM "{table}"'
                ).fetchone()[0]
                for (table,) in tables
            )

            if len(tables) != 10:
                raise ValueError("Expected 10 database tables")

        temp_db.replace(db_path)

        print("Total tables:", len(tables))
        print("Total records:", total)
        print("ETL PIPELINE COMPLETED SUCCESSFULLY")

    finally:
        if temp_db.exists():
            temp_db.unlink()


if __name__ == "__main__":

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--project",
        type=Path,
        default=Path(__file__).resolve().parents[1]
    )

    args = parser.parse_args()

    try:
        run_etl(args.project)

    except Exception as e:
        print("ETL FAILED:", e, file=sys.stderr)
        sys.exit(1)
