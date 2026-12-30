# Validation and reporting standard

## 1. Use of the data
| Block | Use |
|---|---|
| up to 31 December 2023 | development: errors, sanity checks, choosing between variants |
| 2024 and 2025 | walk-forward, parameters fixed from earlier data only |
| 2026 | **final holdout for the quant strategies**, opened once per strategy, logged in the register. Used up for all seven tested strategies, and development data for every combination and risk rule |
| from 1 January 2027 | forward data ([record of the volatility-jump rule](FORWARD_PROTOCOL.md)); the only untouched data for ICT and hybrids |

- 2026 is **not** untouched for ICT: the three EAs were tested and corrected on it. Any ICT or hybrid result on 2026 is in-sample.
- Knowing the ICT results of 2026 also tells us something about these markets, so the holdout is clean only for the choice of quant rules. This is disclosed in every report.
- Symbols without 2023 data use 2024 for development and only 2025 for walk-forward.
- 2023, 2024, 2025 and 2026 are always shown separately as well.
- Walk-forward blocks are purged of trades that overlap the boundary; the embargo is the longest holding time.
- Whoever changes a rule after seeing the holdout turns it into development data. The register then says so.

## 2. Experiment register
One line per tested configuration in `experiments/register.jsonl`, append-only, written **before** the run and completed after it: id, time, strategy, config and hash, code commit, data hash, period, costs, purpose (development, walk-forward, holdout), result, verdict. Failed and stopped runs stay.

## 3. Statistics
| Question | Method |
|---|---|
| Is the strategy profitable? | **decision test:** mean daily marked-to-market return, Newey-West error with 10 lags, one-sided at 2.5 % |
| How large is the mean trade? | stationary block bootstrap, 95 % interval, 10,000 samples; description only |
| How many observations are independent? | effective sample size from autocorrelation and overlap; open trades at the same time are clustered by day |
| Many variants tested? | Benjamini-Hochberg at 10 % inside a family; Deflated Sharpe Ratio with the number of trials from the register |
| Was the best variant luck? | Probability of Backtest Overfitting by CSCV, from 10 variants and 16 blocks upwards |
| Could the order of trades be luck? | Monte Carlo of trade order for drawdown only; it proves no edge |
| Does it need exact parameters? | neighbouring values around the published ones; a plateau is wanted, not a peak |

Starting parameters come from the source, not from a search.

**Change of 30 December 2026, made before any market data was tested.** The bootstrap of trades was planned as the decision test. On 1,000 costless random walks (2,100 days, four A2 variants) it called 20.4 % significant instead of 5 %: with 12 to 70 skewed trades it fails, mostly by announcing false losses. The daily test called 6.7 % significant: false profits 2.3 % (2.5 % expected), false losses 4.4 %. So a claim of profit is calibrated; a claim of loss is somewhat too easy and is worded with care. Raw figures: `experiments/acceptance_random_walks.json`.

## 4. Report of every strategy
- **Trades:** number, wins, losses, win rate, break-even win rate, average win and loss, reward/risk, expectancy in money and R, profit factor, consecutive wins and losses, trades per month, holding time, MFE and MAE.
- **Equity:** net profit and return, maximum drawdown, Sharpe, Sortino, recovery factor, skew, worst 5 % of days.
- **Costs:** gross, spread, commission, swap, slippage, net.
- **Segments:** instrument, timeframe, session, direction, calendar year, volatility tercile, trend/range regime. Regimes use past data only.
- **Uncertainty:** intervals, effective sample, number of trials, DSR, PBO.
- Losing instruments and variants are listed with the others.

`Expectancy = win rate x average win - loss rate x average loss`; it must equal net profit / trades, and a test checks it.

Sharpe and Sortino use daily marked-to-market returns, including days without a position, times the square root of 252.

## 5. Milestones, given separately
| Level | Condition |
|---|---|
| 0 Inconclusive | interval contains zero, or fewer than 100 independent trades |
| 1 Statistically promising | decision test passed on returns without costs, after correction for multiple testing |
| 2 Profitable after costs | decision test passed on net returns after correction for multiple testing, spread x1.5 still positive |
| 3 Robust out of sample | walk-forward and holdout positive, PBO below 20 %, DSR above 95 %, neighbours agree |
| 4 Fit for demo | level 3, identical trades in Python and MT5, user approval |
| 5 Fit for live | decided by the user after a demo period; outside this project's authority |

The numbers are our choices, fixed before any result. "Rejected" is a valid final result.

## 6. Combination (Phase 4)
Pooled win rate = all wins / all trades, never the average of percentages. Pooled figures are not a portfolio return; the portfolio is simulated on one account with common margin and risk. A combination counts as useful only if it beats the best single strategy **and** equal risk weights out of sample. Order of tests: equal weights, inverse volatility, correlation-aware, regime switch, voting. No machine learning before these are beaten.

**Change of 30 December 2026, by the user's instruction (Phase 3B).** Combinations may now be *explored* although no strategy has reached level 2. Two tracks are kept apart:
- **Exploratory:** correlations, conditions, combinations of strategies at any level. Every result carries this label.
- **Validated:** unchanged. A combination passes only through the levels of section 5. Smaller losses are not a profit.

Combinations are chosen with 2026 in view, so 2026 is development data for them. Only prices after their freeze date, from 1 January 2027 at the earliest, can validate them. Result of the first round: [PHASE3B_REPORT](results/PHASE3B_REPORT.md), nothing was frozen.
