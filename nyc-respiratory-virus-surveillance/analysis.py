"""
NYC respiratory virus surveillance: COVID-19, influenza and RSV, 2023 to 2026.

Uses the NYC Department of Health and Mental Hygiene (DOHMH) Respiratory Illness Data
(https://github.com/nychealth/respiratory-illness-data), a weekly public surveillance
feed. Copies of the files used are in data/.

Questions
1. How do the timing and size of COVID-19, influenza and RSV activity compare across
   respiratory seasons, measured by the share of emergency department (ED) visits?
2. Where does the current (2026-27) season stand compared with the same point in
   earlier seasons?
3. How many laboratory-reported cases did each season bring, and who carries the
   burden this season? Case rates by borough, the age distribution of cases and the
   influenza subtypes circulating (breakdowns are published for the current season only).

Run:  python analysis.py
"""
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from scipy import stats

HERE = Path(__file__).resolve().parent
DATA, FIG, OUT = HERE / "data", HERE / "figures", HERE / "output"
FIG.mkdir(exist_ok=True)
OUT.mkdir(exist_ok=True)

VIRUSES = ["Influenza", "COVID-19", "RSV"]
COLORS = {"Influenza": "#1f77b4", "COVID-19": "#d62728", "RSV": "#2ca02c"}

# 2020 Census population by borough (NYC Department of City Planning)
BOROUGH_POP = {
    "Bronx": 1_472_654,
    "Brooklyn": 2_736_074,
    "Manhattan": 1_694_251,
    "Queens": 2_405_464,
    "Staten Island": 495_747,
}

log_lines = []


def log(*args):
    line = " ".join(str(a) for a in args)
    print(line)
    log_lines.append(line)


def season_of(d):
    """Respiratory season label. DOHMH displays seasons from early September."""
    start = d.year if d.month >= 9 else d.year - 1
    return f"{start}-{str(start + 1)[-2:]}"


def season_week(d):
    """Weeks since the first Saturday on or after 1 September of the season."""
    start = d.year if d.month >= 9 else d.year - 1
    sept1 = pd.Timestamp(start, 9, 1)
    first_sat = sept1 + pd.Timedelta(days=(5 - sept1.weekday()) % 7)
    return (d - first_sat).days // 7


# ---------------------------------------------------------------------------
# Load data
# ---------------------------------------------------------------------------
ed = pd.concat(
    [pd.read_csv(DATA / "historical_ED_data.csv"), pd.read_csv(DATA / "emergencyDeptData.csv")],
    ignore_index=True,
)
ed["date"] = pd.to_datetime(ed["date"])
ed = ed.drop_duplicates(["date", "metric", "submetric"], keep="last")

cases = pd.read_csv(DATA / "caseData.csv")
cases["date"] = pd.to_datetime(cases["date"])
cases["value"] = pd.to_numeric(cases["value"], errors="coerce")

ed_visits = (
    ed[ed["metric"].isin([f"{v} visits" for v in VIRUSES]) & (ed["submetric"] == "Overall")]
    .assign(virus=lambda d: d["metric"].str.replace(" visits", "", regex=False))
    .pivot(index="date", columns="virus", values="value")[VIRUSES]
    .sort_index()
)
ed_visits = ed_visits.asfreq("7D")  # missing weeks become gaps in the plots
ed_visits["season"] = [season_of(d) for d in ed_visits.index]
ed_visits["season_week"] = [season_week(d) for d in ed_visits.index]

latest = ed_visits.index.max()
missing = ed_visits[VIRUSES].isna().all(axis=1)
log("NYC respiratory virus surveillance (NYC DOHMH Respiratory Illness Data)")
log(f"ED data: weeks ending {ed_visits.index.min():%d %b %Y} to {latest:%d %b %Y}")
if missing.any():
    log(f"  Note: {int(missing.sum())} week(s) not in the published files: "
        + ", ".join(f"{d:%d %b %Y}" for d in ed_visits.index[missing]))
log(f"  {int((~missing).sum())} weeks with data")

# ---------------------------------------------------------------------------
# 1. Full time series
# ---------------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(11, 4.5))
for v in VIRUSES:
    s = ed_visits[v]
    ax.plot(s.index, s.values, color=COLORS[v], lw=1.8, label=v)
for i, season in enumerate(sorted(ed_visits["season"].unique())):
    start = pd.Timestamp(int(season[:4]), 9, 1)
    if i % 2 == 0:
        ax.axvspan(start, start + pd.DateOffset(years=1), color="0.94", zorder=0)
    ax.text(start + pd.Timedelta(days=15), ax.get_ylim()[1] * 0.97, season,
            va="top", fontsize=9, color="0.35")
