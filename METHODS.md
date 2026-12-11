# Study design

The outcome is wind and solar's combined percentage of domestic electricity generation. The explanatory variable is GDP per capita at purchasing power parity in constant 2021 international dollars. Each observation represents an economy and a calendar year. Use 2005–2024 and retain only valid shared observations.

1. Audit coverage, duplicate keys and invalid values. Compare Ember's published wind-and-solar share with a reconstruction from the corresponding generation and the total generation. Report both unmatched keys and the share of Ember keys usable for analysis. Exclude calendar-year observations with nonpositive income or total generation.
2. Fit equal-weighted OLS in the 2024 cross-section. Express income in log base two, so the slope describes the change in wind-and-solar share in percentage points per doubling of GDP per person. Compare a linear slope, a rank correlation and the impact of extreme outcomes.
3. Fit a panel regression with economy and year fixed effects. Economy effects account for stable differences. Year effects account for common period changes. Recompute the fixed effects inside each economy-cluster bootstrap draw. Report how the result changes when restricting to complete histories or dropping 2020–2021.
4. Illustrate Bulgaria and Romania against the cross-section, and show how the Bulgarian series changed from 2005 to 2024. Observational associations can reflect time-varying policies, energy markets and other omitted factors.
