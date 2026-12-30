# Pairs trading B5, B7, B6: verdict

30 December 2026. Tables: [to 2025](B5-B7_seen.md), [2026](B5-B7_holdout.md), [EURUSD/GBPUSD from 1994](B5_long_seen.md). Rules fixed beforehand: [M3_PROTOCOL](../M3_PROTOCOL.md).

## Verdict: level 0 for all three, none becomes a strategy in this form
Fixed list of 17 pairs, 14 with history. Results in percent of the capital given to the pairs, per year.

| | 2019-2025 before costs | 2019-2025 after costs | p | 2026 before costs | 2026 after costs | p |
|---|---|---|---|---|---|---|
| **B5** cointegration, published rule | -0.07 % | **-0.29 %** | 0.96 | +0.28 % | **-0.37 %** | 0.75 |
| **B7** Kalman, fitted speed | -0.03 % | **-0.13 %** | 0.67 | -0.14 % | **-0.56 %** | 0.87 |
| **B6** distance | +0.76 % | **-1.12 %** | 0.96 | +6.17 % | **+3.08 %** | 0.085 |
| **B6** cointegration | 0.00 % | **-0.39 %** | 0.95 | -0.03 % | **-2.45 %** | 0.92 |
| **B6** copula | +0.98 % | **-4.64 %** | 1.00 | +2.72 % | **-4.87 %** | 0.90 |

p: chance of a profit this large without any edge; 0.025 is needed.

1. **B5: no.** Only 15 of 245 windows pass the two cointegration tests (6 %; unrelated prices pass in about 2 %). These close relatives are rarely cointegrated over one year. 17 trades in seven years, mean -1.4 %. With all pairs traded, without the screen, it is worse: -2.6 % a year. EURUSD/GBPUSD on daily bars from 1994, without costs: Sharpe +0.17 to 2009, +0.07 from 2010, neither significant.
2. **B7 is not shown to be better than B5:** +0.16 % a year to 2025 (p = 0.28), -0.18 % in 2026, and it loses itself. The one-year memory behaves almost like B5. The likelihood always chose the fastest speed allowed (0.90): the filter then follows every move and trades one-day shocks instead of a lasting relation. That is a finding about these prices, not a tuned result.
3. **B6: only the distance method has something before costs.** After costs the copula comes last in both periods, as in the paper. It has the best result before costs to 2025 (p = 0.07) and by far the worst after costs, because it trades most.
4. **0 of 42 single-pair tests pass** in either period.

## What takes the money: financing, not the spread
Two legs mean two swaps, and at this broker almost no side earns any. Being long costs 6 to 8 % a year for the indices, 7 to 11 % for metals and 0 to 2.5 % for the currencies; being short oil costs 10 % (WTI) or 41 % (Brent). A distance trade to 2025 gained +0.49 % on average, paid 0.07 % spread and **1.15 % swap** in 55 days. A market-neutral strategy with weeks of holding cannot live on that. Shorter holding or futures would be needed; that is a different experiment.

## The distance method in 2026
It looks good and does not pass. For the record:
- After costs p = 0.085, so it fails before any correction. Before costs p = 0.004.
- **84 % of the net profit comes from Brent/WTI**, mostly March and April 2026. The same pair was the largest loser to 2025.
- The 63 trades contain 53 different openings; monthly portfolios overlap.
- All years together (description only): +1.4 % a year before costs, **-0.6 % after**.
- Recalculated with separately written code: equal in every month.

It is noted as the only pairs method worth a second look if cheaper financing ever becomes available.

## Limits
- **A small list of close relatives.** The papers choose 20 pairs from thousands of stocks; that choice is part of their method and cannot be reproduced here. B5 and B6 are not refuted.
- Seven years; the 14 pairs share 14 markets and overlap strongly, so they are far fewer than 14 independent bets. A Sharpe ratio below about 0.75 cannot be seen.
- Today's swaps in all years. For oil this is doubtful, so read "no swap" in the tables as well: B5 -0.08 %, B7 -0.06 %, distance +0.65 % a year to 2025, none significant.
- Dividend adjustments of the index CFDs are missing; small currency effects are left out.
- B7 is our own rule: the original paper was not accessible in full, the other source gives a filter but no trading rule.
- The two-leg fills were checked by hand calculation and artificial prices, not against MT5. The strategies fail, so this was not done; it would be required before any use.
- 2026 is used up for B5, B6 and B7.

## Checks
40 earlier and 9 new automatic tests. Unrelated artificial prices: 2.2 to 2.7 % false profits (2.5 % expected). Related artificial prices: every method earns. The Johansen statistic reproduces its tabulated 10 % and 5 % values.