ax.set_ylabel("% of all ED visits")
ax.set_title("Weekly emergency department visits for COVID-19, influenza and RSV, NYC")
ax.xaxis.set_major_locator(mdates.MonthLocator(bymonth=[1, 4, 7, 10]))
ax.xaxis.set_major_formatter(mdates.DateFormatter("%b\n%Y"))
ax.legend(frameon=False, loc="upper right", bbox_to_anchor=(1, 0.9))
ax.spines[["top", "right"]].set_visible(False)
fig.text(0.01, 0.01, "Source: NYC DOHMH Respiratory Illness Data (syndromic surveillance, "
         "all 52 NYC EDs). Week ending Saturday.", fontsize=7.5, color="0.4")
fig.tight_layout(rect=(0, 0.03, 1, 1))
fig.savefig(FIG / "ed_visits_timeseries.png", dpi=150)
plt.close(fig)

# ---------------------------------------------------------------------------
# 2. Season summary for complete seasons
# ---------------------------------------------------------------------------
complete = [s for s, g in ed_visits.groupby("season") if g["season_week"].max() >= 50]
rows = []
for season in complete:
    g = ed_visits[ed_visits["season"] == season]
    for v in VIRUSES:
        s = g[v]
        peak_date = s.idxmax()
        half = s >= 0.5 * s.max()
        rows.append({
            "season": season,
            "virus": v,
            "peak_week_ending": peak_date.date(),
            "peak_pct_ed_visits": s.max(),
            "mean_weekly_pct": round(s.mean(), 2),
            "weeks_at_half_peak_or_more": int(half.sum()),
        })
summary = pd.DataFrame(rows)
summary.to_csv(OUT / "season_summary.csv", index=False)
log("\nSeason summary (complete seasons, share of all ED visits):")
log(summary.to_string(index=False))

# Peak ordering within each season
log("\nOrder of peaks within each season:")
for season in complete:
    sub = summary[summary["season"] == season].sort_values("peak_week_ending")
    order = " -> ".join(f"{r.virus} ({pd.Timestamp(r.peak_week_ending):%d %b})"
                        for r in sub.itertuples())
    log(f"  {season}: {order}")

# ---------------------------------------------------------------------------
# 3. Current season against earlier seasons at the same point
# ---------------------------------------------------------------------------
current = season_of(latest)
cw = season_week(latest)
log(f"\nCurrent season {current}, season week {cw} (week ending {latest:%d %b %Y}):")
comp_rows = []
for v in VIRUSES:
    now = ed_visits.loc[latest, v]
    for season in complete:
        g = ed_visits[(ed_visits["season"] == season) & (ed_visits["season_week"] == cw)]
        if len(g):
            comp_rows.append({"virus": v, "season": season, "pct_same_week": g[v].iloc[0],
                              "season_peak": ed_visits[ed_visits["season"] == season][v].max()})
    comp_rows.append({"virus": v, "season": current, "pct_same_week": now, "season_peak": np.nan})
comp = pd.DataFrame(comp_rows)
log("  First week influenza reached 1% of ED visits, by season:")
for season, g in ed_visits.groupby("season"):
    above = g[g["Influenza"] >= 1]
    if len(above):
        log(f"    {season}: week ending {above.index.min():%d %b %Y} (season week "
            f"{int(above['season_week'].min())})")
for v in VIRUSES:
    g = ed_visits[ed_visits["season"] == current][v]
    log(f"  {v} so far this season: highest week {g.max():.2f}% (week ending "
        f"{g.idxmax():%d %b %Y}); latest week {g.iloc[-1]:.2f}%")
comp.to_csv(OUT / "current_vs_prior_same_week.csv", index=False)
log(comp.to_string(index=False))

fig, axes = plt.subplots(1, 3, figsize=(13, 4), sharex=True)
shades = {s: c for s, c in zip(complete, ["0.75", "0.55", "0.35"][-len(complete):])}
for ax, v in zip(axes, VIRUSES):
    for season in complete:
        g = ed_visits[ed_visits["season"] == season]
        ax.plot(g["season_week"], g[v], color=shades[season], lw=1.4, label=season)
    g = ed_visits[ed_visits["season"] == current]
    ax.plot(g["season_week"], g[v], color=COLORS[v], lw=2.8, label=f"{current} (to date)")
    ax.set_title(v)
    ticks = [0, 9, 17, 26, 35, 44]
    ax.set_xticks(ticks)
    ax.set_xticklabels(["Sep", "Nov", "Jan", "Mar", "May", "Jul"])
    ax.spines[["top", "right"]].set_visible(False)
