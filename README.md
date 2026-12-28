# Active cell balancing in EV battery packs

**How much energy does a controller give up when it changes cell pairs less often?**

In a five-cell simulation, a controller that combined a 30-second dwell rule with an OFF latch made **51.67% fewer pair changes** than unconstrained beam search. Its mean delivered-energy gain fell by just **0.0124 percentage points** across 13 operating conditions, using the rounded means in the report.

[Full report (PDF)](docs/report.pdf) · [Presentation (PPTX)](docs/presentation.pptx) · [195 simulation results](data/cases.csv) · [Analysis code](analysis/analyze.py) · [Related MATLAB study](matlab/)

![Each operating condition shows fewer pair changes with dwell and latching than with beam search.](figures/pairs.png)

**Maaz Bin Fazal, Saif Ahmad and Qies Sloulin**  
Team Triphase · Grand Valley State University · EGR 600 Advanced Engineering Analysis · Fall 2026

## Why the first cell matters

A pack can reach its discharge limit while other cells still hold usable charge. In this model, a loss-aware converter moves energy from one donor cell to one receiving cell at a time. The controller chooses the pair or turns the converter off. The comparison holds the five-cell, two-RC plant fixed across 15 configurations: one unbalanced reference, four rule-based strategies, six discrete predictive strategies and four quadratic-programming strategies.

Two decisions distinguish the dwell-constrained controller (DC) from beam search (BS). DC delays replanning for 30 seconds after an actual pair change. If a transfer becomes infeasible, it also keeps that pair off until replanning is allowed. The study changes both rules together, so it cannot isolate their individual effects.

## Which controller would you choose?

| Report metric | Beam search | Dwell + latch | Expanded beam + dwell |
| --- | ---: | ---: | ---: |
| Mean energy gain, 9 primary conditions | 3.8444% | 3.8264% | 3.8364% |
| Mean energy gain, all 13 conditions | 3.7854% | 3.7730% | 3.7726% |
| Lowest gain, 4 uncertainty conditions | 3.4530% | 3.4508% | 3.4451% |
| Mean final state-of-charge spread (percentage points) | 0.052423 | 0.079032 | 0.072145 |
| Mean pair changes per run | 200.08 | 96.692 | 92.385 |

Source: [report, Tables 14 and 21–23](docs/report.pdf). Each energy gain uses the no-balancing run under the same condition as its reference.

![Mean delivered-energy gain for the 14 active controllers. Beam search ranks first.](figures/energy.png)

Beam search leads on energy. The report's weighted decision model instead selects **dwell + latch**, scoring 87.48/100, just 0.28 points ahead of expanded beam. The weights assign 40% to energy, 20% each to SOC uniformity and robustness, 15% to pair changes and 5% to computation. Giving energy 60% makes beam search the winner. A switching-first profile favors the high-penalty controller.

## Added analysis: leave one scenario out

The FTP-derived run has unusually high counts: 719 changes for BS and 468 for DC. Does it drive the difference? Removing that run actually **increases** the reduction to 58.08%. Removing the SOC-bias case gives the smallest reduction, 46.53%. DC makes fewer changes in all 13 paired comparisons.

![Pair-change reduction after excluding each scenario in turn. The full comparison is 51.67 percent.](figures/sensitivity.png)

Across these 13 omissions, the mean energy-gain difference stays between 0.0076 and 0.0156 percentage points in favor of BS. This is a sensitivity check on the published rows. It adds no new simulations and gives no statistical confidence interval. [Download all omission results](data/sensitivity.csv).

**Scope.** Pair changes count transitions to and from OFF. They do not measure semiconductor switching cycles, losses or lifetime. The FTP-75-derived input is a scaled discharge profile. The study does not establish road range, hardware performance or battery safety.

## Reproduce the analysis

The [Python analysis](analysis/analyze.py) reads the CSVs from the report and regenerates all three charts, the controller summary and the sensitivity table. From the repository root, use Python 3.12:

```bash
python -m pip install -r requirements.txt
python analysis/analyze.py
```

To rebuild the input CSVs from the PDF first, install Poppler's `pdftotext` on your PATH and run `python analysis/extract.py`. See the [data dictionary](data/README.md) for table numbers, formulas and precision checks.

### MATLAB code and study boundaries

The [MATLAB project](matlab/README.md) covers a related three-objective LPV-MPC voltage study. It includes 100 MATLAB files, the FTP speed trace, seven test functions and archived comparison tables. The final report describes a different integrated model in Appendix A, Table 26. Its seven modules, including `RUN_Project.m`, are unavailable here. The Python results above come directly from Appendix B.

For the related model, open the `matlab` directory in MATLAB with Optimization Toolbox installed and run:

```matlab
START_HERE
run_all_tests
calibration = calibrate_paper_targets('full');
output = main_reproduce_all_figures_tables;
```

The archived [constant-current audit](matlab/results/generated/paper_tables/Audit_TableII_vs_paper.csv) and [FTP audit](matlab/results/generated/paper_tables/Audit_TableIII_vs_paper.csv) show deviations from the paper's numerical targets. The MATLAB pipeline has not been rerun for this repository.

## Suggested follow-up experiment

Compare four otherwise identical controllers: neither rule, dwell alone, latch alone and both. Keep the beam width at six and the pair-change penalty at 0.002. Run each on the same 13 scenarios and compare energy and pair changes within each scenario. This would separate the two effects that the current study combines.

## Attribution

Maaz Bin Fazal, Saif Ahmad and Qies Sloulin. *Optimization of Active Cell Balancing for Enhanced Energy Utilization in Electric Vehicle Battery Packs: A Comparative Study.* EGR 600 course report, Grand Valley State University, 2026. Instructor: Dr. Shabbir Choudhury.

Related work: J. Chen et al., [Active Battery Cell Balancing by Real-Time Model Predictive Control for Extending Electric Vehicle Driving Range](https://doi.org/10.1109/TASE.2023.3291679), 2024. Drive schedule: [US EPA dynamometer drive schedules](https://www.epa.gov/vehicle-and-fuel-emissions-testing/dynamometer-drive-schedules).
