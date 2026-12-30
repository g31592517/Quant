# Phase 3B: protocol, fixed before any new result

30 December 2026. Annual benchmark, market regimes, complementarity and portfolio experiments for the strategies already tested, and the measurements their reports still miss. This page is committed before the first new calculation. Later changes are listed at the end, with the reason.

**What was known when this was written:** all single results to 2025 and of 2026. So nothing here is a blind test of a strategy. New are only comparisons and combinations. **2026 becomes development data for every rule of this page.** Only prices from 1 January 2027 on can validate a combination.

**Looked at beforehand, no returns of new experiments:** how often each regime occurs, position sizes, first dates, yearly volatility of the existing series.

## 1. Two tracks
| Track | Allowed | Label |
|---|---|---|
| Exploratory | correlations, conditions, combinations of strategies at level 0 | exploratory, whatever the result |
| Validated | only what passes the levels of [VALIDATION](VALIDATION.md) | none exists today |

Three conclusions are kept apart: *better research*, *better diversification*, *proven profit*. Smaller losses are not a profit.

## 2. What is compared
| Strategy | Implementations | Representative in portfolios |
|---|---|---|
| A1 | 12, 6, 3, 1 months; six markets, equal weight | 12 months (main rule of M2) |
| A2 | SMA 20/100, SMA 50/200, Donchian 20/10, Donchian 55/20; six markets, equal weight | mean of the four, no main rule was named |
| A3 | 1, 3, 6, 9, 12 months | 1 month (main rule of M4) |
| B5 | published rule; without screening | published rule |
| B6 | distance, cointegration, copula | mean of the three, no main rule was named |
| B7 | fitted speed, one-year memory, both also without screening | fitted speed (main rule of M3) |
| C10 | a monthly residual, b monthly plain, c weekly residual, d weekly plain, e Nasdaq against S&P 500 | a (main rule of M4) |
| C10f | volatility-jump rule on five indices | itself, always marked as our own observation |

28 implementations, plus C10f on the Nasdaq, where it was found: shown, never used in a portfolio. The representative is the main rule named in the old protocols, **not the best result**. Not implemented and not shown as tested: A4, C8, C9, C11, D12. The line of A3 with TRY and RUB stays a warning and is not benchmarked.

## 3. Daily returns
- **Calendar:** New York trading days of EURUSD. A result dated on another day counts on the next calendar day. Days without a position are zero. Days before a rule can trade are missing, not zero.
- **Native view:** daily result divided by the capital of that rule, with its own sizing, compounded: equity(t) = equity(t-1) x (1 + r). The pairs, rankings and C10f were simulated on constant capital; compounding them assumes the size follows the equity.
- C10f days end at 16:00 New York, all others at 17:00. This hour of difference remains.
- **Normalised view:** the native return times one factor, set at the first day of each month from earlier days only: 10 % yearly volatility divided by the larger of (volatility of the last 126 days, half the volatility since the start). No result before 126 days of history from the first position. Gross positions after scaling at most 6 times the capital. Changing the factor costs half a spread on the value changed.
- Annual return = last equity of the year / last equity of the year before - 1. The sum of daily returns is given separately. 2018 and first years are marked as incomplete, 2026 ends on 30 December.
- Gross = the same rules run without spread and swap.
- Sharpe and Sortino: daily, zero days included, times the square root of 252; not given for fewer than 60 days or fewer than 10 days with a result. Costs as a share of the gross result only if that is positive.
- No overall ranking. Four separate leaderboards per year: return, Sharpe, drawdown, and consistency over all years.

