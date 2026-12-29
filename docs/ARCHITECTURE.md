# Architecture

## 1. What already exists (inspected read-only on 30 December 2026)
`Desktop\MT5Tool`: MQL5, no git, three independent Expert Advisors for the ICT lectures of 2023, 2024 and 2026.

`year sources -> translated year engine -> Strategy<year>.mqh (SIntent) -> Common/Execution -> Common/Broker -> server`

| Part | Reuse in HQTE |
|---|---|
| `Common/Intent.mqh` (`SIntent`: id, entry, stop, target, reason, time it became knowable) | **Model for our signal contract**, see `hqte/contracts.py` |
| `Common/Risk.mqh`, `Execution.mqh`, `Broker.mqh` (demo-only guard, no repeated orders, reconciliation, stop on every order, account lock) | **Reuse in Phase 6**, contains no trading rule. Magic numbers 230000-260999 are taken; HQTE gets 270000-279999 |
| `trades.csv` journal (setup id, R, MFE, MAE, spread, costs) | **Interface to ICT results**: HQTE imports these files, it does not re-implement ICT |
| Trade ledgers `Reports/B1_2026/ledger/*.csv.gz` | Baseline of the ORIGINAL EAs. Accounts with loss limits in B1 are unreliable by that project's own statement |
| Test bench proven trade by trade against MT5's tester | Method to copy: every Python strategy must match MT5 before Phase 6 |

Its present results matter for this project: on 2026 data 17 of 18 EA/market combinations lose clearly after costs, ICT 2024 on gold is near zero, and before the spread almost all are near zero. Tests of the corrected EAs are still running. Phase 5 must use those, not the old ones.

## 2. Coexistence
- HQTE lives in its own folder and repository. It never writes into `MT5Tool`; it reads exported journals only.
- The MT5 terminal is shared. While an EA batch runs, HQTE does not start, stop or connect to it.
- An ICT result keeps its strategy, version and source batch when imported.

## 3. Structure
```
hqte/contracts.py     signal and strategy contract (exists)
hqte/data/            import, checks, UTC conversion, session labels
hqte/costs/           spread, slippage, commission, swap per instrument
hqte/strategies/      one module, one config, one test file per strategy
hqte/backtest/        event loop on closed bars, bid/ask fills
hqte/stats/           metrics, bootstrap, DSR, PBO, walk-forward
hqte/risk/            central risk manager
hqte/portfolio/       Phase 4: pooling, portfolio, ensembles
experiments/          register: every configuration ever tested, also failures
data/                 local only, never committed
```
Rules: a strategy is a pure function of closed bars and returns signals without a volume; sizing belongs to the risk layer; no strategy imports another; no shared mutable state.

## 4. Technology decisions
| Decision | Reason |
|---|---|
| **Python + Parquet + DuckDB first.** PostgreSQL/TimescaleDB, Node/Express and React postponed | One researcher, one laptop with 8 GB RAM and about 6 GB free disk. There are no results to serve yet. Files are reproducible and need no server. Revisit when several users or concurrent writers exist |
| **Own small event-driven backtester** | Needed: bid/ask fills, broker swaps with triple days, multi-leg trades, purging. It is small, and its correctness is testable against MT5's tester |
| Interface kept narrow | The database can be replaced later without touching strategies |

## 5. Open-source assessment (PyPI and GitHub, 30 December 2026)
| Candidate | State | Licence | Verdict |
|---|---|---|---|
| VectorBT 1.2.3 | released 24 Dec 2026, active; Python 3.11-3.14 | Apache 2.0 **with Commons Clause** (the software may not be sold as a service or product) | **Optional**, separate environment, as an independent cross-check of simple rules. Not the core: needs newer numpy and pandas than installed |
| ArbitrageLab 1.0.0 | last release and last push May 2024 | BSD-3 | **Reference only.** Covers distance, cointegration and copula methods, but pins pandas 2.0.0 and TensorFlow 2.13/2.16; not installable beside a current stack |
| QuantConnect LEAN | pushed daily | Apache 2.0 | **Not now.** Mature, but a large C# engine; heavy for this laptop. No HFM/MT5 connection was found or verified. Reconsider if real futures data is bought |
| statsmodels 0.15.0 | Aug 2026, wheels for Python 3.14 | BSD-3 | **Use**: cointegration tests, regressions, state-space models |
| arch 9.0.0 | Nov 2026, wheels for 3.14 | NCSA | **Use**: volatility models, block bootstrap, multiple-comparison tests |
| pyarrow 27.0.0 / duckdb 2.0.1 | current, Windows wheels | Apache 2.0 / see package | **Use** |
| MetaTrader5 5.0.6231 | Sep 2026, wheel for 3.14 | MIT | **Use for data export only**, behind a module that contains no order function |

Performance and test suites of these libraries were not measured. Nothing has been installed yet.
