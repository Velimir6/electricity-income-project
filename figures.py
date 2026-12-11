"""Generate the three figures used in the report."""

from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter
import numpy as np

BLUE = "#126f9a"
GREEN = "#227950"
GRAY = "#546876"


def write_figures(panel, latest, coverage, directory="figures"):
    out = Path(directory)
    out.mkdir(exist_ok=True)
    with plt.rc_context({"figure.dpi": 150, "axes.spines.top": False,
                         "axes.spines.right": False, "font.size": 10}):
        fig, ax = plt.subplots(figsize=(8, 4.5), layout="constrained")
        ax.plot(coverage.index, coverage.overlapping_keys + coverage.ember_only,
                label="Ember economy-year keys", color=GRAY, linestyle="--")
        ax.plot(coverage.index, coverage.usable, label="Usable linked observations", color=BLUE)
        ax.set(title="Coverage of the economy-year join",
               xlabel="Calendar year", ylabel="Economies", ylim=(0, 230))
        ax.set_xticks([2005, 2008, 2011, 2014, 2017, 2020, 2024])
        ax.legend(frameon=False, loc="lower left")
        fig.savefig(out / "coverage.png")
        plt.close(fig)

        fig, ax = plt.subplots(figsize=(8, 4.7), layout="constrained")
        ax.scatter(latest.gdp_ppp_pc, latest.wind_solar_pct, color=BLUE, alpha=.48, s=22,
                   label="Economies")
        ordered = latest.sort_values("gdp_ppp_pc")
        ax.plot(ordered.gdp_ppp_pc, ordered.fitted_pct, color="#a05422", label="OLS fit")
        for code, color, offset in [("BGR", GREEN, (-9, 12)), ("ROU", "#504795", (10, 8))]:
            row = latest.loc[latest.code.eq(code)].iloc[0]
            align = "right" if offset[0] < 0 else "left"
            ax.scatter(row.gdp_ppp_pc, row.wind_solar_pct, color=color, s=39, zorder=4)
            ax.annotate(row.economy, (row.gdp_ppp_pc, row.wind_solar_pct),
                        xytext=offset, textcoords="offset points", color=color, ha=align)
        ax.set_xscale("log", base=2)
        ax.set_xticks([1000 * 2**k for k in range(8)])
        ax.xaxis.set_major_formatter(FuncFormatter(lambda value, _: f"{value/1000:g}k"))
        ax.set(title="Income and wind and solar generation in 2024",
               xlabel="Real GDP per person (2021 international dollars, log scale)",
               ylabel="Wind and solar share (%)")
        ax.legend(frameon=False, loc="upper left")
        fig.savefig(out / "income_scatter.png")
        plt.close(fig)

        fig, axes = plt.subplots(2, 1, figsize=(8, 6), sharex=True, layout="constrained")
        for code, color in [("BGR", GREEN), ("ROU", "#504795")]:
            series = panel.loc[panel.code.eq(code)].sort_values("year")
            axes[0].plot(series.year, series.wind_solar_pct, color=color,
                         marker="o", markersize=3, label=series.economy.iloc[-1])
            axes[1].plot(series.year, series.gdp_ppp_pc, color=color, marker="o", markersize=3)
        axes[0].set(title="Bulgaria and Romania, 2005–2024", ylabel="Wind and solar share (%)")
        axes[1].set(xlabel="Calendar year", ylabel="GDP per person\n(2021 international dollars)")
        axes[1].set_xticks([*np.arange(2005, 2023, 3), 2024])
        axes[1].yaxis.set_major_formatter(FuncFormatter(lambda value, _: f"{value/1000:g}k"))
        axes[0].legend(frameon=False)
        fig.savefig(out / "bulgaria_romania.png")
        plt.close(fig)
