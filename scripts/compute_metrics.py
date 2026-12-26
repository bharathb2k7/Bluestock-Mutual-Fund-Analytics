"""Bluestock Mutual Fund Performance Analytics."""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")




import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path

PROJECT = Path(
    Path(__file__).resolve().parents[1]
)

DATA = PROJECT / "data/processed"
REPORTS = PROJECT / "reports"
CHARTS = REPORTS / "performance_charts"

REPORTS.mkdir(parents=True, exist_ok=True)
CHARTS.mkdir(parents=True, exist_ok=True)

TRADING_DAYS = 252
RISK_FREE_RATE = 0.06

sns.set_theme(style="whitegrid")

def save_chart(name):
    plt.tight_layout()
    plt.savefig(CHARTS / name, dpi=200, bbox_inches="tight")
    plt.show()
    plt.close()

print("Environment ready")

fund = pd.read_csv(DATA / "clean_fund_master.csv")
nav = pd.read_csv(DATA / "clean_nav_history.csv")
benchmark = pd.read_csv(DATA / "clean_benchmark.csv")
reported = pd.read_csv(DATA / "clean_performance.csv")

nav["date"] = pd.to_datetime(nav["date"])
benchmark["date"] = pd.to_datetime(benchmark["date"])

print("Fund master:", fund.shape)
print("NAV history:", nav.shape)
print("Benchmark:", benchmark.shape)
print("Reported performance:", reported.shape)

observed = (
    nav["is_observed_nav"].astype(str)
    .str.lower().isin(["1", "1.0", "true"])
)

nav = nav.loc[observed].copy()
nav["nav"] = pd.to_numeric(nav["nav"], errors="coerce")

nav = nav.dropna(subset=["nav"])
nav = nav[nav["nav"] > 0]

nav = (
    nav.sort_values(["amfi_code", "date"])
    .drop_duplicates(["amfi_code", "date"])
)

nav["daily_return"] = (
    nav.groupby("amfi_code")["nav"]
    .pct_change(fill_method=None)
)

print("Observed NAV records:", len(nav))
print("Unique schemes:", nav["amfi_code"].nunique())

print(nav.head())

records = []

for scheme, group in nav.groupby("amfi_code"):

    group = group.sort_values("date")
    returns = group["daily_return"].dropna()

    if len(returns) < 2:
        continue

    years = (
        group["date"].iloc[-1] -
        group["date"].iloc[0]
    ).days / 365.25

    if years <= 0:
        continue

    cagr = (
        group["nav"].iloc[-1] /
        group["nav"].iloc[0]
    ) ** (1 / years) - 1

    annual_return = returns.mean() * TRADING_DAYS

    volatility = (
        returns.std(ddof=1) * np.sqrt(TRADING_DAYS)
    )

    records.append({
        "amfi_code": scheme,
        "observations": len(returns),
        "start_date": group["date"].iloc[0],
        "end_date": group["date"].iloc[-1],
        "cagr_pct": cagr * 100,
        "annualized_return_pct": annual_return * 100,
        "volatility_pct": volatility * 100
    })

metrics = pd.DataFrame(records)

print(metrics.head())

risk_records = []

daily_rf = RISK_FREE_RATE / TRADING_DAYS

for scheme, group in nav.groupby("amfi_code"):

    r = group["daily_return"].dropna()

    if len(r) < 2:
        continue

    excess = r - daily_rf

    sharpe = (
        excess.mean() / r.std(ddof=1)
        * np.sqrt(TRADING_DAYS)
        if r.std(ddof=1) > 0 else np.nan
    )

    downside = np.minimum(excess, 0)

    downside_deviation = np.sqrt(
        np.mean(downside ** 2)
    )

    sortino = (
        excess.mean() / downside_deviation
        * np.sqrt(TRADING_DAYS)
        if downside_deviation > 0 else np.nan
    )

    risk_records.append({
        "amfi_code": scheme,
        "sharpe_ratio": sharpe,
        "sortino_ratio": sortino
    })

metrics = metrics.merge(
    pd.DataFrame(risk_records),
    on="amfi_code",
    how="left"
)

print(metrics.head())

loss_records = []

for scheme, group in nav.groupby("amfi_code"):

    group = group.sort_values("date")

    values = group["nav"]
    returns = group["daily_return"].dropna()

    drawdown = values / values.cummax() - 1

    var_95 = (
        max(0, -returns.quantile(0.05))
        if len(returns) >= 20 else np.nan
    )

    loss_records.append({
        "amfi_code": scheme,
        "max_drawdown_pct": drawdown.min() * 100,
        "var_95_daily_pct": var_95 * 100
    })

metrics = metrics.merge(
    pd.DataFrame(loss_records),
    on="amfi_code",
    how="left"
)

print(metrics.head())

def normalize_name(value):
    return " ".join(str(value).lower().split())

