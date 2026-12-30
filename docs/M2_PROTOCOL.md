# Milestone 2: protocol, fixed before any result

30 December 2026. A1 time-series momentum and the hypotheses H1 to H7. This page is committed before the first test on market data. Later changes are listed at the end, with the reason.

## A1 Time-series momentum
Source read in full: Moskowitz, Ooi and Pedersen (2012). Paper: 58 futures, sign of the past 12-month excess return, held one month, 40 % yearly volatility per market, volatility from squared daily returns with weights of 60 days centre of mass. The claim concerns the **diversified portfolio**.

| | Test 1: traded form | Test 2: paper form |
|---|---|---|
| Purpose | would it earn money here, after costs? | does the effect exist in our data? |
| Data | hourly bars, six markets, from 2018 | daily bars of the four currency pairs, as far back as they are usable |
| Rule | at each month end close the old position, open sign(past return) | the same |
| Size | 0.5 % risk to the emergency stop, 10 daily volatilities away: this makes size inversely proportional to volatility, as in the paper | 40 % / volatility |
| Costs | spread, swap | none: no interest rates of past decades available |
| Look-backs | 12 (main), 6, 3, 1 months | the same |

- **Main question of test 1:** 12 months, six markets with equal weight, after costs; daily returns, Newey-West 10 lags, one-sided 2.5 %. The 24 single tests form one family (Benjamini-Hochberg 10 %).
- **Main question of test 2:** 12 months, the pairs with equal weight; monthly returns, Newey-West 3 lags, one-sided 2.5 %. Three periods: everything to 2025; to 2009 (inside the paper's own sample); **2010 to 2025, after the paper's sample**. "Always long" with the same size is shown next to it.
- Usable from the first month after which every month has at least 15 daily bars and at most 5 % of all days have an unchanged close.
- Differences from the paper: price returns instead of excess returns (interest is missing in the signal), an emergency stop, six markets instead of 58, no bonds. An **adaptation**. Volumes are not rounded: with 100,000 USD the smallest gold volume would distort the size.

## H1 to H7: common rules
- Six markets, hourly bars. Days run from 16:00 to 16:00 New York. The hours starting 16, 17 and 18 New York time are left out of hourly returns: quotes are wide around the daily close, and prices recorded at the bid then imitate reversals. (The register asked for mid prices; the exported spread is one figure per bar and does not repair this.)
- Every question about direction is one statistic: mean of x times y. x is known at the decision; y is the return that follows, divided by past volatility, minus its mean, so a general rise is not mistaken for an effect. Effect above 0: continuation. Below 0: reversal.
- **Null model:** the sign of y is random per calendar week (four weeks for 5-day results), 10,000 draws. Sizes of moves, volatility clusters and the daily rhythm stay. Two-sided.
- Results that end after 31 December 2025 are removed from the block "seen".

| | Tests | What exactly |
|---|---|---|
| H1 extreme moves | 24 | hourly or daily return beyond the 1 % and 99 % quantile of the past year; then next hour, next 24 h, next day, next 5 days. Rises and falls together as "same direction"; separately with quantiles in the table |
| H2 rising volatility | 12 | realised variance of the day over its mean of 22 days in the top 10 % of the past year; sign of that day; next day, next 5 days |
| H3 compression | 6 | range in the lowest 10 % of the past year; next day's log range minus the forecast of a HAR model (day, week, month, weekday), refitted every 20 days on earlier days |
| H4 mean reversion | 66 | variance ratio 2 h, 4 h, 24 h, 5 days; next hour by session and by volatility third; Dickey-Fuller t and half-life of the daily price |
| H5 sessions | 24 | Asia 19-03, London 03-08, New York 08-16 (New York time): session on previous session; equal slopes (Wald) |
| H6 sequences | 24 | first five autocorrelations jointly, daily and hourly; runs; after three days in one direction |
| H7 lead and lag | 60 | 15 pairs of markets, both directions, next hour and next day, beyond the follower's own last return |

### Decision
1. Correction for multiple testing inside each hypothesis, Benjamini-Hochberg 10 %.
2. **Promoted** to a strategy candidate only if also: same sign in both halves of the block, and the mean costless trade is larger than **1.5 times the round-trip cost** (spread, plus mean swap when held overnight).
3. "Real but too small" is a result of its own.
4. H3, the slope comparison, runs, joint autocorrelations and the half-life give no trade by themselves; at best they are inputs.
5. 2026 is opened once, after the results to 2025 are committed, with unchanged code. It confirms if the sign agrees and p < 0.05 one-sided. One year has little power: "not confirmed" is not "refuted".

### Checked before use
- Cutting all data after a date changes no figure of any test (`tests/test_behaviour.py`).
- Artificial markets with volatility clusters, daily rhythm, fat tails and correlation, but no information about direction: rate of false alarms, `scripts/behaviour_check.py`.
- A planted hourly reversal and a planted lead are found.

Not covered: H8 (ticks).

## Changes after this commit
1. Before any market data: on 24 artificial sets (5,184 tests) 4.8 % of the results were below p = 0.05, 5 % expected. One kind stood out, the half-life test with 10.4 %: the comparison paths were not demeaned like the real one. Corrected; 4.0 % in 252 new tests. H3 gives 6.3 % (standard error 1.5). Figures: `experiments/calibration_h1_h7.json`.
