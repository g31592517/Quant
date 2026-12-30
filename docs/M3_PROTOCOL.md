# Milestone 3: protocol, fixed before any result

30 December 2026. Pairs trading: B5 cointegration, B7 Kalman filter against it, B6 distance / cointegration / copula. This page is committed before the first test on market data. Later changes are listed at the end, with the reason.

## The list of pairs
Three pairs were named in Phase 1: USA100/USA500, USA100/USA30, EURUSD/GBPUSD. The papers, however, *choose* from many pairs (1,225 in B5, millions in B6), and B6 has nothing to compare with three. The list is therefore extended now, by one rule only: **markets of the same kind at this broker**, every combination inside a group.

| Group | Markets | Pairs |
|---|---|---|
| US indices | USA100, USA500, USA30, USA2000 | 6 |
| European indices | GER40, FRA40, UK100 | 3 |
| Currencies against USD | EURUSD, GBPUSD, AUDUSD, NZDUSD | 6 |
| Metals | XAUUSD, XAGUSD | 1 |
| Oil | UKOIL.S, USOIL.S | 1 |

17 pairs, not 17 independent ones: the six US pairs come from four markets. The three pairs of Phase 1 are also shown alone.

## Common rules
- Hourly bars from 2018, or from the first bar the broker has. One decision a day at the last common hourly close before 17:00 New York; both legs fill at the same next common open.
- Costs: spread of both legs (at least today's), swap of both legs on real nights. Swap and spread scale with the price.
- Position: gross value 2 per unit of capital (about one long, one short, as in the papers), not rebalanced. Results in percent of the capital given to a pair. **Committed capital:** pairs that are not traded count as zero.
- Formation 250 trading days, always before the trading window. Open positions are closed at the end of a window.
- After a stop or a time exit the same side opens again only when the normal exit condition has been met in between. (The papers do not say; without it the trade would reopen the next day.)
- Stops are checked once a day at the close, as in the paper with its daily closes.

## The strategies
| | B5 Caldeira and Moura (2013) | B7 Kalman filter | B6 Rad, Low and Faff (2016) |
|---|---|---|---|
| Relation | log A = a + b log B by regression | the same, but a and b drift; one-step forecast error, noise learned from the data | three methods: normalised prices; regression; copula of daily returns |
| Trading window | 4 months | 4 months | 6 months, a new portfolio every month |
| Which pairs | Engle-Granger t < -3.38 **and** Johansen trace > 13.43 | the same as B5 | the 5 closest pairs (least squared distance); cointegration: the 5 closest that pass Engle-Granger |
| Open | z beyond 2 or -2 | the same | distance, cointegration: beyond 2; copula: mispricing sums beyond 0.5 and -0.5 |
| Close | short z < 0.75, long z > -0.50 | forecast error crosses zero | back at zero; copula: both sums back at zero |
| Stop, time limit | 7 %, 50 days | the same | none |

- **B5** published values throughout. "Without screening" (all pairs in all windows) is shown as well: it tells whether the test for cointegration helps.
- **B7** is **our own rule**. Elliott, van der Hoek and Malcolm (2005) was not accessible in full; Triantafyllopoulos and Montana (2011, arXiv 0808.1710v3) was read in full: it gives the filter equations but no trading rule and no trading results, and filters the spread, not the hedge ratio. Two speeds, both fixed now: (a) **fitted**, the discount factor with the highest likelihood in the formation year, out of 0.90, 0.95, 0.97, 0.98, 0.99, 0.995, 0.998, 1; (b) **one-year memory**, discount 1 - 1/250, close to B5's window.
- **B6** differences: 5 nominated pairs instead of 20; four marginal laws (extreme value, logistic, normal, Gumbel) and five copulas (Clayton, Gumbel, both rotated, Student-t) by AIC. The cointegration version uses its paper's rules, so it is not B5 again.

## Decision
| | Main question | Test |
|---|---|---|
| B5 | Does the published rule earn money on the 17 pairs, after costs? | mean daily result of the equally weighted list, Newey-West 10 lags, one-sided 2.5 % |
| B7 | Is the moving relation better than the fixed one? | daily difference B7 (fitted) minus B5, after costs, same test. "Better" also needs a positive result of its own |
| B6 | Does one of the three methods earn money after costs? | the same test for each of the three, Benjamini-Hochberg 10 % |

- Single pairs without screening: one family of 17 per strategy (B5, B7 fitted, B7 slow), Benjamini-Hochberg 10 %.
- Block "seen": to 31 December 2025. 2026 is opened once, after these results are committed, with unchanged code. Trading windows start in January, so no position crosses the boundary.
- **One look further back, without costs:** EURUSD/GBPUSD, B5 without screening, daily bars from June 1993, to 2009 and 2010 to 2025. For A1 the long history was the most informative test.

## Checked before use
Trade by hand including both spreads and swaps; trades add up to the daily results; no method uses later prices; copula formulas against numerical integration; the two cointegration tests against their tabulated error rates; artificial unrelated prices (false profits) and artificial related prices (must earn): `scripts/pairs_check.py`.

## Known limits
Index CFDs fall on ex-dividend days; the broker's dividend adjustments are not in the data. The gain of a leg quoted in EUR or GBP is taken as a share of its value; the small currency effect on the gain is left out. No stocks: the broker lists about 150, but only those that exist today.

## Changes after this commit
1. Before any market result, no rule changed. **USA2000 has no history before August 2026** at this broker: its three pairs drop out, 14 of 17 remain. GER40 starts in November 2021, FRA40 has hourly bars from 2021. Usable windows start one year later.
2. Calibration: on unrelated artificial prices 2.2 to 2.7 % false profits in 450 runs of three rules (2.5 % expected). On related prices every method earns; the copula method is the weakest (`experiments/calibration_pairs.json`).
3. Known before the run: holding Brent (UKOIL.S) short costs 41 % a year at today's swap, WTI 10 %. Such oil swaps change with the futures curve, so today's value is doubtful for earlier years; the column "no swap" shows its weight.
