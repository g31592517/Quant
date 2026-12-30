# A3 currency momentum and C10 short-term reversal: verdict

30 December 2026. Tables: [to 2025](A3-C10_seen.md), [2026](A3-C10_holdout.md), long history [to 2025](A3-C10_long_seen.md) and [2026](A3-C10_long_holdout.md). Rules fixed beforehand: [M4_PROTOCOL](../M4_PROTOCOL.md).

## Verdict
| | Verdict | |
|---|---|---|
| **A3** ranking of 19 currencies | **no**, level 0 | loses even before costs |
| **C10** reversal of currencies and of Nasdaq against S&P 500 | **no**, level 0 | a small gain before costs to 2025, far below the costs, gone in 2026 |
| **C10f** day after a volatility jump, stock indices | **not proven, but the first rule worth following further** | missed the test to 2025 narrowly, passed it in 2026 |

## A3: buying the strongest and selling the weakest currencies
Results in percent of the capital a year; three currencies bought, three sold.

| Past months | To 2025 before costs | To 2025 after costs | 2026 after costs |
|---|---|---|---|
| **1 (main)** | -4.8 % | **-9.8 %** (p = 1.00) | **-7.5 %** (p = 0.93) |
| 3 | -2.8 % | -7.1 % | -3.2 % |
| 6 | -1.5 % | -5.9 % | -2.6 % |
| 9 | -0.9 % | -5.4 % | -2.7 % |
| 12 | +1.1 % | -3.2 % | -5.5 % |

- Swap takes 3.4 to 3.8 % a year, spread 0.7 to 1.8 %.
- **Long history without costs:** MOM 1/1 has a Sharpe ratio of +0.06 to 2009 and **-0.52 from 2010 to 2025**. The paper's effect is not visible even in its own years. That is a weak test: only 6 to 8 currencies existed in the data then, one bought and one sold, against up to 48 in the paper.
- The mirror image (buying the losers) is C10b: also no profit after costs.

## C10: selling winners and buying losers
| | To 2025 before costs | To 2025 after costs | 2026 after costs |
|---|---|---|---|
| **a monthly residual (main)** | +3.3 % (p = 0.10) | **-1.9 %** | **-8.7 %** |
| c weekly residual | +1.1 % | -9.7 % | -12.4 % |
| d weekly plain | +3.4 % (p = 0.14) | -7.3 % | -10.6 % |
| e Nasdaq against S&P 500 | -1.1 % | -2.8 % | -5.9 % |

Weekly trading pays 7 to 8 % a year in spread alone. Taking out the common dollar move does not help reliably. The paper's idea does not transfer to currencies here; nothing is said about stocks.

## C10f: the day after a volatility jump
Rule unchanged from milestone 2: when a day's variance over its 22-day mean lies in the top 10 % of the past year, take the opposite side of that day until the next day's close (16:00 New York).

| After costs, per case | To 2025 | 2026 |
|---|---|---|
| Nasdaq (rule was found here) | 186 cases, +0.44 % | 24 cases, +0.62 % |
| S&P 500 | 179, +0.28 % | 22, +0.62 % |
| Dow | 183, +0.29 % | 27, +0.32 % |
| Germany | 90, +0.19 % | 28, +0.40 % |
| France | 104, +0.06 % | 28, +0.55 % |
| United Kingdom | 184, -0.02 % | 28, +0.44 % |
| **Main question: the five new indices together** | Sharpe +0.60, **p = 0.049: not passed** | Sharpe +2.47, **p = 0.001: passed** |
| The three European ones alone | p = 0.29 | p < 0.001 |

**Attempts to break it** (`scripts/jump_checks.py`, written separately):
| | To 2025 | 2026 |
|---|---|---|
| Recalculated with other code | identical | identical |
| Sum of the five, capital share 1/5 each | +24.3 % | +12.2 % |
| Without the best 1 / 3 / 5 days | +16.1 / +7.2 / +2.3 % | +9.6 / +5.8 / +2.8 % |
| Entry one / three hours later | +31.8 / +32.7 % | +13.0 / +12.5 % |
| Spread three / ten times as large | +19.3 / +1.9 % | +11.3 / +8.4 % |
| Random sign per day, one-sided | p = 0.050 | p = 0.005 |
| General rise of the market removed | almost unchanged | almost unchanged |

**Why it is not accepted yet**
1. To 2025 it missed the limit that was fixed beforehand (0.025).
2. **2026 was not a blind test.** The rule had already been opened on the Nasdaq for 2026 in milestone 2, with a positive result, before the five indices were chosen. Indices move together, above all the American ones. The European ones are less affected but not independent.
3. 133 cases of 2026 fall on only 57 days: one year, one kind of market.
4. To 2025 the profit is uneven: 2020 and 2025 bring most of it (March 2020 and April 2025 above all) and 2021 a good part, while 2019, 2023 and 2024 lost slightly.
5. It often buys after sharp falls, without a stop. In a crash that goes on it loses day after day; 9 March 2020 alone cost 3.2 %.
6. It is our own observation, not a published strategy, and its fills were not compared with MT5.

**Decision:** no change of the rule, no search for better parameters. New prices from 1 January 2027 decide. With about 57 days a year, one year can confirm or refute an effect of the size seen in 2026, not one of the size seen to 2025.

## Reliability
- 57 automatic tests pass. Artificial currencies without any effect: 2.5 % false profits, as expected.
- One error was found by recalculation and corrected before 2026 was opened: orders without a price on 2 January 2023 were skipped for a month instead of a day. The verdict was the same before and after.
- At least today's spreads are used in all years. Several smaller currencies cost much less before 2024, so the cost figures of A3 and C10 a to d are too high for early years; the results before costs do not depend on it.
- TRY and RUB are left out because they cannot be opened today. With them, before costs, MOM 1/1 looks better (+3.4 % a year to 2025): that is the fall of the lira, whose interest (about 30 % a year today) is not in a price.
- 2026 is used up for A3 and C10.
