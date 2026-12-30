# Phase 3B: comparison, market regimes and combinations

30 December 2026. Rules fixed beforehand: [M5_3B_PROTOCOL](../M5_3B_PROTOCOL.md). **Everything in this report is exploratory.** The costs are modelled, not real fills. 2026 was open before this phase began and counts as development data from now on.

## Short answer
**No strategy and no combination has been shown to earn money after costs.** Seven published strategies in 27 variants, 17 portfolios and 28 pairs of strategies were compared. The strategies do differ from each other. But what they have in common is that costs are larger than their gains, and mixing cannot remove that.

### Question 1: Which strategies have demonstrated profitability?
**None of the seven.**

| Kind of evidence | Strategies |
|---|---|
| Above zero over all years to 2025, after costs | none of the 27 published variants |
| Statistically significant after correction | none |
| Steady over the years | none; the best published variants were above zero in 2 of 6 or 7 complete years |
| Confirmed on data not seen before | none |

Our own volatility-jump rule (C10f) is the only one above zero: Sharpe ratio +0.60 to 2025 (p = 0.049, 0.025 needed) and +2.46 in 2026, which was not a blind test. Counting the 216 tests among which it was found, the chance that it is more than luck is 14 % by the deflated Sharpe ratio (95 % needed). **Not proven.** The daily record from January 2027 decides.

### Question 2: Which strategies have distinct strengths, even without a profit?
| Finding | How sure |
|---|---|
| Trend rules (A1, A2) move slightly against the pairs and reversal rules (B5, B6, C10): correlation -0.04 to -0.26 to 2025, and again below zero in 2026 | repeated, but small, and both sides lose |
| A3 and C10a are nearly mirror images (-0.65): one buys what the other sells | certain, and useless: together they pay two sets of costs |
| A1 and A2 are to a large part the same bet (+0.54) | certain |
| B7 looks unrelated to everything (-0.10 to +0.22), and so does B5 except towards B6 (+0.38), partly because both hold a position on one day in five or fewer. On the days when B7 and C10f are both in the market the figure is +0.49 | certain; "low correlation" is here partly "not there" |
| C10f earned while others were in their deep drawdowns (+3 % to +13 % a year) | true, but it earned in other times, too; it is no special protection |
| Behaviour in market regimes | **no confirmed strength:** 0 of 282 usable cells pass. 32 have p below 0.05 where 14 would be expected by chance |

One regime result is worth a warning. The trend rule *Donchian 55/20* did better while markets were **not** trending (p = 0.004, in 7 of 8 years), the opposite of what its name promises. In 2026 it was the other way round.

### Question 3: Can the differences be used to build a stronger system?
**No, not with these strategies at these costs.**

- **0 of 17 portfolios** are above zero after costs. The four pairs above zero all contain C10f, and all four are worse than C10f alone.
- Mixing does lower the swings. But when every part loses a little, a smoother mix only loses more reliably: the equal-risk mix of the seven has a Sharpe ratio of -1.59, worse than six of its seven parts.
- **Before costs the same mix gains about 1.4 % a year, after costs it loses 15.2 %.** The strategies must be enlarged 1.3 to 27 times to reach a comparable risk, and spread and swap grow with them.
- Weights by volatility or correlation do not beat equal risk (p = 0.98 and 0.95 for S7).
- Switching strategies off by experience (RG2) loses least among the mixes because it holds almost nothing, not because it finds good times.
- Voting among similar rules loses less than their mean in all three cases, again without a profit.

**Three separate conclusions**
| | |
|---|---|
| Better research | yes: one comparable data set, all missing measurements, conditions and combinations tested |
| Better diversification | partly: lower swings, no better Sharpe ratio than the best part in any of 12 mixes |
| Proven profit | **none** |

## Final classes
Rule fixed beforehand. Every single line: [M5_CLASSES](M5_CLASSES.md).

| Class | Members |
|---|---|
| 1. Kept because of a proven own profit | none |
| 2. Worth following | **C10f**, already followed forward without orders |
| 3. Might add diversification | A1 or A2 against B6 or C10, **only if both sides first stop losing**, for example with cheaper financing |
| 4. No useful, repeated property: rejected in this form | A3 (all five), B5 (both), B6 (all three), B7 (all four), C10 a to e, A1 with 6, 3 and 1 months, A2 with SMA 50/200 and both Donchian rules |
| 5. Combinations that truly improve | none |
| 6. Inconclusive, needs other data | A1 with 12 months, A2 with SMA 20/100, the trend vote V1, S8 with RG2, most pairs with C10f |

"Rejected in this form" means: on this broker's instruments, with its costs, a useful profit (Sharpe ratio 0.5) is excluded with 95 % confidence. It does not refute the published studies.

## Profile of every strategy
Normalised: brought to 10 % volatility a year, so the figures can be compared. Years: best and worst complete year.

