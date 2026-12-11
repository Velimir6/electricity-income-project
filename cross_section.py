"""Estimate the 2024 association, its bootstrap interval and robustness checks."""

import numpy as np
import pandas as pd
from scipy.stats import spearmanr


def fit_line(x, y):
    """OLS with an intercept, using centered cross-products."""
    x, y = np.asarray(x, dtype=float), np.asarray(y, dtype=float)
    dx, dy = x - x.mean(), y - y.mean()
    variance_sum = dx @ dx
    if variance_sum <= 0:
        raise ValueError("Income has no variation")
    slope = (dx @ dy) / variance_sum
    intercept = y.mean() - slope * x.mean()
    return float(intercept), float(slope)


def analyze_cross_section(panel, year=2024, draws=2000):
    latest = panel.loc[panel.year.eq(year)].copy()
    x = latest.log2_income.to_numpy()
    y = latest.wind_solar_pct.to_numpy()
    intercept, slope = fit_line(x, y)
    latest["fitted_pct"] = intercept + slope * x
    latest["residual_pp"] = y - latest.fitted_pct
    rng = np.random.default_rng(42)
    boot = np.empty(draws)
    for i in range(draws):
        sample = rng.integers(len(x), size=len(x))
        boot[i] = fit_line(x[sample], y[sample])[1]

    without_high = latest.loc[latest.wind_solar_pct.le(np.quantile(y, 0.95))]
    summary = pd.Series({
        "economies": len(latest),
        "slope_pp_per_doubling": slope,
        "bootstrap_low": np.quantile(boot, 0.025),
        "bootstrap_high": np.quantile(boot, 0.975),
        "spearman_rho": spearmanr(x, y).statistic,
        "r_squared": 1 - np.sum(latest.residual_pp**2) / np.sum((y - y.mean())**2),
        "n_excluding_top_five_percent_outcome": len(without_high),
        "slope_excluding_top_five_percent_outcome": fit_line(
            without_high.log2_income, without_high.wind_solar_pct
        )[1],
    }, name="value")
    return latest, summary