axes[0].set_ylabel("% of all ED visits")
axes[0].legend(frameon=False, fontsize=8)
fig.suptitle("Current season compared with earlier seasons, NYC emergency departments")
fig.tight_layout()
fig.savefig(FIG / "season_overlay.png", dpi=150)
plt.close(fig)

# ---------------------------------------------------------------------------
# 4. Laboratory-reported cases: season totals, then borough rates this season
# ---------------------------------------------------------------------------
# Citywide weekly counts go back to Sep 2024; borough, age and subtype breakdowns
# are published for the current season only.
tot = cases[cases["metric"].isin([f"{v} cases" for v in VIRUSES])].copy()
tot["season"] = tot["date"].map(season_of)
tot["virus"] = tot["metric"].str.replace(" cases", "", regex=False)
season_totals = (tot.groupby(["season", "virus"])
                 .agg(weeks=("date", "nunique"), cases=("value", "sum"))
                 .reset_index())
season_totals["cases"] = season_totals["cases"].astype(int)
season_totals.to_csv(OUT / "lab_case_season_totals.csv", index=False)
log("\nLaboratory-reported cases by season (citywide):")
log(season_totals.pivot(index="season", columns="virus", values="cases")[VIRUSES].to_string())
log("  weeks of data per season: " + ", ".join(
    f"{s} {w}" for s, w in season_totals.groupby("season")["weeks"].max().items()))

in_season = (cases["date"].map(season_of) == current) & (cases["date"] >= "2026-10-01")
period = (f"{cases.loc[in_season & (cases['metric'] == 'Influenza cases by borough'), 'date'].min():%d %b} to "
          f"{latest:%d %b %Y}")
nweeks = cases.loc[in_season & (cases["metric"] == "Influenza cases by borough"), "date"].nunique()
log(f"\nLaboratory-reported cases by borough, {current} season, weeks ending {period} "
    f"({nweeks} weeks):")

total_pop = sum(BOROUGH_POP.values())


def rate_ci(count, pop, per=100_000):
    """Rate with exact Poisson 95% CI."""
    lo = stats.chi2.ppf(0.025, 2 * count) / 2 if count > 0 else 0.0
    hi = stats.chi2.ppf(0.975, 2 * (count + 1)) / 2
    return count / pop * per, lo / pop * per, hi / pop * per


boro_rows = []
boro_viruses = []
for v in VIRUSES:
    sub = cases[in_season & (cases["metric"] == f"{v} cases by borough")]
    by_boro = sub.groupby("submetric")["value"].sum()
    city_count = by_boro.sum()
    # Data check: borough counts should add up to no more than the citywide total
    weeks = sub["date"].unique()
    total_same_weeks = cases[(cases["metric"] == f"{v} cases") & cases["date"].isin(weeks)]["value"].sum()
    other = [w for w in VIRUSES if w != v]
    dup_of = [w for w in other if np.array_equal(
        by_boro.values,
        cases[in_season & (cases["metric"] == f"{w} cases by borough")]
        .groupby("submetric")["value"].sum().reindex(by_boro.index).values)]
    if city_count > total_same_weeks * 1.01:
        log(f"  {v}: DATA CHECK FAILED. Borough counts sum to {int(city_count):,} but the "
            f"citywide total for the same weeks is {int(total_same_weeks):,}"
            + (f"; its borough columns are identical to {dup_of[0]}'s, which suggests a publishing error" if dup_of else "")
            + ". Excluded from the borough analysis.")
        continue
    boro_viruses.append(v)
    log(f"  {v}: borough counts sum to {int(city_count):,} of {int(total_same_weeks):,} "
        f"citywide cases ({city_count / total_same_weeks * 100:.0f}%)")
    city_rate = city_count / total_pop * 1e5
    for b, pop in BOROUGH_POP.items():
        n = int(by_boro.get(b, 0))
        r, lo, hi = rate_ci(n, pop)
        # Rate ratio vs rest of city, log-scale Wald CI
        n_rest, p_rest = city_count - n, total_pop - pop
        rr = (n / pop) / (n_rest / p_rest)
        se = np.sqrt(1 / n + 1 / n_rest)
        boro_rows.append({
            "virus": v, "borough": b, "cases": n,
            "rate_per_100k": round(r, 1), "ci_low": round(lo, 1), "ci_high": round(hi, 1),
            "rate_ratio_vs_rest_of_city": round(rr, 2),
            "rr_ci_low": round(rr * np.exp(-1.96 * se), 2),
            "rr_ci_high": round(rr * np.exp(1.96 * se), 2),
        })