| | Strength | Weakness | Environment | Complements | Next step |
|---|---|---|---|---|---|
| **A1** momentum | few parameters, small spread cost; buying earned a little to 2025 (+0.02R a trade) | swap; selling lost to 2025, buying lost in 2026. 2022 +10.9 %, 2020 -9.5 % | weakest in reversal-prone markets (p = 0.026, does not pass) | mildly against B6, C10 | keep as reference; needs more markets, not more tuning |
| **A2** trend | a few large wins (1.3 to 5.5 R on average) | wins only 10 to 32 % of its trades, up to 18 losses in a row, swap | better in ranging than in trending markets to 2025, reversed in 2026 | against B5, B6, C10 | keep SMA 20/100 as reference |
| **A3** currency ranking | none found | loses before costs; largest fall 67 % | worst while currencies trend (p = 0.045, does not pass) | mirror of C10 | retire |
| **B5** cointegration | small market risk | trades 2 to 3 times a year; the sold spread lost most | too few trades for any statement | hardly in the market | retire |
| **B6** distance, copula, cointegration | distance gains before costs; 2026 +32 % | swap of two legs for about 77 days; that 2026 came mostly from the oil pair | none confirmed | with B5 +0.38 | distance only with cheaper financing; retire the other two |
| **B7** Kalman | short holding, small swap | rare large losses (skew -4.9) | too few trades | with C10f when both hold +0.49 | retire |
| **C10** residual reversal | small gain before costs to 2025 | spread and swap several times the gain | none confirmed | mirror of A3 | retire for currencies |
| **C10f** volatility jump (own) | profit factor 1.4, large wins against small losses (skew +6.6), few costs | buys into falls without a stop; result depends on few days; uneven years (2019, 2023, 2024 below zero) | more in trending and expanding markets, not confirmed | unrelated to most | unchanged, forward record |

## Does past success of a variant or year say anything?
- Taking each January the variant that had been best so far earned money in none of the seven strategies.
- The order of the rules in one year says little about the next: rank correlation between -0.46 and +0.46.
- Chance that the best variant was luck: 57 % for A3 and C10 together, 81 % for A1. For single pairs 12 %: there the *losers* are stable, not the winners.

## Which rule goes to the forward test?
**None of the combinations.** None deserves it, and the protocol sets no date by which one must be chosen. The first prospective test therefore remains the volatility-jump rule alone, frozen on 30 December 2026 in [FORWARD_PROTOCOL](../FORWARD_PROTOCOL.md). A combination chosen later may use only prices after its own freeze date.

## How reliable is this?
- Every stored day of the old tests was reproduced by the unchanged code before anything was added.
- Key figures recalculated with separately written code, among them both baseline portfolios day by day: no difference.
- Look-ahead: cutting off or spoiling later data changes no earlier regime, weight or choice.
- **Artificial strategies without any edge:** equal capital 0.3 %, equal risk 3.0 %, pairs 1.5 % false profits (2.5 % expected). Inverse volatility 6.4 % and correlation-aware 5.2 % were too lenient; their limit was tightened to p below 0.01 before the first portfolio was calculated. No result comes near either limit.
- 319 regime tests, 45 combinations and all failed ones are kept. Register: entries `M5|...`.

## Limits
- Today's fees in all years; the commission of the currency group is unknown and slippage is assumed. Both can only make the results worse.
- Six to seven years. A Sharpe ratio below about 0.7 cannot be told apart from zero.
- The strategies share markets, so 27 variants are far fewer than 27 independent experiments.
- Enlarging a rarely trading strategy to 10 % volatility leads to large single positions. The limits (6 times the capital, 1.5 times per market) cut the equal-risk mix on 15 % of the days.
- Results are combined from separate backtests on one account. Real netting of opposite positions could save part of the swap; it would not close a gap of this size.

## Where everything is
| Content asked for (Addendum 2, section 9) | Where |
|---|---|
| 1. Annual tables | [M5_BENCHMARK](M5_BENCHMARK.md), `results/m5_annual.csv` |
| 2. Strategy against regime | [M5_REGIMES](M5_REGIMES.md), `results/m5_regimes.csv` |
| 3. Synchronised daily returns | `results/m5_returns.csv`, `results/m5_normalised.csv` |
| 4. Return and drawdown correlations | [M5_PORTFOLIOS](M5_PORTFOLIOS.md), section 1 |
| 5. Conditional results, losing together | M5_PORTFOLIOS, section 2 |
| 6. Portfolio results | M5_PORTFOLIOS, sections 5 to 9 |
| 7. Comparison with members and baseline | M5_PORTFOLIOS, sections 3 to 5 |
| 8. Measurements and what is unavailable | [M5_MEASUREMENTS](M5_MEASUREMENTS.md) |
| 9. Strengths, weaknesses, complements | above |
| 10. Final classes | [M5_CLASSES](M5_CLASSES.md) |

Open questions: real commission and slippage; whether cheaper financing (futures) turns the distance method or the trend rules around; whether C10f holds on new prices; the five strategies without data.
