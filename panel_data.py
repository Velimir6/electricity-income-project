"""Join the data sets and audit key coverage and measurement quality."""

import numpy as np
import pandas as pd

from energy_sources import read_ember, read_world_bank

KEY = ["code", "year"]


def build_panel():
    """Return one row per valid matched economy-year and a full coverage audit."""
    ember, income = read_ember(), read_world_bank()
    joined = ember.merge(income, on=KEY, how="outer", validate="one_to_one", indicator=True)
    raw_share = 100 * joined.wind_solar_twh.div(joined.total_twh.where(joined.total_twh.gt(0)))
    # Source TWh are rounded. Reconcile small apparent overruns only if the
    # published percentage also supports a boundary value.
    rounding_overrun = ((joined.wind_solar_twh - joined.total_twh).between(0, 0.00101)
                        & raw_share.gt(100) & joined.published_share.eq(100))
    joined["wind_solar_pct"] = raw_share.mask(rounding_overrun, 100)
    good_generation = (
        np.isfinite(joined.total_twh) & joined.total_twh.gt(0)
        & np.isfinite(joined.wind_solar_pct) & joined.wind_solar_pct.between(0, 100)
    )
    good_income = np.isfinite(joined.gdp_ppp_pc) & joined.gdp_ppp_pc.gt(0)
    joined["valid_pair"] = joined["_merge"].eq("both") & good_generation & good_income
    panel = joined.loc[joined.valid_pair].copy().sort_values(KEY).reset_index(drop=True)
    panel["log2_income"] = np.log2(panel.gdp_ppp_pc)
    assert not panel.duplicated(KEY).any() and np.isfinite(panel.log2_income).all()

    coverage = (
        joined.assign(ember_only=joined["_merge"].eq("left_only"),
                      income_only=joined["_merge"].eq("right_only"),
                      overlapping_keys=joined["_merge"].eq("both"), usable=joined.valid_pair)
        .groupby("year")[["ember_only", "income_only", "overlapping_keys", "usable"]]
        .sum()
    )
    coverage["ember_usable_pct"] = 100 * coverage.usable / (coverage.usable + coverage.ember_only
                                  + (coverage.overlapping_keys - coverage.usable))
    share_errors = (panel.wind_solar_pct - panel.published_share).abs().dropna()
    audit = {
        "ember_keys": len(ember),
        "income_keys_including_missing_values": len(income),
        "usable_economies": panel.code.nunique(),
        "matched_keys_with_invalid_generation": int((joined["_merge"].eq("both") & ~good_generation).sum()),
        "matched_keys_with_invalid_income": int((joined["_merge"].eq("both") & ~good_income).sum()),
        "small_overruns_reconciled_in_analysis": int((rounding_overrun & joined.valid_pair).sum()),
        "share_cross_checks": len(share_errors),
        "share_abs_difference_median_pp": share_errors.median(),
        "share_abs_difference_p95_pp": share_errors.quantile(0.95),
        "share_abs_difference_max_pp": share_errors.max(),
        "share_abs_difference_gt_one_pp": int(share_errors.gt(1).sum()),
    }
    return panel, joined, coverage, pd.Series(audit, name="value")