## 4. Missing measurements (Part 1)
| Measurement | How |
|---|---|
| Profit factor, streaks, average win and loss | pairs: per trade; rankings: per rebalancing period (the whole basket is one event); C10f: per evening, all indices together, and per case |
| Holding time of A3 and C10 | days a currency stays on the same side |
| Largest move for and against (MFE, MAE) | pairs: hourly closes of both legs, no costs; rankings: daily closes inside a period; C10f: hourly closes |
| Buy against sell | pairs: spread bought or sold; rankings: the bought and the sold half run apart with unchanged code, which adds up exactly |
| Volatility and regime | section 5 |
| Slippage 0.5 and 1 spread per side | B, A3, C10: equals 2 and 3 times the spread, because every side pays half a spread; for pairs this is nearly exact |
| Swap x1.5 | rerun of unchanged code |
| Deflated Sharpe | the best variant of a strategy against all its trials (markets, pairs and rules) |
| PBO | 16 blocks; needs 10 variants. Pairs: 42 single-pair tests; A3 and C10 a to e together: 10 rules. A1 and A2: exists |
| Skew | daily returns |
| Monte Carlo | order of trades shuffled 10,000 times, drawdown only: median, 95 % value, place of the real one. Proves no edge |
| **Walk-forward** | No parameter was ever fitted, so there is nothing to refit. What can be tested: *choosing a variant by its past*. Each January the variant with the best Sharpe ratio so far is held for the year, 2020 to 2026. This is judged against the mean of the variants |

## 5. Regimes
Per market and day, from closed bars only; the state at one close is compared with the return of the **next** day. Four dimensions, reported separately and not merged into one label:

| Dimension | Measure | States |
|---|---|---|
| Trend | distance of the close from its 100-day mean, in 20-day ATR (already used for A1, A2) | trending from 3 on, else ranging |
| Volatility | ATR(20) / close, rank in the past 250 days (already used) | thirds: high, middle, low |
| Change of volatility | mean range of 5 days / mean range of the 20 days before, rank in the past 250 days | thirds: expansion, steady, contraction |
| Memory | variance of 5-day moves / 5 x variance of daily moves over 120 days, rank in the past 250 days | thirds: continuation, neutral, reversal-prone |

A strategy sees the state of **its own markets**: trending if at least half of them trend; otherwise the mean of the markets' ranks, ranked again. Trades take the state at their decision.

- **Reported per strategy and state:** days, days with a position, trades, mean and sum of the net result, win rate, profit factor, Sharpe, drawdown inside the state, 95 % interval.
- **Test:** is the mean daily result inside the state different from the rest? Newey-West, 10 lags, two-sided, to 31 December 2025. One family: all implementations x 11 states, Benjamini-Hochberg 10 %.
- **Enough data:** at least 120 days with a position in at least 3 years, else "too few" and no conclusion.
- **Repeated:** the difference has the same sign in at least two thirds of the years with 20 days or more on both sides, and in 2026.
- A state is called a *conditional strength* only if the test passes, it is repeated **and** the net result inside the state is above zero. "Loses less there" is reported as exactly that.

## 6. Complementarity
On the synchronised daily net returns, days on which both can trade: Pearson, Spearman, rolling 126 days (range), correlation on days when at least one loses, correlation of the drawdown series, share of days and months lost together against the share expected by chance, result of one while the other is in the deepest quarter of its drawdowns. Correlation is also given for the days on which **both hold a position**, to see whether a low figure only means "rarely in the market".

A pair is a **candidate** if all hold: correlation at most 0.20, also on days when both hold a position; at least 250 such days; losing months together no more often than chance plus 5 points; and the equal-risk pair has a better Sharpe ratio than both parts in 2020 to 2022 **and** in 2023 to 2025. It is **supported** only if the gain in Sharpe over the better part passes a block bootstrap test (one-sided) after correction over the 28 pairs. It is **profitable** only if section 8 says so.

## 7. Portfolios: full list and parameters
| Sets | S7: the seven published strategies. S8: S7 and C10f |
|---|---|
| EC equal capital | each member the same share of the capital, native size; restored monthly |
| **ER equal risk, the baseline** | the same risk budget each; volatility from all past days since the start (at least 126) |
| IV inverse volatility | weights 1/volatility of the last 63 days |
| CA correlation-aware | equal risk contributions; covariance of the last 252 days, correlations halved and those below zero set to zero ([RISK](RISK.md): hedges are not trusted) |
| RG1 regime by theory | ER, but A1, A2, A3 only while their markets trend and B5, B6, B7, C10 only while theirs range; C10f always. A missing member's budget is not given to others |
| RG2 regime by experience | ER, but a member is held only if its mean result in the present trend state has been above zero so far (at least 120 such days) |

These are 12 portfolios. Further: **ALL28** (every implementation, equal risk inside a strategy, then equal risk over S8), **WF** (each January the one of the 12 with the best Sharpe ratio so far), and three votes:

