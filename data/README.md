# Reading the simulation data

[Source PDF](../docs/report.pdf) · [Extraction script](../analysis/extract.py) · [Analysis script](../analysis/analyze.py)

Each row in `cases.csv` pairs one controller (Table 25) with one scenario (Table 10). The 195 rows contain 585 printed values. These are simulation endpoints, not time histories.

| Field | Definition | Report tables |
| --- | --- | --- |
| energy_Wh | Energy delivered to the load before cutoff, Wh | 27–28 |
| spread_pp | Highest minus lowest final cell SOC, percentage points | 29–30 |
| pair_changes | Actual donor–receiver selection changes including OFF | 31–32 |

The controller order is NB (reference), PR, FT, HY, CR (rules), MM, SS, BS, DC, EB, HP (discrete MPC), QT, QM, QS, QR (quadratic programming). Primary scenarios are 1–8 and 13. Uncertainty scenarios are 9–12.

For each scenario, compute 100 × (controller energy / NB energy − 1). Average these percentages with equal weight for the primary and full groups. Worst gain is the minimum over uncertainty cases only. Spread and pair counts are arithmetic means over all 13.

- `reference.csv` holds the printed Table 14 values.
- `summary.csv` recomputes the five metrics from Appendix B. The analysis checks every value against the reference. Absolute tolerances are 0.0001 percentage points for gains, 0.00006 percentage points for spread and 0.051 changes for mean counts. Appendix B and Table 14 round independently. The BS minus DC gap is 0.0124608 points from the printed cases versus 0.0124 from the table means.
- `sensitivity.csv` omits each named scenario in turn. The reduction is 100 × (1 − sum of DC changes / sum of BS changes) over retained cases. This weights cases by their BS counts. The energy column is the equally weighted mean of BS minus DC gains. The first row keeps all scenarios.

The separate MATLAB results under `matlab/results/` are never used as inputs to this analysis.