benchmark["benchmark_key"] = (
    benchmark["index_name"].map(normalize_name)
)

benchmark["close_value"] = pd.to_numeric(
    benchmark["close_value"], errors="coerce"
)

benchmark = benchmark.dropna(subset=["close_value"])
benchmark = benchmark[benchmark["close_value"] > 0]

benchmark = (
    benchmark.sort_values(["benchmark_key", "date"])
    .drop_duplicates(["benchmark_key", "date"])
)

print("Available benchmark indices:")
print(benchmark["index_name"].unique())

print("Fund benchmark names:")
print(fund["benchmark"].unique())

benchmark_map = {
    "NIFTY 100 TRI": "NIFTY100",
    "NIFTY 50 TRI": "NIFTY50",
    "NIFTY 500 TRI": "NIFTY500",
    "NIFTY Midcap 150 TRI": "NIFTY_MIDCAP150",
    "BSE 250 SmallCap TRI": "BSE_SMALLCAP",
    "CRISIL Liquid Fund AI Index": "CRISIL_LIQUID",
    "CRISIL Dynamic Gilt Index": "CRISIL_GILT",
    "NIFTY Midcap 50 TRI": "NIFTY_MIDCAP150",
    "NIFTY Large Midcap 250 TRI": "NIFTY500",
    "CRISIL Short Term Bond Index": "CRISIL_LIQUID"
}

proxy_names = {
    "NIFTY Midcap 50 TRI",
    "NIFTY Large Midcap 250 TRI",
    "CRISIL Short Term Bond Index"
}

benchmark_records = []

for _, row in fund.iterrows():

    scheme = row["amfi_code"]
    original = row["benchmark"]
    mapped = benchmark_map.get(original)

    f = nav.loc[
        nav["amfi_code"] == scheme,
        ["date", "nav"]
    ]

    b = benchmark.loc[
        benchmark["index_name"] == mapped,
        ["date", "close_value"]
    ]

    aligned = (
        f.merge(b, on="date", how="inner")
        .sort_values("date")
    )

    aligned["fund_return"] = (
        aligned["nav"].pct_change(fill_method=None)
    )

    aligned["market_return"] = (
        aligned["close_value"].pct_change(fill_method=None)
    )

    aligned = aligned.dropna()

    alpha = np.nan
    beta = np.nan

    if len(aligned) >= 30:

        fr = aligned["fund_return"]
        mr = aligned["market_return"]

        variance = mr.var(ddof=1)

        if variance > 0:

            beta = fr.cov(mr) / variance

            alpha = (
                (fr.mean() - daily_rf)
                - beta * (mr.mean() - daily_rf)
            ) * TRADING_DAYS * 100

    if original in proxy_names:
        quality = "Proxy"
    elif original == "BSE 250 SmallCap TRI":
        quality = "Approximate"
    else:
        quality = "Corresponding - unverified"

    benchmark_records.append({
        "amfi_code": scheme,
        "mapped_benchmark": mapped,
        "benchmark_mapping_quality": quality,
        "alpha_annual_pct": alpha,
        "beta": beta,
        "benchmark_observations": len(aligned)
    })

# Remove previous calculations if present
metrics = metrics.drop(
    columns=[
        "alpha_annual_pct",
        "beta",
        "benchmark_observations",
        "mapped_benchmark",
        "benchmark_mapping_quality"
    ],
    errors="ignore"
)

metrics = metrics.merge(
    pd.DataFrame(benchmark_records),
    on="amfi_code",
    how="left"
)

# Save benchmark mapping documentation
mapping_report = pd.DataFrame(benchmark_records)

mapping_report.to_csv(
    REPORTS / "benchmark_mapping_report.csv",
    index=False
)

print("Alpha calculated:",
      metrics["alpha_annual_pct"].notna().sum())

print("Beta calculated:",
      metrics["beta"].notna().sum())

print("\nBenchmark mapping quality:")

print(
    metrics["benchmark_mapping_quality"]
    .value_counts()
)

print(mapping_report.head(10))

metrics = metrics.merge(
    fund[[
        "amfi_code",
        "scheme_name",
        "fund_house",
        "category",
        "benchmark",
        "expense_ratio_pct"
    ]],
    on="amfi_code",
    how="left",
    validate="one_to_one"
)

metrics["sharpe_rank"] = metrics["sharpe_ratio"].rank(
    ascending=False,
    method="min"
)

metrics = metrics.sort_values(
    "sharpe_rank",
    na_position="last"
)

metrics.to_csv(
    REPORTS / "fund_performance_metrics.csv",
    index=False
)

print(metrics.head(10))

top = metrics.dropna(
    subset=["sharpe_ratio"]
).nlargest(10, "sharpe_ratio")

plt.figure(figsize=(12, 7))

sns.barplot(
    data=top,
    x="sharpe_ratio",
    y="scheme_name",
    color="steelblue"
)

