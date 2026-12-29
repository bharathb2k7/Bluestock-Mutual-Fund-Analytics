import pandas as pd
from pathlib import Path

def recommend_funds(metrics, profile, top_n=5):

    profile = profile.strip().lower()

    rules = {
        "conservative": {
            "category": "Debt",
            "weights": [0.15, 0.25, 0.35, 0.25]
        },
        "moderate": {
            "category": None,
            "weights": [0.30, 0.35, 0.20, 0.15]
        },
        "aggressive": {
            "category": "Equity",
            "weights": [0.50, 0.30, 0.10, 0.10]
        }
    }

    if profile not in rules:
        raise ValueError("Invalid risk profile")

    if top_n < 1:
        raise ValueError("top_n must be positive")

    rule = rules[profile]

    candidates = metrics.copy()

    if rule["category"] is not None:
        candidates = candidates[
            candidates["category"] == rule["category"]
        ].copy()

    required = [
        "cagr_pct",
        "sharpe_ratio",
        "volatility_pct",
        "expense_ratio_pct"
    ]

    candidates = candidates.dropna(
        subset=required
    ).copy()

    if candidates.empty:
        return candidates

    def scale(series):
        span = series.max() - series.min()

        if span == 0:
            return pd.Series(
                0.5, index=series.index
            )

        return (series - series.min()) / span

    w = rule["weights"]

    candidates["recommendation_score"] = 100 * (
        w[0] * scale(candidates["cagr_pct"])
        + w[1] * scale(candidates["sharpe_ratio"])
        + w[2] * (1 - scale(candidates["volatility_pct"]))
        + w[3] * (1 - scale(candidates["expense_ratio_pct"]))
    )

    candidates["investor_profile"] = profile

    return candidates.sort_values(
        ["recommendation_score", "amfi_code"],
        ascending=[False, True]
    ).head(top_n)


# RISK_GRADE_EXTENSION

def recommend_by_risk_grade(data, risk_appetite):

    profile = risk_appetite.strip().lower()

    if profile not in ["low", "moderate", "high"]:
        raise ValueError("Choose Low, Moderate or High")

    selected = data[
        data["risk_grade"].str.lower() == profile
    ]

    return selected.sort_values(
        ["sharpe_ratio", "amfi_code"],
        ascending=[False, True]
    ).head(3)[[
        "amfi_code",
        "scheme_name",
        "risk_grade",
        "sharpe_ratio"
    ]]


if __name__ == "__main__":

    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--risk",
        choices=["Low", "Moderate", "High"]
    )

    args = parser.parse_args()

    project = Path(__file__).resolve().parents[1]

    data = pd.read_csv(
        project / "data/processed/clean_performance.csv"
    )

    profiles = (
        [args.risk] if args.risk
        else ["Low", "Moderate", "High"]
    )

    results = pd.concat([
        recommend_by_risk_grade(data, profile)
        for profile in profiles
    ], ignore_index=True)

    print(results.to_string(index=False))

    if args.risk is None:
        results.to_csv(
            project / "reports/risk_grade_recommendations.csv",
            index=False
        )

    print("Risk-grade recommendation completed")
