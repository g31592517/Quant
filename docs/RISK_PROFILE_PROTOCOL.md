# Four risk profiles: protocol, fixed before any result

30 December 2026. This page covers the instruction "Addendum 3": risk profiles, position sizing and execution. It is committed before the first account is simulated. Later changes are listed at the end.

**What this phase is not.** The profiles decide how much money a trade may risk. They are not strategies. After Phase 3B no strategy earns money after costs, so no profile can be expected to earn money either. The question is how accounts *behave*. The earlier results with their own sizing stay as they are; nothing here replaces them.

**No orders.** Research and simulation only. No connection to MT5, no Expert Advisor, no demo test. Those need the user's approval first.

## 1. The profiles
Exactly as given, stored in `config/risk_profiles.toml` and nowhere else in the code.

| | A Capital protection | B Conservative growth | C Moderate growth | D Aggressive growth |
|---|---|---|---|---|
| Risk per setup | 0.25 % | 0.50 % | 0.75 % | 1.00 % |
| Combined open risk | 0.50 % | 1.00 % | 1.50 % | 2.00 % |
| Daily loss limit | 0.75 % | 1.50 % | 2.25 % | 3.00 % |
| Weekly loss limit | 1.50 % | 3.00 % | 4.50 % | 5.00 % |
| Largest fall from the peak | 4.00 % | 6.00 % | 8.00 % | 10.00 % |

These are limits, not guarantees: a price can jump past them.

- Risk budget = present equity x risk per setup, fixed at the opening. Open positions are not resized.
- **Day:** midnight to midnight on the broker's server clock. **Week:** from Monday 00:00 server time. The clock is measured from the data, as everywhere in this project.
- Loss = fall of the equity (closed and floating) from its value at the start of the day or week. A reached limit blocks **new** positions until the next day or week. Open positions stay with their strategy.
- **Largest fall:** once reached, no new position until a review. There is no automatic review, so in the main test the account stays closed to the end.
- Equity is looked at once an hour. Moves inside an hour are not seen.

## 2. What is one setup
| Strategy | Parent setup | Child orders |
|---|---|---|
| A1, A2 | one signal in one market | one |
| B5, B7 | one spread trade | two legs |
| B6 | one opening of a pair on one side and moment; if several monthly books open it together they share the budget | two legs per book |
| A3, C10 a to e | one rebalancing: the whole basket | one per currency or index; positions that continue are not traded again |
| C10f | one evening: all indices with a signal | one per index |

Every setup carries: strategy, rule, instruments, signal time, entry and exit method, risk budget, planned risk, child orders, sizes and one combined result. Wins are counted per setup.

## 3. Risk of a setup before it is opened
| Strategy | Kind | Measure |
|---|---|---|
| A2 | **stop of the strategy** | 2 x ATR to the stop, plus spread |
| A1 | **emergency stop of our version** | 10 daily volatilities, plus spread. The paper has none |
| B5, B7 | **loss limit of the strategy** | 7 % of the pair's capital, checked once a day, plus spreads. Not a guaranteed limit |
| B6, A3, C10, C10f | **estimate** | expected shortfall: mean loss of the worst 2.5 % of cases, 2.34 x volatility of the whole position x square root of the horizon, plus spreads. Volatility and correlation from the 250 days before |

Horizons for the estimate: B6 63 trading days (half of its window), A3 and C10 a, b 21, C10 c, d, e 5, C10f 1.
**An estimate is not a stop.** R is called *R from a stop* for A1, A2, B5, B7 and *R from a risk estimate* for the others. Swap is not part of the planned risk, because the holding time is unknown.

## 4. Size
Size of each leg = budget / risk of one unit, split as the strategy demands, **rounded down** to the volume step. Rejected, with the reason noted:
1. account closed after the largest fall, or day or week limit reached;
2. combined open risk used up (a setup may be reduced to what is left, never enlarged);
3. **smallest volume needs more than the budget** (any leg);
4. rounding would distort the ratio of the legs by more than 10 %;
5. margin of all positions above half of the equity (our choice);
6. above the largest volume.

A rejected setup is skipped as a whole. The next signals stay the same as in the old tests: *identical signals for every account*.

