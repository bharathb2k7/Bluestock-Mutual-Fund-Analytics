
import sqlite3
import pandas as pd
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[1]

TABLES = {
    "dim_fund": "clean_fund_master.csv",
    "fact_nav": "clean_nav_history.csv",
    "fact_aum": "clean_aum.csv",
    "fact_sip": "clean_sip.csv",
    "fact_category_inflows": "clean_category_inflows.csv",
    "fact_folios": "clean_folios.csv",
    "fact_performance": "clean_performance.csv",
    "fact_transactions": "clean_transactions.csv",
    "fact_holdings": "clean_holdings.csv",
    "fact_benchmark": "clean_benchmark.csv"
}

def build_database(db_path):

    conn = sqlite3.connect(str(db_path))

    try:
        conn.execute("PRAGMA foreign_keys = ON")

        schema = (PROJECT / "sql/schema.sql").read_text()
        conn.executescript(schema)

        conn.execute("BEGIN")

        for table, filename in TABLES.items():

            df = pd.read_csv(
                PROJECT / "data/processed" / filename
            )

            columns = list(df.columns)

            names = ", ".join(
                '"' + c.replace('"', '""') + '"'
                for c in columns
            )

            placeholders = ", ".join(
                ["?"] * len(columns)
            )

            rows = df.astype(object).where(
                pd.notna(df), None
            )

            conn.executemany(
                f'INSERT INTO "{table}" ({names}) '
                f'VALUES ({placeholders})',
                rows.itertuples(index=False, name=None)
            )

            count = conn.execute(
                f'SELECT COUNT(*) FROM "{table}"'
            ).fetchone()[0]

            assert count == len(df)

            print("PASS:", table, "| Rows:", count)

        assert not conn.execute(
            "PRAGMA foreign_key_check"
        ).fetchall()

        assert conn.execute(
            "PRAGMA integrity_check"
        ).fetchone()[0] == "ok"

        conn.commit()

        print("DATABASE BUILD SUCCESSFUL")

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()
