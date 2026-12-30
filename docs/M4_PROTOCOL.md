# Milestone 4: protocol, fixed before any result

30 December 2026. A3 currency momentum (ranking) and C10 short-term reversal. This page is committed before the first test on market data. Later changes are listed at the end, with the reason.

## Currencies
**Rule for the list:** every currency the broker quotes against USD in the group `.Z` and in which positions can be opened today: EUR, GBP, AUD, NZD, JPY, CAD, CHF, SEK, NOK, DKK, PLN, HUF, CZK, MXN, ZAR, SGD, CNH, HKD, THB. **19 currencies.**

TRY and RUB can only be closed today, so they are left out of the main test. This is a choice with hindsight: both fell strongly. They are shown in one extra line, before costs, because without interest rates the fall of the lira looks like free money, which it was not.

## Common rules
- Decision at 17:00 New York on the last weekday of the month (or week). Fill the next trading day at 10:00 server time (08:00 London), not in the wide quotes after the daily close. For short horizons this delay costs something; it is realistic.
- **Buy a sixth of the currencies, sell a sixth, equal weights** (with 19: three and three), as in the A3 paper. Gross value 2 per unit of capital, no net dollar position. A currency that stays in its group is not traded again except for the small return to equal weight.
- Costs: half the spread per side (at least today's), swap on real nights, both scaled with the price. The papers' interest income is part of the swap at a broker; here no side earns any. No stop, as in the papers.

## A3 Menkhoff, Sarno, Schmeling, Schrimpf (2012), read in full
Paper: up to 48 currencies, 1976 to January 2010, six groups by the return of the past f months, held h months. Strongest with one month and one month.

| | Test 1: traded | Test 2: long history |
|---|---|---|
| Data | hourly bars from 2018 | daily bars as far back as the broker has them (same rule for usable data as for A1) |
| Costs | yes | none |
| Past months | **1 (main)**, 3, 6, 9, 12; held one month | the same |
| Main question | does MOM 1/1 earn money after costs to 2025? | does it exist to 2009 (paper's years) and from 2010 to 2025? |

Difference from the paper: price changes instead of excess returns, because no interest rates are available. The paper reports both and finds the effect in price changes, too.

## C10 Blitz, Huij, Lansdorp, Verbeek (2013), read in full (2012 working paper)
Paper: US stocks; regression on market, size and value over 36 months; the last month's residual divided by its deviation; buy the lowest tenth, sell the highest tenth. Transferring it to currencies is **our experiment**, not a reproduction.

| | Test | Rule |
|---|---|---|
| a | **monthly residual (main)** | residual of each currency against the mean move of all (the dollar factor), 36 months, last month's standardised residual; buy the lowest sixth, sell the highest |
| b | monthly plain | the same without regression. Nearly the mirror of MOM 1/1, so not independent of A3 |
| c, d | weekly residual, weekly plain | the same with weeks, regression over 52 weeks |
| e | Nasdaq against S&P 500 | weekly residual of USA100 on USA500 over 52 weeks; beyond 1.28 deviations (about the outer tenths) take the opposite side for one week, hedged with the slope |
| a, b long | monthly, long daily history, no costs | as A3 test 2 |

**f: the candidate from milestone 2, rule unchanged.** Day after a volatility jump (variance over its 22-day mean in the top 10 % of the past year), the opposite side of that day, 16:00 to 16:00 New York. It was found on the Nasdaq to 2025, so testing it there again proves nothing. New is: (1) real costs, fill at the next hour's open; (2) **five indices never looked at with this rule**: USA500, USA30, GER40, FRA40, UK100. Days need 15 hours of prices in the US and 12 in Europe, where trading was shorter in earlier years.
**Main question of f: do the five new indices, equal weight, earn money after costs to 2025?** The two US indices move with the Nasdaq, so the three European ones are also shown alone.

## Decision
- Daily results, Newey-West 10 lags, one-sided 2.5 %; long history: monthly results, 3 lags.
- A3: family of five look-backs. C10: family of a, c, d, e and f (b is the mirror of A3 and only shown). Benjamini-Hochberg 10 % inside each family.
- Levels as in VALIDATION.md. Block "seen" to 31 December 2025; 2026 is opened once after these results are committed, with unchanged code. The decision of 31 December 2025 uses only data to that day; its trades belong to 2026.

## Checked before use
Accounting by hand with an inverted pair, triple swap and changing value; unchanged positions cost nothing; no use of later prices; residuals against a full regression; planted continuation and planted reversal are found with the right sign; artificial prices without any effect give no more false profits than expected.

## Changes after this commit
1. Calibration on 75 artificial sets, ten rules: 2.5 % false profits (2.5 % expected).
2. **Error corrected after the first run to 2025, before 2026 was opened.** On 2 January 2023 some currencies had no price at the fill hour. The simulator skipped their orders until the next month instead of trading a day later, which left the portfolio lopsided for a month. Found by recalculating with separate code. No rule changed; the tables were made again.
