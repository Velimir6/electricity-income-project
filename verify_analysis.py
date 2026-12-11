"""Run independent checks on the join, formulas and unbalanced-panel estimator."""

import numpy as np
import pandas as pd

from cross_section import fit_line
from fixed_effects import fixed_effects_fit


def verify(panel, joined, coverage):
    assert panel.set_index(["code", "year"]).index.is_unique
    assert len(panel) == coverage.usable.sum() == joined.valid_pair.sum()
    assert len(joined) == coverage[["ember_only", "income_only", "overlapping_keys"]].to_numpy().sum()

    x = np.arange(6, dtype=float)
    np.testing.assert_allclose(fit_line(x, 7 + 2.5 * x), [7, 2.5])

    # The independent reference uses explicit economy/year dummies and SVD.
    sample = panel.copy()
    dummies = pd.get_dummies(sample[["code", "year"]].astype(str), drop_first=True, dtype=float)
    design = np.column_stack([np.ones(len(sample)), sample.log2_income, dummies])
    reference_slope = np.linalg.lstsq(design, sample.wind_solar_pct.to_numpy(), rcond=None)[0][1]
    result = fixed_effects_fit(sample)["slope_pp_per_doubling"]
    np.testing.assert_allclose(result, reference_slope, atol=1e-8, rtol=1e-8)
    return abs(result - reference_slope)
