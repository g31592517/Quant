# Phase 1 report

30 December 2026. Foundation only: no strategy implemented, no backtest run, no trade sent, nothing installed.

## 1. Findings that change the plan
1. **2025 is available.** Minute-bar files for 2025 exist on this computer for all six main markets, so 2023-2026 can be one continuous series. Exact first and last timestamps are still to be verified.
2. **2023 is incomplete:** no files on disk for GBPUSD.Z, USDJPY.Z and USDCAD.Z.
3. **The sample is short for slow strategies.** With four years a strategy needs a yearly Sharpe ratio near 1.0 to be told apart from luck, before any correction for testing many. The broker reports gold and Nasdaq bars back to September 2018; fetching them is the cheapest improvement.
4. **Holding costs are large.** Long gold costs about 6.6 % a year in swap, long USA100 about 8.0 %, short USDJPY.Z about 5.4 %.
5. **Carry cannot be collected on this account:** none of the four measured pairs pays a positive swap on either side.
6. **Three strategies cannot be reproduced with this data:** A4 term structure, C9 calendar spread, D12 double sort. All need futures.
7. **The existing ICT programs have no measured edge to combine yet:** the original versions lose in 17 of 18 combinations on 2026 data, mostly by the spread. Corrected versions are being tested now. Combining cannot repair components that lose after costs.
8. **2026 is used up for ICT.** Hybrids need forward data from 2027 for a clean final test.
9. **Repository visibility:** documents are written so that they reveal no credentials, hosts or accounts.

## 2. Corrections to the brief's references
| Item | Correction |
|---|---|
| A4 | Miffre and Rallis (2007) is about momentum. Combining it with term structure is Fuertes, Miffre and Rallis (2010) |
| B7 | No reference was given; Elliott, van der Hoek and Malcolm (2005) added. It filters the spread, not a hedge ratio; a source for the latter is open |
| C11 | No reference was given; Menkhoff et al. (2017), *Currency value*, added |
| B6 | After costs the original earned 38 / 33 / 5 bps a month: the copula method kept almost nothing |

All 12 references exist as cited. Read in full text: A1, A3, B5, B6, C10. Abstract only: A2, C8, C9, C11, D12. Index records only: A4, B7. Facts not found are marked "not verified" in the catalogue; the full text of a source is to be read before its strategy is coded.

## 3. Deliverables
| Asked for | Where |
|---|---|
| Existing project and reuse, architecture, open-source assessment | [ARCHITECTURE](ARCHITECTURE.md) |
| Catalogue and references | [CATALOGUE](CATALOGUE.md) |
| Data inventory, missing year, compatibility matrix, quality and time | [DATA](DATA.md) |
| Costs and execution | [COSTS_AND_EXECUTION](COSTS_AND_EXECUTION.md) |
| Overfitting policy, reporting standard | [VALIDATION](VALIDATION.md) |
| Hypotheses outside the 12 | [HYPOTHESES](HYPOTHESES.md) |
| Portfolio risk | [RISK](RISK.md) |
| Security | [SECURITY](SECURITY.md) |
| Common strategy interface | `hqte/contracts.py`, with tests |

## 4. Roadmap, ordered by available data
| Step | Content | Needs |
|---|---|---|
| **M1, done** | Vertical slice: A2 trend following, whole chain: [verdict](results/A2_REPORT.md) | - |
| **M2, done** | A1 TSMOM on the same chain: [verdict](results/A1_REPORT.md); hypotheses H1-H7: [verdict](results/H1-H7_REPORT.md) | M1 accepted |
| **M3, done** | B5 cointegration, then B7 Kalman against it, then B6: [verdict](results/PAIRS_REPORT.md) | multi-leg fills; USA500 and USA30 history |
| **M4, done** | A3 and C10: [verdict](results/A3-C10_REPORT.md) | check of the broker's currency list |
| M5 | C8 and C11 as paper research | public rates and price indices |
| M6 | A4, C9, D12 | a decision on futures data (cost, or the authors' public set for C9) |
| **Phase 3B, done** | Missing measurements, annual benchmark, regimes, exploratory combinations: [report](results/PHASE3B_REPORT.md) | the user allowed exploration below level 2 |
| **Risk profiles, done** | Four risk profiles on virtual accounts from 10 to 50 USD, risk manager, execution layer without a broker: [report](results/RISK_PROFILES_REPORT.md) | - |
| M7 | Validated combinations | at least two strategies at level 2 or higher |
| M8 | Phase 5 hybrids | results of the corrected ICT EAs |
| M9 | Phase 6, MT5 demo | level 3 and the user's approval |

If no strategy reaches level 2, M7 reports that and stops. (State of 30 December 2026: none has.)

## 5. First milestone in detail: A2 on daily bars
**Why this one:** it needs only OHLC, has published parameters, can be checked by hand, and MT5's tester can confirm it trade by trade. It is chosen to test the framework, **not** because a profit is expected.

**Fixed now, before any result:** four configurations on six markets = 24 tests.
| Variant | Entry | Exit |
|---|---|---|
| Moving average, fast | SMA 20 crosses SMA 100 | opposite cross |
| Moving average, slow | SMA 50 crosses SMA 200 | opposite cross |
| Donchian short | close beyond the 20-day channel | 10-day channel |
| Donchian long | close beyond the 55-day channel | 20-day channel |

All: stop 2 x ATR(20), 0.5 % risk, no pyramiding, next-quote fills. The Turtle unit rules are a later, separate variant.

**Steps:** export and check bars, UTC and New York days, features, signals, fills with spread and swap, statistics, report.

**Accepted when**
1. all data checks run and gaps are listed;
2. cutting off future bars never changes an earlier signal (look-ahead test);
3. on 1,000 simulated random walks without costs about 5 % appear significant at the 5 % level, not more;
4. an artificial trend is found, and costs reduce it by exactly the calculated amount;
5. expectancy x trades equals net profit;
6. one configuration matches MT5's tester trade by trade, or every difference is explained;
7. the report shows all 24 results, also the bad ones.

## 6. Not done, and why
- Exact timestamps and gaps of the bar files: the MT5 terminal is running the ICT test batch and the computer is at its memory limit. Connecting now could disturb that batch.
- MT5 was not installed: it already is, with a restored demo session. No credentials were read.
- No remote server was used in Phase 1. Since milestone 1 MT5 runs on one, see `server/README.md`.
- Miffre and Rallis (2007) could not be read beyond index records.