boro = pd.DataFrame(boro_rows)
boro.to_csv(OUT / "case_rates_by_borough.csv", index=False)
log(boro.to_string(index=False))

fig, axes = plt.subplots(1, len(boro_viruses), figsize=(4.4 * len(boro_viruses), 4))
for ax, v in zip(np.atleast_1d(axes), boro_viruses):
    d = boro[boro["virus"] == v].sort_values("rate_per_100k")
    y = np.arange(len(d))
    ax.barh(y, d["rate_per_100k"], color=COLORS[v], alpha=0.8)
    ax.errorbar(d["rate_per_100k"], y,
                xerr=[d["rate_per_100k"] - d["ci_low"], d["ci_high"] - d["rate_per_100k"]],
                fmt="none", ecolor="k", lw=1, capsize=2)
    city = d["cases"].sum() / total_pop * 1e5
    ax.axvline(city, color="0.3", ls="--", lw=1)
    ax.text(city, len(d) - 0.4, " citywide", fontsize=8, color="0.3", va="bottom")
    ax.set_yticks(y)
    ax.set_yticklabels(d["borough"])
    ax.set_title(v)
    ax.set_xlabel(f"Lab-reported cases per 100,000 ({nweeks} weeks)")
    ax.spines[["top", "right"]].set_visible(False)
fig.suptitle(f"Laboratory-reported case rates by borough, weeks ending {period}")
fig.tight_layout()
fig.savefig(FIG / "case_rates_by_borough.png", dpi=150)
plt.close(fig)

# ---------------------------------------------------------------------------
# 5. Age distribution of cases, current season to date
# ---------------------------------------------------------------------------
ages = ["0-4", "5-17", "18-64", "65+"]
age_rows = []
for v in VIRUSES:
    sub = cases[in_season & (cases["metric"] == f"{v} cases by age group")]
    by_age = sub.groupby("submetric")["value"].sum().reindex(ages)
    share = by_age / by_age.sum() * 100
    for a in ages:
        age_rows.append({"virus": v, "age_group": a, "cases": int(by_age[a]),
                         "percent_of_cases": round(share[a], 1)})
age = pd.DataFrame(age_rows)
age.to_csv(OUT / "cases_by_age.csv", index=False)
log(f"\nAge distribution of lab-reported cases, weeks ending {period}:")
log(age.pivot(index="age_group", columns="virus", values="percent_of_cases")
    .reindex(ages)[VIRUSES].to_string())

fig, ax = plt.subplots(figsize=(7, 4))
x = np.arange(len(ages))
w = 0.27
for i, v in enumerate(VIRUSES):
    d = age[age["virus"] == v]
    ax.bar(x + (i - 1) * w, d["percent_of_cases"], w, color=COLORS[v], label=v)
ax.set_xticks(x)
ax.set_xticklabels(ages)
ax.set_xlabel("Age group (years)")
ax.set_ylabel("% of lab-reported cases")
ax.set_title(f"Age distribution of lab-reported cases, {current} season to date")
ax.legend(frameon=False)
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
fig.savefig(FIG / "cases_by_age.png", dpi=150)
plt.close(fig)

# ---------------------------------------------------------------------------
# 6. Influenza subtypes so far this season
# ---------------------------------------------------------------------------
cur_cases = in_season
sub = cases[cur_cases & (cases["metric"] == "Influenza cases by subtype")]
by_type = sub.groupby("submetric")["value"].sum().sort_values(ascending=False)
log(f"\nInfluenza cases by type/subtype, {current} season to date:")
for k, n in by_type.items():
    log(f"  {k}: {int(n):,} ({n / by_type.sum() * 100:.1f}%)")
subtyped_a = by_type.get("Influenza A H1", 0) + by_type.get("Influenza A H3", 0)
if subtyped_a:
    log(f"  Among subtyped influenza A: H1 {by_type.get('Influenza A H1', 0) / subtyped_a * 100:.0f}%, "
        f"H3 {by_type.get('Influenza A H3', 0) / subtyped_a * 100:.0f}%")

(OUT / "console_output.txt").write_text("\n".join(log_lines) + "\n")
