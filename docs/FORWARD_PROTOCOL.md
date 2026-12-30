# Forward record of the volatility-jump rule: protocol

Written on 30 December 2026, before any price of 2027 existed. It follows the decision in [A3-C10_REPORT](results/A3-C10_REPORT.md): the rule stays as it is, new prices decide.

## What is recorded
The rule C10f, unchanged, on six indices: S&P 500, Dow, Germany, France, United Kingdom (the main question) and Nasdaq (kept apart, the rule was found there).

- A day runs from 16:00 to 16:00 New York. Its variance is the sum of its squared hourly returns, without the hours 16, 17 and 18.
- **Signal:** variance divided by the mean of the 22 days before is above the 90 % quantile of that ratio over the 250 days before.
- **Side:** against the direction of the day. Entry at the first open after 16:00 New York, exit at 16:00 of the next trading day. No stop.
- **Costs:** the larger of the bar's spread and the spread used in the tests (scaled to price), and swap for real nights. One difference from the tests: the swap is the broker's rate noted on the day of the signal, not the rate of December 2026, because the real one is now known.
- Dividends are not included, as in the tests.

**No orders.** The program that fetches the prices contains no trade function, and automated trading is switched off in the terminal.

## How it runs
Every weekday at 16:10 New York the server fetches the hourly bars, adds what is new, notes the signals of the day and the results of the day before, and closes the terminal.

- Bars are kept as first seen. If the broker changes an old bar later, the change is noted and the first version stays in use.
- The distance between the broker's clock and New York is measured every week, as in the tests. In the week of 25 October 2026 the broker followed the European clock change for the first time; the same is likely from 14 to 28 March 2027.
- A day counts only when its bars reach 16:00 New York or a later bar exists, so that a slow download cannot create a false signal.
- Rows are only added, never rewritten. A signal noted after its entry time carries the mark `late`. It still counts, since rule and prices leave no room for choice, but the share of late rows is reported.
- **Counted:** signals of days that end on or after 1 January 2027. Everything before is marked `practice` and never counted.

## Decision, fixed now
**Question:** is the mean daily result of the five indices together (one fifth of the capital each, days without a trade = 0) above zero after costs? Newey-West with 10 lags, one-sided, exactly as in milestone 4.

**Two looks only:** with the results to 31 December 2027 and to 31 December 2028. Because there are two, each uses half of the usual limit: **p below 0.0125**.

| Outcome | Consequence |
|---|---|
| passed at either look | the rule is confirmed on blind data; next step is a comparison with MT5 and a demo, not live money |
| not passed by the end of 2028 | the rule is dropped |

- Between the looks the record shows counts and sums, for checking that it works. No decision, no change of the rule and no early stop follow from them.
- **What two years can show:** an effect as large as in 2026 (Sharpe about 2.5) would be found with a chance of about 60 % after one year and 90 % after two. An effect as small as up to 2025 (Sharpe about 0.6) would be found in only about one case in ten. "Not passed" then means "too small to rely on", not "proven to be zero".
- The European indices alone and the Nasdaq are reported as description only.
- At both looks the results are recalculated from the stored bars with the original test code. If the two differ, the original code decides and the difference is explained.

## Changes after this commit
- 30 December 2026, before any counted price: a trial replay of autumn 2026 showed that the second evening added all older days as practice rows. Corrected; the record starts with the last days before its first run. The rule, the costs and the decision are as first written. Replayed trades of 12 October to 13 November 2026: 20, all identical to the original code.
