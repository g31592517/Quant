# A1 time-series momentum: verdict

30 December 2026. Tables: traded form [to 2025](A1_seen.md) and [2026](A1_holdout.md); paper form on the long history [to 2025](A1_long_seen.md) and [2026](A1_long_holdout.md). Rules fixed beforehand: [M2_PROTOCOL](../M2_PROTOCOL.md).

## Verdict: level 0, not to be developed further in this form
**The effect of the paper is visible in the paper's years and gone afterwards.**

| Main question: 12 months look-back, equal weight, one-sided p | Return a year | Sharpe | p |
|---|---|---|---|
| Currency pairs to 2009, inside the paper's own sample, no costs | +21.7 % | **+0.51** | **0.001** |
| Currency pairs 2010 to 2025, no costs | -0.9 % | **-0.03** | 0.55 |
| Currency pairs 2026, no costs | -2.4 % | -0.10 | 0.60 |
| Six markets 2018 to 2025, before costs | +0.08 % | +0.19 | 0.28 |
| **Six markets 2018 to 2025, after costs** | **-0.09 %** | **-0.22** | **0.75** |
| Six markets 2026, after costs | -0.17 % | -0.44 | 0.67 |

(The first three lines use the paper's 40 % volatility per market, the others 0.5 % risk to a far stop, hence the different size of the returns. Sharpe ratios can be compared.)

1. **Traded form: 0 of 24 single tests pass**, neither to 2025 (2,076 trades, -0.02R after costs, +0.01R before) nor in 2026 (264 trades, -0.05R after costs, -0.02R before). 10 of 24 are positive in both blocks, no more than chance.
2. **Swap decides:** 30,700 USD against 4,200 USD spread over all tests to 2025. It is larger than the gain before costs (11,000 USD).
3. **The gain to 2025 came from buying** (+0.02R; selling -0.09R): gold and the Nasdaq rose. In 2026 it was the reverse. A2 showed the same.
4. The other look-backs agree: clearly positive to 2009, none significant from 2010 on.

## What this means
- The code can find the effect where the paper found it. The missing profit since 2010 is therefore not a sign of a broken test.
- Effects often shrink after publication or after more money follows them; this fits, but we did not test the cause.
- Caution: the difference between the two periods is itself not beyond doubt (0.51 against -0.03, about 1.8 standard errors). 16 years detect a Sharpe ratio of about 0.5, not 0.2.
- It does not refute the paper: 58 futures with bonds and commodities, against four pairs or six markets here.

## Limits
- Price changes only. Interest is missing in the signal and in the long test; for currencies it can be several percent a year.
- The history before 1999 has no real euro, the broker's series must be calculated. In the 1970s many bars are flat (USDJPY 27 % over the whole series): results of those years are less reliable, above all with short look-backs.
- Usable daily data: EURUSD from January 1971, USDJPY from September 1971, USDCAD from May 1993, GBPUSD from June 1993.
- Today's fees in all years; volumes not rounded; the signals of A1 were not compared with MT5 separately, the engine is the one checked with A2.
- 93 of 2,076 trades to 2025 ended at the emergency stop, which the paper does not have.
- One label error (a month whose last day has no price) was corrected before the long test gave its first result.
- 2026 is used up for A1.
