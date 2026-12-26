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



if __name__ == "__main__":

    project = Path(__file__).resolve().parents[1]

    metrics = pd.read_csv(
        project / "reports/fund_performance_metrics.csv"
    )

    results = pd.concat([
        recommend_funds(metrics, profile, 5)

        for profile in [
            "conservative",
            "moderate",
            "aggressive"
        ]
    ], ignore_index=True)

    results.to_csv(
        project / "reports/fund_recommendations.csv",
        index=False
    )

    print("Recommendations generated:", len(results))
