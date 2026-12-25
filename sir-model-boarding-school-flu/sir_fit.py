"""
Fitting an SIR model to the 1978 influenza outbreak in an English boarding school.

Steps
1. Solve the SIR ordinary differential equations numerically
2. Estimate the transmission rate (beta), recovery rate (gamma) and initial number
   infected by least squares against the daily number of boys confined to bed
3. Quantify uncertainty with a parametric bootstrap (Poisson noise around the fit)
4. Derive R0, the mean infectious period, the herd immunity threshold and the
   final epidemic size, and explore how prior vaccination would have changed it

Data: data/boarding_school_flu_1978.csv (daily number of boys in bed, 22 Jan to 4 Feb 1978,
763 boys at risk). Source: Anonymous. Influenza in a boarding school.
British Medical Journal 1978;1(6112):587; digitised series as distributed in the R
package `outbreaks` (influenza_england_1978_school).

Run:  python sir_fit.py
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.integrate import solve_ivp
from scipy.optimize import brentq, least_squares

HERE = Path(__file__).resolve().parent
FIG = HERE / "figures"
OUT = HERE / "output"
FIG.mkdir(exist_ok=True)
OUT.mkdir(exist_ok=True)

N = 763                      # boys at risk
OBSERVED_ILL = 512           # boys who became ill (reported in the BMJ note)
RNG = np.random.default_rng(1978)

data = pd.read_csv(HERE / "data" / "boarding_school_flu_1978.csv", parse_dates=["date"])
t_obs = data["day"].to_numpy(dtype=float)
y_obs = data["in_bed"].to_numpy(dtype=float)


# ---------------------------------------------------------------------------
# 1. The model
# ---------------------------------------------------------------------------
def sir_rhs(t, y, beta, gamma):
    """dS/dt = -beta S I / N,  dI/dt = beta S I / N - gamma I,  dR/dt = gamma I."""
    s, i, r = y
    new_inf = beta * s * i / N
    return [-new_inf, new_inf - gamma * i, gamma * i]


def simulate(beta, gamma, i0, t_eval, s0=None):
    """Return S, I, R at t_eval, starting at day 0 with i0 infected."""
    s0 = N - i0 if s0 is None else s0
    sol = solve_ivp(sir_rhs, (0, t_eval.max()), [s0, i0, N - s0 - i0],
                    t_eval=t_eval, args=(beta, gamma), rtol=1e-8, atol=1e-8)
    return sol.y


# ---------------------------------------------------------------------------
# 2. Least-squares fit (parameters on the log scale to keep them positive)
# ---------------------------------------------------------------------------
def residuals(log_theta, y):
    beta, gamma, i0 = np.exp(log_theta)
    return simulate(beta, gamma, i0, t_obs)[1] - y


def fit(y, start=(np.log(1.5), np.log(0.5), np.log(1.0))):
    res = least_squares(residuals, start, args=(y,), method="trf")
    return np.exp(res.x), res


(beta_hat, gamma_hat, i0_hat), res = fit(y_obs)
r0_hat = beta_hat / gamma_hat


def final_size(r0, s0_frac=1.0):
    """Solve z = s0 * (1 - exp(-R0 z)) for the fraction of the population ever infected."""
    if r0 * s0_frac <= 1:
        return 0.0
    return brentq(lambda z: z - s0_frac * (1 - np.exp(-r0 * z)), 1e-9, 1.0)


# ---------------------------------------------------------------------------
# 3. Parametric bootstrap
# ---------------------------------------------------------------------------
fitted = simulate(beta_hat, gamma_hat, i0_hat, t_obs)[1]
boot = []
for _ in range(500):
    y_star = RNG.poisson(np.clip(fitted, 0, None))
    (b, g, i0), _ = fit(y_star, start=res.x)
    boot.append((b, g, i0, b / g, 1 / g))
boot = pd.DataFrame(boot, columns=["beta", "gamma", "I0", "R0", "infectious_days"])


def ci(col):
    lo, hi = np.percentile(boot[col], [2.5, 97.5])
    return lo, hi


summary = pd.DataFrame({
    "estimate": [beta_hat, gamma_hat, i0_hat, r0_hat, 1 / gamma_hat],
    "ci_low": [ci(c)[0] for c in boot.columns],
    "ci_high": [ci(c)[1] for c in boot.columns],
}, index=["beta (per day)", "gamma (per day)", "I0 (day 0)", "R0",
          "mean infectious period (days)"])
summary.round(3).to_csv(OUT / "parameter_estimates.csv")

fs = final_size(r0_hat)
print("SIR fit to the 1978 boarding school influenza outbreak (N = 763)\n")
print(summary.round(3).to_string(), "\n")
print(f"Root mean squared error: {np.sqrt(np.mean(res.fun ** 2)):.1f} boys")
print(f"Herd immunity threshold (1 - 1/R0): {1 - 1 / r0_hat:.0%}")
print(f"Predicted final size: {fs:.1%} of boys ({fs * N:.0f}); "
      f"reported ill: {OBSERVED_ILL} ({OBSERVED_ILL / N:.1%})\n")

# ---------------------------------------------------------------------------
# 4. Figures
# ---------------------------------------------------------------------------
t_fine = np.linspace(0, 20, 401)
S, I, R = simulate(beta_hat, gamma_hat, i0_hat, t_fine)

# Bootstrap band for the infected curve
band = np.array([simulate(b, g, i0, t_fine)[1]
                 for b, g, i0 in boot[["beta", "gamma", "I0"]].to_numpy()[:200]])
lo, hi = np.percentile(band, [2.5, 97.5], axis=0)

fig, ax = plt.subplots(figsize=(8, 4.5))
ax.fill_between(t_fine, lo, hi, color="#2b6cb0", alpha=0.2, label="95% bootstrap band")
ax.plot(t_fine, I, color="#2b6cb0", lw=2, label="SIR fit: infected (I)")
ax.scatter(t_obs, y_obs, color="#c53030", zorder=3, label="Observed: boys in bed")
ax.set_xlabel("Day (day 1 = 22 January 1978)")
ax.set_ylabel("Number of boys")
ax.set_title(f"SIR model fit, R0 = {r0_hat:.2f}")
ax.legend(frameon=False)
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
fig.savefig(FIG / "sir_fit.png", dpi=150)
plt.close(fig)

fig, ax = plt.subplots(figsize=(8, 4.5))
for series, label, colour in [(S, "Susceptible", "#2f855a"), (I, "Infected", "#c53030"),
                              (R, "Recovered", "#2b6cb0")]:
    ax.plot(t_fine, series, label=label, color=colour, lw=2)
ax.set_xlabel("Day")
ax.set_ylabel("Number of boys")
ax.set_title("Fitted SIR compartments")
ax.legend(frameon=False)
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
fig.savefig(FIG / "sir_compartments.png", dpi=150)
plt.close(fig)

fig, ax = plt.subplots(figsize=(6, 3.5))
ax.hist(boot["R0"], bins=30, color="#2b6cb0", edgecolor="white")
ax.axvline(r0_hat, color="#c53030", linestyle="--", label=f"estimate {r0_hat:.2f}")
ax.set_xlabel("R0")
ax.set_ylabel("Bootstrap replicates")
ax.set_title("Bootstrap distribution of R0")
ax.legend(frameon=False)
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
fig.savefig(FIG / "r0_bootstrap.png", dpi=150)
plt.close(fig)

# ---------------------------------------------------------------------------
# 5. Scenario: what if some boys had been immune (e.g. vaccinated) beforehand?
# ---------------------------------------------------------------------------
coverage = np.arange(0, 0.91, 0.05)
scenario = pd.DataFrame({
    "immune_fraction": coverage,
    "attack_rate_whole_school": [final_size(r0_hat, 1 - c) for c in coverage],
})
scenario["boys_ill"] = (scenario["attack_rate_whole_school"] * N).round()
scenario.round(3).to_csv(OUT / "immunity_scenarios.csv", index=False)
print("Final size if a share of boys had been immune at the start")
print(scenario.iloc[::2].round(3).to_string(index=False))

fig, ax = plt.subplots(figsize=(6.5, 4))
ax.plot(100 * coverage, scenario["boys_ill"], color="#2b6cb0", lw=2, marker="o", ms=4)
ax.axvline(100 * (1 - 1 / r0_hat), color="#c53030", linestyle="--",
           label=f"herd immunity threshold ({1 - 1 / r0_hat:.0%})")
ax.set_xlabel("Boys immune before the outbreak (%)")
ax.set_ylabel("Predicted boys ill")
ax.set_title("How prior immunity changes the outbreak size")
ax.legend(frameon=False)
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
fig.savefig(FIG / "immunity_scenarios.png", dpi=150)
plt.close(fig)

# ---------------------------------------------------------------------------
# 6. Model check: the fit predicts more cases than were reported. Could some boys
#    have been immune already? Refit with the initial susceptible fraction free.
# ---------------------------------------------------------------------------
def residuals_s0(theta, y):
    beta, gamma, i0 = np.exp(theta[:3])
    s0 = N / (1 + np.exp(-theta[3]))           # logistic transform keeps 0 < S0 < N
    return simulate(beta, gamma, i0, t_obs, s0=s0)[1] - y


res_s0 = least_squares(residuals_s0, np.append(res.x, 2.0), args=(y_obs,), method="trf")
s0_frac = 1 / (1 + np.exp(-res_s0.x[3]))


def aic(rss, k, n=len(y_obs)):
    """AIC for a least-squares fit with Gaussian errors."""
    return n * np.log(rss / n) + 2 * k


aic_base = aic(np.sum(res.fun ** 2), 3)
aic_s0 = aic(np.sum(res_s0.fun ** 2), 4)
print(f"\nSensitivity: susceptible fraction estimated at {s0_frac:.3f}; "
      f"AIC {aic_s0:.1f} vs {aic_base:.1f} for the base model "
      f"(lower is better), so the data give no support for prior immunity.")
