# HQTE: Hybrid Quantitative Trading Engine

A research environment that tests 12 published quantitative strategies one by one, then in combination, then together with an existing ICT strategy family. It may conclude that a strategy does not work.

**Status: milestones 1 to 4 finished. The framework works and agrees with MT5's tester. A2 trend following: no evidence of profit, 0 of 24 tests pass ([verdict](docs/results/A2_REPORT.md)). A1 time-series momentum: visible to 2009, gone since 2010, 0 of 24 tests pass after 2018 ([verdict](docs/results/A1_REPORT.md)). Market behaviour H1 to H7: nothing confirmed, one candidate under observation ([verdict](docs/results/H1-H7_REPORT.md)). Pairs trading B5, B6, B7: no profit after costs, financing of two legs is the main cost ([verdict](docs/results/PAIRS_REPORT.md)). A3 currency ranking and C10 reversal: no profit; one rule on stock indices (day after a volatility jump) is not proven but worth following on new data ([verdict](docs/results/A3-C10_REPORT.md)). Since 30 December 2026 a daily record on the server notes its signals and results without orders; they count from 1 January 2027 ([protocol](docs/FORWARD_PROTOCOL.md)). Nothing in the Python code can send an order; the one MQL5 program refuses to run outside the Strategy Tester.**

**All reports in one file: [HQTE_FULL_REPORT.md](HQTE_FULL_REPORT.md)** (after changing a report run `python tools/build_full_report.py`). Single files: start with [docs/PHASE1_REPORT.md](docs/PHASE1_REPORT.md).

| Document | Content |
|---|---|
| [PHASE1_REPORT](docs/PHASE1_REPORT.md) | findings, limits, roadmap, first milestone |
| [ARCHITECTURE](docs/ARCHITECTURE.md) | structure, coexistence with the ICT project, open-source assessment |
| [CATALOGUE](docs/CATALOGUE.md) | the 12 strategies and their sources (generated) |
| [DATA](docs/DATA.md) | inventory, compatibility matrix, quality and time rules |
| [COSTS_AND_EXECUTION](docs/COSTS_AND_EXECUTION.md) | broker costs and the fill model |
| [VALIDATION](docs/VALIDATION.md) | reporting standard, statistics, protection of test data |
| [FORWARD_PROTOCOL](docs/FORWARD_PROTOCOL.md) | daily record of the volatility-jump rule, decision dates and limits |
| [HYPOTHESES](docs/HYPOTHESES.md) | market-behaviour track, separate from the 12 |
| [RISK](docs/RISK.md) | central portfolio risk manager |
| [SECURITY](docs/SECURITY.md) | credentials, repository, VPS and execution boundaries |

Setup: Python 3.11+, `pip install -r requirements.txt`. Checks: `python -m unittest`.
Pipeline: `mql5/HQTE_Export.mq5` on the server, `python -m scripts.import_export <folder>`, `scripts.check_data`, `scripts.run_a2 seen`, `scripts.report_a2 seen`.
