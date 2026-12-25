"""
Oswego church supper outbreak (1940): a classic foodborne outbreak investigation.

Steps
1. Describe the outbreak: overall and group-specific attack rates
2. Draw the epidemic curve and estimate the incubation period
3. Compare food-specific attack rates (risk ratios, 95% CIs, Fisher's exact test)
   to identify the likely vehicle

Data: data/oswego.csv (75 interviewed supper attendees), exported from the R package
epitools, which reproduces the CDC teaching case "Oswego: An Outbreak of
Gastrointestinal Illness Following a Church Supper".

Run:  python analysis.py
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker
import matplotlib.dates
import numpy as np
import pandas as pd
from scipy import stats

HERE = Path(__file__).resolve().parent
FIG = HERE / "figures"
OUT = HERE / "output"
FIG.mkdir(exist_ok=True)
OUT.mkdir(exist_ok=True)

FOODS = [
    "baked.ham", "spinach", "mashed.potato", "cabbage.salad", "jello", "rolls",
    "brown.bread", "milk", "coffee", "water", "cakes", "vanilla.ice.cream",
    "chocolate.ice.cream", "fruit.salad",
]


# ---------------------------------------------------------------------------
# 1. Load and clean
# ---------------------------------------------------------------------------
def to_datetime(date_col: pd.Series, time_col: pd.Series) -> pd.Series:
    """Combine 'M/D' and 'H:MM AM' strings into timestamps in April 1940."""
    text = "1940/" + date_col + " " + time_col
    return pd.to_datetime(text, format="%Y/%m/%d %I:%M %p", errors="coerce")


df = pd.read_csv(HERE / "data" / "oswego.csv")
df["ill"] = (df["ill"] == "Y").astype(int)
for food in FOODS:
    df[food] = (df[food] == "Y").astype(int)

df["onset"] = to_datetime(df["onset.date"], df["onset.time"])
# The supper was held on the evening of 18 April 1940
df["meal"] = to_datetime(pd.Series("4/18", index=df.index), df["meal.time"])
df["incubation_h"] = (df["onset"] - df["meal"]).dt.total_seconds() / 3600

df["age_group"] = pd.cut(df["age"], bins=[0, 19, 39, 59, 120],
                         labels=["<20", "20-39", "40-59", "60+"])

# ---------------------------------------------------------------------------
# 2. Descriptive epidemiology
# ---------------------------------------------------------------------------
n, cases = len(df), df["ill"].sum()
print(f"Attendees interviewed: {n}; ill: {cases}; overall attack rate: {cases / n:.1%}\n")


def attack_rates_by(col: str) -> pd.DataFrame:
    g = df.groupby(col, observed=True)["ill"].agg(ill="sum", total="count")
    g["attack_rate"] = (g["ill"] / g["total"]).round(3)
    return g


print("Attack rate by sex\n", attack_rates_by("sex"), "\n")
print("Attack rate by age group\n", attack_rates_by("age_group"), "\n")

# Epidemic curve: cases by hour of onset
ill = df[df["ill"] == 1].copy()
ill["onset_hour"] = ill["onset"].dt.floor("h")
hours = pd.date_range(ill["onset_hour"].min() - pd.Timedelta(hours=2),
                      ill["onset_hour"].max() + pd.Timedelta(hours=1), freq="h")
curve = ill["onset_hour"].value_counts().reindex(hours, fill_value=0)

fig, ax = plt.subplots(figsize=(8, 4))
ax.bar(curve.index, curve.values, width=1 / 24, align="edge", color="#2b6cb0",
       edgecolor="white")
supper = pd.Timestamp("1940-04-18 18:30")
ax.axvline(supper, color="#c53030", linestyle="--")
ax.text(supper, curve.max() * 0.95, "  supper: most ate\n  6:30 to 10 PM", color="#c53030",
        va="top", fontsize=9)
ax.set_title("Epidemic curve: onset of illness by hour")
ax.set_xlabel("Hour of onset (18-19 April 1940)")
ax.set_ylabel("Number of cases")
ax.xaxis.set_major_formatter(matplotlib.dates.DateFormatter("%d Apr\n%H:%M"))
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
fig.savefig(FIG / "epi_curve.png", dpi=150)
plt.close(fig)

inc = df.loc[df["ill"] == 1, "incubation_h"].dropna()
early = df[(df["ill"] == 1) & (df["onset"] < supper)]
print(f"Cases with onset before the evening supper: {len(early)} "
      f"(meal times reported: {early['meal.time'].tolist()})")
print(f"Cases with no onset time recorded: {int(df.loc[df['ill'] == 1, 'onset'].isna().sum())}\n")

print(f"Incubation period (n = {len(inc)} cases with known meal time): "
      f"median {inc.median():.1f} h, range {inc.min():.1f} to {inc.max():.1f} h\n")

fig, ax = plt.subplots(figsize=(6, 3.5))
ax.hist(inc, bins=np.arange(0, inc.max() + 1, 1), color="#2b6cb0", edgecolor="white")
ax.axvline(inc.median(), color="#c53030", linestyle="--",
           label=f"median {inc.median():.1f} h")
ax.set_xlabel("Hours from meal to onset")
ax.set_ylabel("Number of cases")
ax.set_title("Incubation period")
ax.legend(frameon=False)
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
fig.savefig(FIG / "incubation.png", dpi=150)
plt.close(fig)


# ---------------------------------------------------------------------------
# 3. Food-specific attack rates and risk ratios
# ---------------------------------------------------------------------------
def risk_ratio(a: int, b: int, c: int, d: int, z: float = 1.96):
    """
    Risk ratio with a Wald 95% CI on the log scale.

    a = exposed & ill, b = exposed & well, c = unexposed & ill, d = unexposed & well.
    Adds 0.5 to every cell when any cell is zero (Haldane correction).
    """
    if 0 in (a, b, c, d):
        a, b, c, d = (x + 0.5 for x in (a, b, c, d))
    rr = (a / (a + b)) / (c / (c + d))
    se = np.sqrt(1 / a - 1 / (a + b) + 1 / c - 1 / (c + d))
    return rr, np.exp(np.log(rr) - z * se), np.exp(np.log(rr) + z * se)


rows = []
for food in FOODS:
    a = int(((df[food] == 1) & (df["ill"] == 1)).sum())
    b = int(((df[food] == 1) & (df["ill"] == 0)).sum())
    c = int(((df[food] == 0) & (df["ill"] == 1)).sum())
    d = int(((df[food] == 0) & (df["ill"] == 0)).sum())
    rr, lo, hi = risk_ratio(a, b, c, d)
    _, p = stats.fisher_exact([[a, b], [c, d]])
    rows.append({
        "food": food.replace(".", " "),
        "ate_ill": a, "ate_total": a + b, "ate_AR": a / (a + b),
        "not_ill": c, "not_total": c + d, "not_AR": c / (c + d),
        "RR": rr, "RR_low": lo, "RR_high": hi, "fisher_p": p,
        "pct_cases_exposed": a / (a + c),
    })

foods = pd.DataFrame(rows).sort_values("RR", ascending=False).reset_index(drop=True)
foods.round(3).to_csv(OUT / "food_attack_rates.csv", index=False)

pd.set_option("display.width", 140)
print("Food-specific attack rates (sorted by risk ratio)")
print(foods[["food", "ate_ill", "ate_total", "ate_AR", "not_ill", "not_total", "not_AR",
             "RR", "RR_low", "RR_high", "fisher_p", "pct_cases_exposed"]].round(3)
      .to_string(index=False), "\n")

fig, ax = plt.subplots(figsize=(7, 5))
plot = foods.iloc[::-1]
colors = ["#c53030" if (lo > 1) else "#2b6cb0" for lo in plot["RR_low"]]
ax.errorbar(plot["RR"], plot["food"],
            xerr=[plot["RR"] - plot["RR_low"], plot["RR_high"] - plot["RR"]],
            fmt="none", ecolor="grey", capsize=3)
ax.scatter(plot["RR"], plot["food"], color=colors, zorder=3)
ax.axvline(1, color="grey", linestyle="--")
ax.set_xscale("log")
ax.xaxis.set_major_formatter(matplotlib.ticker.FormatStrFormatter("%g"))
ax.set_xticks([0.25, 0.5, 1, 2, 5, 10, 20])
ax.set_xlabel("Risk ratio for illness, ate vs did not eat (log scale, 95% CI)")
ax.set_title("Food-specific risk ratios")
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
fig.savefig(FIG / "food_risk_ratios.png", dpi=150)
plt.close(fig)

top = foods.iloc[0]
print(f"Most likely vehicle: {top['food']} "
      f"(attack rate {top['ate_AR']:.0%} in those who ate it vs {top['not_AR']:.0%} in those "
      f"who did not; RR {top['RR']:.1f}, 95% CI {top['RR_low']:.1f} to {top['RR_high']:.1f}; "
      f"{top['pct_cases_exposed']:.0%} of cases ate it).")