**Account forms**
| Form | Volumes | Status |
|---|---|---|
| Standard, USD | broker's values: smallest 0.01 lot, step 0.01 | measured |
| Cent, USC | 1 lot = 1/100 of a standard lot, smallest 0.01, for every instrument | **scenario.** Published descriptions of cent accounts say so for currencies; the contract values of this broker's cent account were not verified, for gold and indices neither. 10 USD appear as 1,000 USC; all calculations stay in USD |
| Without volume limits | none | theory, shows the profile alone. All five account sizes then give the same percentages |

Margin: 0.25 % of value for currencies and indices, 0.5 % for gold (measured on the six main markets), 2 % for silver and oil (assumption).

## 5. Main test
Every rule and market of the old tests: A1 and A2 per market (48), pairs per pair (6 rules x 14), C10f per index (6), and all 29 rules with all their markets on one account. That makes 167 units. **Each x 4 profiles x 5 account sizes (10, 20, 30, 40, 50 USD) x 3 account forms = 10,020 separate accounts.** All data from 2018 to 2026 without a break. Spread and swap as in the old tests, slippage and commission 0 as base; stress on the units per rule: spread 1.5, 2, 3; slippage 0.5 and 1 per side; swap 1.5; commission 7 USD per lot for .Z.

**Shared account:** the eight representatives of Phase 3B under one profile at a time (4 x 5 x 3 accounts). Each strategy may use at most one eighth of the combined open risk; what one does not use is **not** lent to another. Order at the same moment: fixed list A1, A2, A3, B5, B6, B7, C10, C10f.

**Accepted before use when** an account without limits and without rounding gives the same result per setup as the old test, apart from the listed small differences.

## 6. Later experiments, one change at a time
**Exits,** measured in R per setup, without account limits and rounding, against the original exit:
1. target at 1, 1.5, 2, 3 R; 2. a quarter or half closed at +1 R; 3. stop to the entry price plus costs after +1 R; 4. trailing 1 R behind the best price (for A2 this is 2 ATR). For the 15 rules without a stop also 5. a loss limit at -1 R.
One market: hourly high and low, the stop counts first, gaps fill at the open. Several legs: seen at an hourly close, filled one hour later. A closed setup is not reopened before the next one of the old test. 29 x 8 + 15 = **247 tests**, one family, Benjamini-Hochberg 10 % on the mean difference per setup (Newey-West, 10 lags, two-sided). A better exit is still no profit: that needs a mean above zero with p below 0.025.

**Reducing risk,** accounts without volume limits, 29 rules x 4 profiles: a) no account limits at all; b) half the risk after 3 losing setups in a row until the next win; c) risk falls in a straight line to one quarter as the largest fall comes near; d) five server days of pause after 3 losses in a row; e) an assumed review three months after the largest fall, which starts a new peak. Risk is never raised after a loss.

## 7. Execution layer
Written and tested without a broker: parent setups and child orders, central risk manager with a state file that survives a restart, emergency switch, simulated broker with partial fills and failures. **Rule for two legs:** the leg that is harder to trade first; the second leg is cut to what the first one got; if the second fails, the first is closed at once; if that fails too, all new risk is blocked and the position is reported as unhedged. Switched off by default.

## 8. What is reported
Everything of sections 15 and 17 of the instruction, per setup and per account, for all accounts. No profile is preferred before the comparison is complete. A profile can lose less by trading less; that is reported as exactly that.

## Changes after this commit
All before the first account was simulated.
1. A setup is refused if less than a quarter of its budget is left in the combined open risk. Without this rule tiny leftover positions would be opened (found by a test with artificial setups).
2. Contract of the S&P 500 index: contract size, swap and spread fit 1 USD per point and lot, the reported tick value says 10 USD. 1 is used. If 10 were right, the smallest position would be ten times as large and small accounts could trade it even less.
3. Smallest volumes of oil are 0.1 lot (WTI) and 1 lot (Brent), not 0.01.

**After the first run had started** (one of nine parts finished, looked at, thrown away):

4. **Error in the sizing.** When the volatility of a basket could not be measured, its risk was counted as almost zero instead of unknown, and the position became up to 70 times the equity. It was noticed because planned and real risk did not fit. Now an unmeasurable risk always means no trade, with a test. The volatility was missing because closing hours of two markets can differ; days are now matched by trading day. All accounts were run again.
