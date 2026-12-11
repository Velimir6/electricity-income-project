"""Two-way fixed effects with economy-cluster resampling."""

import numpy as np
import pandas as pd

from energy_sources import FIRST_YEAR, LAST_YEAR


def economy_products(frame):
    """Return one cross-product matrix per economy after within centering.

    X contains log2 income and all but the first year indicator. The last
    column is y. Centering within each economy removes its intercept exactly
    even when its series has gaps.
    """
    periods = np.sort(frame.year.unique())
    products = []
    for _, group in frame.groupby("code", sort=True):
        year_indicators = (group.year.to_numpy()[:, None] == periods[None, 1:]).astype(float)
        design_and_y = np.column_stack(
            [group.log2_income, year_indicators, group.wind_solar_pct]
        )
        within = design_and_y - design_and_y.mean(axis=0)
        products.append(within.T @ within)
    return np.stack(products)


def pooled_slope(products, weights):
    """Refit both the slope and year effects for given economy frequencies."""
    product = np.einsum("i,ijk->jk", weights, products)
    normal_matrix, response_product = product[:-1, :-1], product[:-1, -1]
    if np.linalg.matrix_rank(normal_matrix) < len(response_product):
        raise ValueError("Selected sample lacks identifying variation")
    return float(np.linalg.solve(normal_matrix, response_product)[0])


def fixed_effects_fit(frame, draws=0):
    products = economy_products(frame)
    count = len(products)
    slope = pooled_slope(products, np.ones(count))
    result = {"observations": len(frame), "economies": count, "slope_pp_per_doubling": slope}
    if draws:
        rng = np.random.default_rng(43)
        boot = [
            pooled_slope(products, np.bincount(rng.integers(count, size=count), minlength=count))
            for _ in range(draws)
        ]
        result["bootstrap_low"], result["bootstrap_high"] = np.quantile(boot, [0.025, 0.975])
    return result


def compare_panels(frame):
    expected_years = LAST_YEAR - FIRST_YEAR + 1
    complete_codes = frame.groupby("code").year.nunique().loc[lambda n: n.eq(expected_years)].index
    samples = {
        "All valid observations": frame,
        "Complete 2005–2024 histories": frame.loc[frame.code.isin(complete_codes)],
        "Excluding 2020 and 2021": frame.loc[~frame.year.isin([2020, 2021])],
    }
    return pd.DataFrame.from_dict(
        {name: fixed_effects_fit(sample, draws=1000) for name, sample in samples.items()},
        orient="index",
    )