| Vote | Rule |
|---|---|
| V1 trend, six markets | the 8 rules of A1 and A2; position if at least 4 more rules point one way than the other; market size 1/6 x 10 % / volatility of 126 days, at most 1 |
| V2 currencies | the 5 look-backs of A3; a currency is held if at least 3 agree; equal weights, gross value 2 |
| V3 pairs | the three pair methods without screening (B5, B7 fitted, B7 one-year); held if at least 2 agree; 1/14 of the capital each |

Votes use positions held at one close and trade on the next day. They are compared with the plain mean of the same rules.

**Pairs of strategies:** all 28 combinations of the eight representatives, equal risk.

**17 portfolios and 28 pairs = 45 configurations. No other one is run; failed ones stay.**

| Parameter | Value |
|---|---|
| Capital | 100,000 USD, one account, volumes not rounded |
| Risk target | 10 % yearly volatility, estimated without correlation for ER, IV, RG and with it for CA; EC has none |
| Rebalancing | first trading day of the month, data to the day before |
| Largest volatility estimate correction | estimates never below half the member's volatility since the start |
| Gross exposure | at most 6 x capital, all markets added without netting |
| One market | net at most 1.5 x capital over all strategies |
| Limits | checked daily on the positions of the evening before; the whole portfolio is scaled down |
| Margin | 0.25 % of value for currencies and indices, 0.5 % for gold (measured); silver and oil 2 % (assumption); report the peak |
| Spread, swap | as in every single test; each strategy pays its own, opposite positions are not netted |
| Resizing | half a spread on the value changed |
| Slippage, commission | base 0; stress: slippage 0.5 and 1 spread per side, swap x1.5. Modelled, not real |
| Period | from January 2020; a member joins when it has its history (C10a in 2021) |

## 8. Decision
- Mean daily net return, Newey-West 10 lags, one-sided 2.5 %, to 31 December 2025. Benjamini-Hochberg 10 % in two families: 17 portfolios, 28 pairs. DSR with all 45 trials plus the 28 implementations; PBO over the 17 portfolios.
- **Diversification helps** if a portfolio beats ER **and** the best single member in Sharpe ratio, in both halves (2020-2022, 2023-2025), with bootstrap p below 0.025 for the difference to ER.
- **Profitable** (level 2) needs the corrected test on net returns and a positive result at 1.5 times the spread. **Validated** needs data from 2027.
- 2026 is shown next to it as a used year, never as a holdout.
- Contributions of every member are listed. A portfolio whose profit comes from C10f alone is reported so.
- Calibration before use: the whole chain on artificial members without any mean (same volatility and correlation, dates shuffled in blocks): share of false profits near 2.5 %. Look-ahead: cutting off later data must not change an earlier regime or weight.
- Key figures are recalculated with separately written code.

## 9. Forward rule
If a combination deserves it, one configuration is frozen with its hash and date in the register and in the report. Nothing before the freeze date counts. No date has to be met. If none deserves it, none is frozen.

## 10. Final classes
| Class | Condition |
|---|---|
| Validated | level 3 or more |
| Exploratory, worth following | passes a test of this page after correction, or a rule already followed forward |
| Inconclusive | the 95 % interval of the yearly result still contains a useful profit (Sharpe 0.5) |
| Rejected in this form | the interval excludes a Sharpe ratio of 0.5 after costs, or no repeated characteristic |

## Changes after this commit
1. **Stricter limit for two methods, before any portfolio was calculated.** Calibration on 330 artificial sets without any edge (real days in blocks of 20, mean removed): false profits 0.3 % for equal capital, 3.0 % for equal risk, 1.5 % for a pair, but **6.4 % for inverse volatility and 5.2 % for correlation-aware** (2.5 % expected, standard error 0.9). With single days instead of blocks 3.9 % and 4.2 %: part of the excess is a real link between quiet times and later results that the blocks keep, part is a lenient test. IV and CA therefore need **p below 0.01** instead of 0.025. Figures: `experiments/calibration_portfolio_*.json`.
2. Positions of the rankings are stored in the direction of the symbol (USDJPY bought, not yen owned), as for A1 and A2. Otherwise the limit per market would have added opposite positions. Corrected before any portfolio was calculated.
