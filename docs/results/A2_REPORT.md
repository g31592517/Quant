# A2 trend following: verdict

30 December 2026. Tables: [data up to 2025](A2_seen.md), [2026](A2_holdout.md). Four fixed rules on six markets, daily bars, 24 tests, chosen before any result.

## Verdict: level 0, not to be developed further in this form
| | 2018-2025 | 2026, opened once |
|---|---|---|
| Trades | 807 | 127 |
| Tests that pass the decision test, with or without costs | **0 of 24** | **0 of 24** |
| Tests with a positive result | 7 | 7 |
| Mean result per trade before costs | about +0.01R | -0.09R |
| Mean result per trade after costs | **-0.15R** | **-0.17R** |

1. **There is no visible edge before costs.** Costs are not what spoils a good rule here.
2. **Overnight financing is the main cost, not the spread:** about 59,800 against 4,800 USD over all tests up to 2025.
3. **Good results did not last.** The Nasdaq was the best market up to 2025 and lost in 2026. EURUSD was the worst and became the best.
4. **The profit up to 2025 came from buying** (+0.13R), selling lost (-0.44R): that follows the general rise of gold and the Nasdaq rather than an ability to find trends. In 2026 it was the other way round.
5. The six markets together, equally weighted, lost slightly with three of four rules in 2026 and with all four before.

**What this does not say.** It does not refute the published study, which used 28 commodity futures over 48 years and lives from that breadth. A small true edge could also stay hidden here: with eight years a Sharpe ratio of about 0.7 is needed to be seen. The slow averages gave only 6 to 13 trades per market.

## Is the framework reliable? (criteria fixed in PHASE1_REPORT.md)
| | Criterion | Result |
|---|---|---|
| 1 | Data checks | passed: 0 errors, no gap over four days, broker's fees equal the cost model |
| 2 | No look into the future | passed |
| 3 | Chance looks like chance | the planned test **failed** (20 % false alarms) and was replaced before market data was used; the new one gives 2.3 % false profits, 2.5 % expected |
| 4 | An artificial trend is found; costs act exactly | passed |
| 5 | Expectancy times trades equals net profit | passed |
| 6 | Same trades as MT5's tester | gold, Donchian 20/10, 2019-2025: all 2,136 daily candles equal; all 60 MT5 trades found; 52 with the same exit. The other 8, and one additional Python trade, come from MT5's first fill two minutes after the open, which moves the stop a little. From MT5's own fills, 60 of 60 exits follow from the common rules |
| 7 | All results shown | passed |

Changes made on the way, all before 2026 was opened: costs scale with the price level (before any result); no fills before the market's opening hour (found by criterion 6; the 24 tests were repeated, 0 of 24 before and after).

## Limits
Fees are those of December 2026 applied to all years. The commission of the .Z group is unknown (0 assumed, 7 USD per lot tested). One rule on one market was compared with MT5, not all 24. 2026 is now used up for A2.
