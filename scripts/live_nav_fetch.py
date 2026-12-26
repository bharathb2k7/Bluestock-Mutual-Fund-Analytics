
import requests
import pandas as pd
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[1]
RAW = PROJECT / "data/raw"

SCHEMES = [
    125497, 119551, 120503,
    118632, 119092, 120841
]

def fetch_nav(code):

    url = f"https://api.mfapi.in/mf/{code}"

    response = requests.get(url, timeout=60)
    response.raise_for_status()

    payload = response.json()

    df = pd.DataFrame(payload["data"])

    df["date"] = pd.to_datetime(
        df["date"], format="%d-%m-%Y"
    )

    df["nav"] = pd.to_numeric(
        df["nav"], errors="coerce"
    )

    df["amfi_code"] = code

    df = df.dropna(subset=["date", "nav"])
    df = df[df["nav"] > 0]

    df = df.drop_duplicates(
        ["amfi_code", "date"]
    ).sort_values("date")

    if df.empty:
        raise ValueError("No valid NAV records")

    df.to_csv(
        RAW / f"live_nav_{code}.csv",
        index=False
    )

    return df


def main():

    RAW.mkdir(parents=True, exist_ok=True)

    results = {}
    failed = []

    for code in SCHEMES:

        try:
            df = fetch_nav(code)
            results[code] = df

            print(f"PASS: {code} - {len(df)} records")

        except Exception as e:

            failed.append(code)
            print(f"FAIL: {code} - {e}")

    if all(code in results for code in SCHEMES[1:]):

        combined = pd.concat(
            [results[code] for code in SCHEMES[1:]],
            ignore_index=True
        )

        combined.to_csv(
            RAW / "live_nav_5_schemes.csv",
            index=False
        )

        print("Combined five-scheme CSV saved")

    print("Successful:", len(results))
    print("Failed:", len(failed))

    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