plt.title("Top 10 Schemes by Sharpe Ratio")
plt.xlabel("Sharpe Ratio")
plt.ylabel("Scheme")

save_chart("01_top_sharpe_ratio.png")

plt.figure(figsize=(11, 7))

sns.scatterplot(
    data=metrics,
    x="volatility_pct",
    y="cagr_pct",
    hue="category",
    s=100
)

plt.title("Risk versus CAGR")
plt.xlabel("Annualized Volatility (%)")
plt.ylabel("CAGR (%)")

save_chart("02_risk_return.png")

top = metrics.nlargest(10, "cagr_pct")

plt.figure(figsize=(12, 7))

sns.barplot(
    data=top,
    x="cagr_pct",
    y="scheme_name",
    color="seagreen"
)

plt.title("Top 10 Schemes by CAGR")
plt.xlabel("CAGR (%)")
plt.ylabel("Scheme")

save_chart("03_top_cagr.png")

worst = metrics.nsmallest(10, "max_drawdown_pct")

plt.figure(figsize=(12, 7))

sns.barplot(
    data=worst,
    x="max_drawdown_pct",
    y="scheme_name",
    color="indianred"
)

plt.title("10 Schemes with Largest Maximum Drawdown")
plt.xlabel("Maximum Drawdown (%)")
plt.ylabel("Scheme")

save_chart("04_maximum_drawdown.png")

top = metrics.nlargest(10, "var_95_daily_pct")

plt.figure(figsize=(12, 7))

sns.barplot(
    data=top,
    x="var_95_daily_pct",
    y="scheme_name",
    color="darkorange"
)

plt.title("Top 10 Schemes by Historical Daily VaR")
plt.xlabel("95% Daily VaR – Loss Magnitude (%)")
plt.ylabel("Scheme")

save_chart("05_value_at_risk.png")

category_summary = metrics.groupby("category").agg(
    scheme_count=("amfi_code", "count"),
    average_cagr_pct=("cagr_pct", "mean"),
    average_volatility_pct=("volatility_pct", "mean"),
    average_sharpe=("sharpe_ratio", "mean"),
    average_sortino=("sortino_ratio", "mean"),
    average_drawdown_pct=("max_drawdown_pct", "mean")
).reset_index()

category_summary.to_csv(
    REPORTS / "category_performance_summary.csv",
    index=False
)

print(category_summary)

plt.figure(figsize=(10, 6))

sns.barplot(
    data=category_summary,
    x="average_sharpe",
    y="category",
    color="teal"
)

plt.title("Average Sharpe Ratio by Category")

save_chart("06_category_performance.png")

comparison = metrics[[
    "amfi_code",
    "scheme_name",
    "sharpe_ratio",
    "beta",
    "max_drawdown_pct"
]].merge(
    reported[[
        "amfi_code",
        "sharpe_ratio",
        "beta",
        "max_drawdown_pct"
    ]],
    on="amfi_code",
    suffixes=("_computed", "_reported")
)

comparison["sharpe_difference"] = (
    comparison["sharpe_ratio_computed"]
    - comparison["sharpe_ratio_reported"]
)

comparison["beta_difference"] = (
    comparison["beta_computed"]
    - comparison["beta_reported"]
)

comparison.to_csv(
    REPORTS / "performance_metrics_comparison.csv",
    index=False
)

print(comparison.head(10))

print(
    "Differences may reflect calculation periods, "
    "benchmark definitions and risk-free rate assumptions."
)

insights = [
    f"Total schemes analyzed: {len(metrics)}",
    f"Average CAGR: {metrics['cagr_pct'].mean():.2f}%",
    f"Average volatility: {metrics['volatility_pct'].mean():.2f}%",
    f"Average Sharpe ratio: {metrics['sharpe_ratio'].mean():.2f}",
    f"Negative Sharpe schemes: {(metrics['sharpe_ratio'] < 0).sum()}",
    f"Valid Beta calculations: {metrics['beta'].notna().sum()}"
]

for column, label, ascending in [
    ("cagr_pct", "Highest CAGR", False),
    ("sharpe_ratio", "Highest Sharpe ratio", False),
    ("max_drawdown_pct", "Largest drawdown", True),
    ("var_95_daily_pct", "Highest daily VaR", False)
]:

    valid = metrics.dropna(subset=[column])

    if not valid.empty:

        row = valid.sort_values(
            column, ascending=ascending
        ).iloc[0]

        insights.append(
            f"{label}: {row['scheme_name']} "
            f"({row[column]:.2f})"
        )

report = "# Day 4 – Performance Analytics Insights\\n\\n"

report += "\\n".join(
    f"{i}. {item}"
    for i, item in enumerate(insights, 1)
)

# Convert escaped newlines to actual newlines
report = report.replace(chr(92) + "n", chr(10))

(REPORTS / "performance_insights.md").write_text(
    report, encoding="utf-8"
)

print(report)