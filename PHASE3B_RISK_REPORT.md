# HQTE: Phase 3B, risk profiles and missing measurements

State of 30 December 2026. All reports of this work in one file, unchanged. Made by `tools/build_phase3b_report.py` from the single files in `docs/results/`.

## The result in short
- **No strategy and no combination of strategies has been shown to earn money after costs.** 0 of 17 portfolios are above zero. 4 of 28 pairs of strategies are, but all four contain our own volatility-jump rule and do worse than that rule alone.
- **That rule is not proven yet.** Its daily record from 1 January 2027 decides.
- **No market condition with a confirmed strength** was found for any strategy.
- **Accounts of 10 to 50 USD are too small for the broker's normal volumes:** none of 13,272 signals fits, in any of the four risk profiles. On a cent account 5 to 33 % would fit; that is a scenario, the contracts were not verified.
- **A risk profile does not make a losing strategy win.** It sets how fast it loses and when it is stopped.
- **Missing measurements:** all calculated, except those that need data which do not exist here, above all the real commission and slippage.

Everything is calculated on past data with modelled costs. No orders, no demo test.

## Contents

**Part 1. Phase 3B: comparison and combinations**

- [Report and answers to the three questions](#p-phase3b_report)

**Part 2. Four risk profiles**

- [Report](#p-risk_profiles_report)

**Part 3. Missing measurements**

- [All measurements, and what is still not available](#p-m5_measurements)

**Part 4. Tables of Phase 3B**

- [Final class of every rule and combination](#p-m5_classes)
- [Results per year](#p-m5_benchmark)
- [Results by market condition](#p-m5_regimes)
- [Correlations and portfolios](#p-m5_portfolios)

**Part 5. Tables of the risk profiles**

- [All tables](#p-risk_profiles_tables)

---

# Part 1. Phase 3B: comparison and combinations

<a id="p-phase3b_report"></a>

## Phase 3B: comparison, market regimes and combinations

30 December 2026. Rules fixed beforehand: [M5_3B_PROTOCOL](docs/M5_3B_PROTOCOL.md). **Everything in this report is exploratory.** The costs are modelled, not real fills. 2026 was open before this phase began and counts as development data from now on.

### Short answer
**No strategy and no combination has been shown to earn money after costs.** Seven published strategies in 27 variants, 17 portfolios and 28 pairs of strategies were compared. The strategies do differ from each other. But what they have in common is that costs are larger than their gains, and mixing cannot remove that.

#### Question 1: Which strategies have demonstrated profitability?
**None of the seven.**

| Kind of evidence | Strategies |
|---|---|
| Above zero over all years to 2025, after costs | none of the 27 published variants |
| Statistically significant after correction | none |
| Steady over the years | none; the best published variants were above zero in 2 of 6 or 7 complete years |
| Confirmed on data not seen before | none |

Our own volatility-jump rule (C10f) is the only one above zero: Sharpe ratio +0.60 to 2025 (p = 0.049, 0.025 needed) and +2.46 in 2026, which was not a blind test. Counting the 216 tests among which it was found, the chance that it is more than luck is 14 % by the deflated Sharpe ratio (95 % needed). **Not proven.** The daily record from January 2027 decides.

#### Question 2: Which strategies have distinct strengths, even without a profit?
| Finding | How sure |
|---|---|
| Trend rules (A1, A2) move slightly against the pairs and reversal rules (B5, B6, C10): correlation -0.04 to -0.26 to 2025, and again below zero in 2026 | repeated, but small, and both sides lose |
| A3 and C10a are nearly mirror images (-0.65): one buys what the other sells | certain, and useless: together they pay two sets of costs |
| A1 and A2 are to a large part the same bet (+0.54) | certain |
| B7 looks unrelated to everything (-0.10 to +0.22), and so does B5 except towards B6 (+0.38), partly because both hold a position on one day in five or fewer. On the days when B7 and C10f are both in the market the figure is +0.49 | certain; "low correlation" is here partly "not there" |
| C10f earned while others were in their deep drawdowns (+3 % to +13 % a year) | true, but it earned in other times, too; it is no special protection |
| Behaviour in market regimes | **no confirmed strength:** 0 of 282 usable cells pass. 32 have p below 0.05 where 14 would be expected by chance |

One regime result is worth a warning. The trend rule *Donchian 55/20* did better while markets were **not** trending (p = 0.004, in 7 of 8 years), the opposite of what its name promises. In 2026 it was the other way round.

#### Question 3: Can the differences be used to build a stronger system?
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

### Final classes
Rule fixed beforehand. Every single line: [M5_CLASSES](#p-m5_classes).

| Class | Members |
|---|---|
| 1. Kept because of a proven own profit | none |
| 2. Worth following | **C10f**, already followed forward without orders |
| 3. Might add diversification | A1 or A2 against B6 or C10, **only if both sides first stop losing**, for example with cheaper financing |
| 4. No useful, repeated property: rejected in this form | A3 (all five), B5 (both), B6 (all three), B7 (all four), C10 a to e, A1 with 6, 3 and 1 months, A2 with SMA 50/200 and both Donchian rules |
| 5. Combinations that truly improve | none |
| 6. Inconclusive, needs other data | A1 with 12 months, A2 with SMA 20/100, the trend vote V1, S8 with RG2, most pairs with C10f |

"Rejected in this form" means: on this broker's instruments, with its costs, a useful profit (Sharpe ratio 0.5) is excluded with 95 % confidence. It does not refute the published studies.

### Profile of every strategy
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

### Does past success of a variant or year say anything?
- Taking each January the variant that had been best so far earned money in none of the seven strategies.
- The order of the rules in one year says little about the next: rank correlation between -0.46 and +0.46.
- Chance that the best variant was luck: 57 % for A3 and C10 together, 81 % for A1. For single pairs 12 %: there the *losers* are stable, not the winners.

### Which rule goes to the forward test?
**None of the combinations.** None deserves it, and the protocol sets no date by which one must be chosen. The first prospective test therefore remains the volatility-jump rule alone, frozen on 30 December 2026 in [FORWARD_PROTOCOL](docs/FORWARD_PROTOCOL.md). A combination chosen later may use only prices after its own freeze date.

### How reliable is this?
- Every stored day of the old tests was reproduced by the unchanged code before anything was added.
- Key figures recalculated with separately written code, among them both baseline portfolios day by day: no difference.
- Look-ahead: cutting off or spoiling later data changes no earlier regime, weight or choice.
- **Artificial strategies without any edge:** equal capital 0.3 %, equal risk 3.0 %, pairs 1.5 % false profits (2.5 % expected). Inverse volatility 6.4 % and correlation-aware 5.2 % were too lenient; their limit was tightened to p below 0.01 before the first portfolio was calculated. No result comes near either limit.
- 319 regime tests, 45 combinations and all failed ones are kept. Register: entries `M5|...`.

### Limits
- Today's fees in all years; the commission of the currency group is unknown and slippage is assumed. Both can only make the results worse.
- Six to seven years. A Sharpe ratio below about 0.7 cannot be told apart from zero.
- The strategies share markets, so 27 variants are far fewer than 27 independent experiments.
- Enlarging a rarely trading strategy to 10 % volatility leads to large single positions. The limits (6 times the capital, 1.5 times per market) cut the equal-risk mix on 15 % of the days.
- Results are combined from separate backtests on one account. Real netting of opposite positions could save part of the swap; it would not close a gap of this size.

### Where everything is
| Content asked for (Addendum 2, section 9) | Where |
|---|---|
| 1. Annual tables | [M5_BENCHMARK](#p-m5_benchmark), `results/m5_annual.csv` |
| 2. Strategy against regime | [M5_REGIMES](#p-m5_regimes), `results/m5_regimes.csv` |
| 3. Synchronised daily returns | `results/m5_returns.csv`, `results/m5_normalised.csv` |
| 4. Return and drawdown correlations | [M5_PORTFOLIOS](#p-m5_portfolios), section 1 |
| 5. Conditional results, losing together | M5_PORTFOLIOS, section 2 |
| 6. Portfolio results | M5_PORTFOLIOS, sections 5 to 9 |
| 7. Comparison with members and baseline | M5_PORTFOLIOS, sections 3 to 5 |
| 8. Measurements and what is unavailable | [M5_MEASUREMENTS](#p-m5_measurements) |
| 9. Strengths, weaknesses, complements | above |
| 10. Final classes | [M5_CLASSES](#p-m5_classes) |

Open questions: real commission and slippage; whether cheaper financing (futures) turns the distance method or the trend rules around; whether C10f holds on new prices; the five strategies without data.

*Source: `docs/results/PHASE3B_REPORT.md`*


---

# Part 2. Four risk profiles

<a id="p-risk_profiles_report"></a>

## Four risk profiles on small accounts: report

30 December 2026. Rules fixed beforehand: [RISK_PROFILE_PROTOCOL](docs/RISK_PROFILE_PROTOCOL.md). All tables: [RISK_PROFILES_TABLES](#p-risk_profiles_tables). Virtual accounts on data from 2018 to 30 December 2026, modelled costs, **no orders, no demo test, no connection to MT5**.

### Short answer
1. **With the broker's normal volumes none of these strategies can be traded on 10 to 50 USD.** Every one of the 13,272 signals was rejected in all four profiles. The smallest volume always risks more than the budget. The largest budget (1 % of 50 USD) is 0.50 USD; the smallest trade in the whole test needs 0.60 USD, for most rules a typical one needs 50 to 250 USD.
2. **On a cent account** (one hundredth of the volumes) part of the trades fit: 5 % of the signals with 10 USD in profile A, 33 % with 50 USD in profile D. This is a **scenario**: the cent contracts of this broker were not verified.
3. **No profile turns a losing strategy into a winning one.** They only change how fast it loses and when it is stopped. Without volume limits 26 of the 29 rules lose in every profile. Two of the three others are the volatility-jump rule; the third (A1, 1 month) ends at zero by chance, see below.
4. **The profiles differ less than their names suggest.** The higher the risk, the larger the loss and the sooner the account is closed.

| Rules as a whole, no volume limits | A | B | C | D |
|---|---|---|---|---|
| Median result over the whole time | -1.9 % | -3.6 % | -5.2 % | -6.5 % |
| Rules whose account was closed at the largest allowed fall | 10 of 29 | 16 | 17 | 17 |
| Losing setups in a row, each -1 R, until that fall (about) | 16 | 12 | 11 | 10 |

### What each profile does
- **Risk grows in step with the result.** A rule that loses 2 % in A loses about 4, 6 and 8 % in B, C and D, until the account is closed.
- **Profile A has the most patience,** because its largest fall is 16 times the risk of one setup, against 10 times in D. The trend rules (A2) alone have up to 23 losses in a row; in D they were closed between December 2018 and August 2021.
- **The daily and weekly limits almost never act.** The combined open risk is twice the risk of a setup, the daily limit three times. Only a price jump or an estimate that was too low can reach it: 1 to 4 rejected setups per profile in the whole theory test. If you want these limits to matter, they must be closer to the open-risk limit. That is your decision; the values were used exactly as given.
- **The combined open risk decides much more.** It allows two full setups at a time. A1 and A2 trade six markets, so when all signal together only the first two in the fixed list are opened. That is why A1 with 1 month ends at +0.1 % in profile A and at -4.8 % when all its trades are allowed: the limit happened to keep EURUSD and GBPUSD. **That is chance, not an improvement.**
- **Limits hide losses.** The rule *Donchian 20/10* loses 3.3 % in profile D with limits and 49.6 % without. It is not a better strategy with limits, it was switched off in December 2018 after 19 of 457 trades.

**Which profile behaves most evenly?** A: smallest falls, fewest closed accounts. That is arithmetic, not skill. For a strategy without an edge the best size is none. No profile is recommended.

### How much money is needed
Starting equity from which 95 % of the setups fit, normal volumes:

| | Profile A | Profile B | Profile D |
|---|---|---|---|
| Volatility-jump rule, Nasdaq only | 3,400 USD | 1,700 USD | 900 USD |
| Volatility-jump rule, five indices | 24,300 | 12,200 | 6,100 |
| A2 trend, six markets | 19,000 to 25,000 | 9,000 to 13,000 | 5,000 to 6,000 |
| A1 momentum, six markets | 89,000 to 95,000 | 45,000 to 48,000 | 22,000 to 24,000 |
| Pairs B5, B7 | 206,000 to 235,000 | 103,000 to 118,000 | 52,000 to 59,000 |
| Currency baskets A3, C10 a to d | 162,000 to 353,000 | 81,000 to 177,000 | 40,000 to 88,000 |
| Pairs B6 | 532,000 and more | 266,000 and more | 133,000 and more |

A cent account would need one hundredth of this. Gold is the most demanding single market, the smaller indices the least.

### Growth of the account
The budget of every new setup is the present equity times the profile's risk: 20 USD in B give 0.10 USD, 40 USD give 0.20 USD, and less again after losses. Tested by hand figures; without volume limits all five sizes give exactly the same percentages. With real volumes they do not: rounding down leaves part of the budget unused, and trades drop in and out near the smallest volume. **On a cent account the results therefore depend on which few trades happen to fit.** In profile D 131 of 394 such accounts end above zero; that says something about small numbers, not about an edge. Equity month by month: `results/rp_equity_shared.csv`.

### One account for eight strategies
Each strategy may use one eighth of the combined open risk, unused risk is not lent.

| | A | B | C | D |
|---|---|---|---|---|
| Result 2018 to 2026 | -0.9 % | -1.8 % | -6.0 % | -8.6 % |
| Largest fall | 2.8 % | 5.5 % | 8.1 % | 10.4 % |
| Closed | no | no | 9 April 2025 | 7 April 2025 |
| Highest open risk (limit) | 0.50 % (0.50) | 1.00 % (1.00) | 1.32 % (1.50) | 1.77 % (2.00) |

Costs decide again: in B spread takes 1.5 % and swap 3.4 %, more than the whole loss. In C and D the account was closed in the turbulent days of April 2025, just before the volatility-jump rule had some of its best weeks. **Only that rule earned money** (+2.9 % in B); six of the other seven lost.

### Does another exit help?
247 registered tests: targets at 1, 1.5, 2 and 3 R, closing a quarter or half at +1 R, break-even, trailing stop, and a loss limit for rules without one.

- **None is better than the original exit after correction** (0 of 247; 26 have p below 0.05 where 12 would be chance).
- The clearest hint: for *Donchian 20/10* a target at 1 R or a trailing stop raises the mean from -0.14 R to about 0. The trades become shorter and pay less swap. **It still earns nothing.**
- For the volatility-jump rule every tested exit is about as good as the original or a little worse. It stays unchanged.
- An added loss limit at -1 R helped 3 of the 15 rules that have none, and hurt or did nothing for the others.
- On a small account partial exits are not possible: closing a quarter needs a position of at least four times the smallest volume.

### Does reducing risk after losses help?
| Change, 29 rules x 4 profiles = 116 comparisons | Better | Worse | Median change of the result |
|---|---|---|---|
| Half risk after 3 losses in a row | 58 | 58 | none |
| Pause of five days after 3 losses | 60 | 36 | +0.02 points |
| Risk falls as the largest fall comes near | 70 | 46 | +0.1 points, falls 0.3 points smaller |
| Assumed review and restart after 3 months | 12 | 45 | mostly worse: a losing rule loses again |

Smaller risk means smaller losses for losing rules, nothing more. Risk was never raised after a loss, and the code refuses to do so.

### R and what it does not promise
- For A1, A2, B5 and B7 one R is a stop or loss limit of the strategy. Even so, 10 to 25 % of the A2 trades end below -1 R, mostly a little, because swap and gaps come on top. The worst lost 2.5 R.
- For B6, A3 and C10 one R is **an estimate**. The worst setups lost 3 to 4 R. In profile D that is 4 % of the account in one setup that was planned with 1 %.

### An error found on the way
After the first of nine parts the planned and the real risk did not fit together: positions of up to 70 times the equity. When volatility could not be measured, the code had taken the risk as zero. It was corrected, a test added, the finished part thrown away and everything run again. Unknown risk now always means no trade. The old strategy results are not affected.

### Checks
- Every setup gives the old result again: means equal to the fifth decimal for trend, to the fourth for pairs and baskets. Without limits and rounding the accounts reproduce the old mean R.
- 36 whole accounts and one exit test recalculated with separately written code: equal in end equity, number of trades, rejections and closing day.
- All ledgers (about 350,000 rows) checked: planned risk never above the budget, open risk never raised above the profile's limit, no setup twice, every rejection with a reason, gross + swap + spread = net.
- 39 new automatic tests for this part: limits on the same day, week and fall together, restart, review only with a name, partial fills, failed second leg, opposite positions, cent accounts.

### Execution layer
Written and tested with a simulated broker only; switched off in the configuration; there is no live mode in the code.

| Asked for | State |
|---|---|
| Parent setups and child orders, one result per setup | done |
| Two legs: harder one first, second cut to the first, failed second closes the first, otherwise emergency stop | done, tested |
| No duplicate orders, comparison with the broker's book, state survives a restart, emergency switch | done, tested |
| Emergency exits marked apart from the strategy's exits | done |
| Fills, slippage and failures at the real broker | **unknown**: needs a demo test |
| Adapter to MT5 | **not written.** The interface is defined and names the MT5 functions it needs. No strategy has passed level 1, and a demo test needs your approval |

### Assumptions and open points
- **Cent account:** contract sizes not verified, for gold and indices not even published in what was found. Descriptions of cent accounts in general speak of one hundredth ([overview of one broker](https://fullertonmarkets.ladesk.com/725088-What-are-the-contract-specifications-for-Cent-Accounts), [report on this broker's cent account](https://directory.financemagnates.com/forex-brokers/hfm/hfm-launches-new-cent-account-with-cent-balance/)). Costs may differ there, too.
- **S&P 500 contract:** the broker's data contradict each other (1 or 10 USD per point). 1 was used.
- Real commission and slippage unknown; in the stress tests most accounts get worse.
- Margin of silver and oil assumed. Margin was never the reason for a rejection.
- Equity is looked at hourly. Moves inside an hour can touch a limit unseen.
- Limits per currency or market and a common limit for two strategies in the same market are measured but not set. Correlation between strategies is not used; their risks are added, which is the cautious side.
- 2026 is included and is a used year.

### Where the deliverables are (section 17)
| | |
|---|---|
| 1. Profiles | `config/risk_profiles.toml`, `hqte/risk/manager.py` |
| 2. Five account sizes | tables 1, 3, 4; `results/rp_accounts.csv` |
| 3. Position size and exposure per strategy | protocol, sections 2 to 4; `hqte/risk/sizing.py`; table 6 |
| 4. Parent setups and child orders | `hqte/execution/engine.py`; `results/rp_ledger_shared_B.csv` |
| 5. Central risk manager | [RISK](docs/RISK.md); table 10 |
| 6. Broker volumes and rejections | tables 1, 3, 5 |
| 7. Compliance | "Checks" above; `results/rp_compliance.json` |
| 8. Comparison of the profiles | tables 2, 6 |
| 9. Trade management | tables 8, 9; `results/rp_exits.csv` |
| 10. Equity and size over time | `results/rp_equity_shared.csv` |
| 11. Ledgers | `results/rp_ledger_shared_B.csv`; all others are made by `scripts/rp_accounts.py` (local, because of their size) |
| 12. Assumptions and gaps | above |

*Source: `docs/results/RISK_PROFILES_REPORT.md`*


---

# Part 3. Missing measurements

<a id="p-m5_measurements"></a>

## Phase 3B, Part 1: the measurements that were missing

Generated by `scripts/m5_gaps.py` from the stored results and from reruns of the unchanged code, which reproduced every stored day. Definitions: [M5_3B_PROTOCOL](docs/M5_3B_PROTOCOL.md), section 4. **Costs are modelled, not real fills.**

**How to read the units.** Results per event: A1 and A2 in R (the money at risk); pairs in percent of the capital of that pair; A3, C10 a to e in percent of the capital per rebalancing period (the whole basket is one event); C10f in percent per evening, all indices together. **They cannot be compared across strategies.** The comparison with one common risk is in [M5_BENCHMARK](#p-m5_benchmark).

### To 31 December 2025

#### Events and equity curve, after costs

| Rule | From | Events | Won | Average win | Average loss | Mean | Profit factor | Days held | Wins in a row | Losses in a row | Mean largest move for | against | Sharpe | Sortino | Recovery | Skew |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| A1 12 months | 2018-01-02 | 482 | 49% | +0.38R | -0.40R | -0.02R | 0.91 | 29.8 | 9 | 9 | +0.39R | -0.36R | -0.22 | -0.30 | -0.47 | -0.3 |
| A1 6 months | 2018-01-02 | 518 | 49% | +0.37R | -0.41R | -0.03R | 0.87 | 29.8 | 5 | 10 | +0.40R | -0.36R | -0.35 | -0.47 | -0.71 | -0.3 |
| A1 3 months | 2018-01-02 | 536 | 49% | +0.37R | -0.39R | -0.02R | 0.91 | 30.0 | 8 | 13 | +0.40R | -0.35R | -0.21 | -0.28 | -0.48 | -0.2 |
| A1 1 month | 2018-01-02 | 540 | 48% | +0.37R | -0.40R | -0.03R | 0.86 | 30.1 | 6 | 16 | +0.39R | -0.36R | -0.38 | -0.53 | -0.62 | +0.3 |
| A2 SMA 20/100 | 2018-01-02 | 132 | 23% | +2.96R | -0.94R | -0.06R | 0.92 | 71.8 | 2 | 13 | +2.39R | -0.86R | -0.06 | -0.08 | -0.20 | -0.6 |
| A2 SMA 50/200 | 2018-01-02 | 63 | 10% | +5.53R | -1.07R | -0.44R | 0.54 | 86.9 | 2 | 18 | +2.58R | -0.99R | -0.35 | -0.47 | -0.71 | -0.3 |
| A2 Donchian 20/10 | 2018-01-02 | 408 | 32% | +1.31R | -0.84R | -0.15R | 0.73 | 27.8 | 3 | 16 | +1.50R | -0.72R | -0.49 | -0.68 | -0.81 | +0.2 |
| A2 Donchian 55/20 | 2018-01-02 | 204 | 29% | +1.82R | -0.91R | -0.12R | 0.82 | 43.0 | 4 | 12 | +2.01R | -0.80R | -0.21 | -0.28 | -0.56 | -0.1 |
| A3 1 month | 2018-02-28 | 94 | 36% | +1.36% | -2.09% | -0.84% | 0.37 | 30.3 | 3 | 14 | +1.30% | -1.62% | -1.20 | -1.59 | -0.93 | -0.1 |
| A3 3 months | 2018-04-30 | 92 | 39% | +1.59% | -2.03% | -0.61% | 0.50 | 30.3 | 4 | 10 | +1.38% | -1.57% | -0.89 | -1.21 | -0.87 | +0.1 |
| A3 6 months | 2018-07-31 | 89 | 38% | +1.68% | -1.85% | -0.50% | 0.56 | 30.3 | 4 | 8 | +1.44% | -1.64% | -0.70 | -0.95 | -0.82 | +0.0 |
| A3 9 months | 2018-10-31 | 86 | 41% | +1.39% | -1.74% | -0.46% | 0.55 | 30.2 | 5 | 8 | +1.39% | -1.49% | -0.65 | -0.88 | -0.93 | -0.1 |
| A3 12 months | 2019-01-31 | 83 | 51% | +1.37% | -1.95% | -0.27% | 0.72 | 30.3 | 5 | 10 | +1.52% | -1.49% | -0.38 | -0.53 | -0.53 | +0.2 |
| B5 cointegration | 2019-01-02 | 17 | 41% | +1.51% | -3.42% | -1.39% | 0.31 | 43.5 | 7 | 6 | +2.92% | -4.43% | -0.50 | -0.68 | -0.90 | -1.0 |
| B5 without screening | 2019-01-02 | 202 | 44% | +2.19% | -3.73% | -1.15% | 0.45 | 47.3 | 9 | 9 | +2.65% | -3.61% | -1.16 | -1.52 | -0.98 | -0.5 |
| B7 Kalman, fitted speed | 2019-01-02 | 37 | 51% | +1.89% | -2.81% | -0.40% | 0.71 | 10.5 | 8 | 4 | +2.36% | -2.35% | -0.18 | -0.23 | -0.36 | -4.9 |
| B7 Kalman, one-year memory | 2019-01-02 | 18 | 39% | +1.46% | -3.97% | -1.86% | 0.23 | 39.3 | 4 | 6 | +2.74% | -4.13% | -0.74 | -0.93 | -0.93 | -4.0 |
| B7 fitted speed, without screening | 2019-01-02 | 367 | 49% | +1.31% | -2.32% | -0.56% | 0.53 | 13.6 | 10 | 9 | +1.80% | -2.29% | -1.07 | -1.39 | -0.83 | -0.4 |
| B7 one-year memory, without screening | 2019-01-02 | 180 | 42% | +2.28% | -3.93% | -1.31% | 0.42 | 46.2 | 5 | 6 | +2.87% | -3.69% | -1.19 | -1.55 | -0.98 | -0.5 |
| B6 distance | 2019-01-02 | 329 | 49% | +2.13% | -3.50% | -0.73% | 0.59 | 77.0 | 8 | 8 | +2.91% | -3.97% | -0.58 | -0.80 | -0.83 | +0.1 |
| B6 cointegration | 2019-01-02 | 78 | 55% | +2.11% | -4.90% | -1.03% | 0.53 | 77.4 | 12 | 7 | +3.50% | -4.50% | -0.48 | -0.67 | -0.73 | -0.0 |
| B6 copula | 2019-01-02 | 847 | 53% | +1.46% | -4.18% | -1.18% | 0.40 | 69.9 | 11 | 10 | +3.11% | -3.64% | -2.15 | -2.73 | -0.98 | -0.3 |
| C10a monthly residual | 2021-01-29 | 59 | 47% | +1.16% | -1.35% | -0.16% | 0.78 | 30.3 | 4 | 5 | +1.28% | -1.08% | -0.27 | -0.39 | -0.74 | +0.4 |
| C10b monthly plain | 2021-01-29 | 59 | 42% | +1.57% | -1.58% | -0.24% | 0.73 | 30.3 | 4 | 7 | +1.43% | -1.41% | -0.35 | -0.50 | -0.63 | +0.2 |
| C10c weekly residual | 2019-01-04 | 365 | 41% | +0.67% | -0.80% | -0.19% | 0.59 | 7.0 | 8 | 12 | +0.52% | -0.50% | -1.28 | -1.69 | -0.96 | -0.3 |
| C10d weekly plain | 2019-01-04 | 365 | 43% | +0.83% | -0.88% | -0.14% | 0.71 | 7.0 | 10 | 9 | +0.65% | -0.55% | -0.86 | -1.16 | -0.92 | -0.3 |
| C10e Nasdaq against S&P 500 | 2019-09-20 | 64 | 39% | +1.10% | -1.01% | -0.19% | 0.70 | 7.0 | 4 | 7 | +0.79% | -0.84% | -0.52 | -0.75 | -0.91 | +1.4 |
| C10f five indices | 2019-04-15 | 346 | 56% | +0.54% | -0.49% | +0.09% | 1.43 | 1.1 | 9 | 8 | +0.82% | -0.74% | +0.60 | +1.12 | +4.60 | +6.6 |
| C10f Nasdaq (found here) | 2019-04-15 | 186 | 59% | +1.58% | -1.19% | +0.44% | 1.88 | 1.4 | 8 | 5 | +1.34% | -0.98% | +1.04 | +2.09 | +8.59 | +5.9 |

#### Buying against selling, after costs

A1, A2, pairs, C10f: number and mean per trade (pairs: the spread bought or sold). A3 and C10 a to e: yearly result of the bought and of the sold half; together they give the whole.

| Rule | Bought | Sold |
|---|---|---|
| A1 12 months | 312: +0.02R | 170: -0.09R |
| A1 6 months | 317: +0.01R | 201: -0.09R |
| A1 3 months | 315: +0.02R | 221: -0.07R |
| A1 1 month | 293: +0.02R | 247: -0.09R |
| A2 SMA 20/100 | 67: +0.34R | 65: -0.46R |
| A2 SMA 50/200 | 32: -0.29R | 31: -0.60R |
| A2 Donchian 20/10 | 205: +0.11R | 203: -0.42R |
| A2 Donchian 55/20 | 112: +0.14R | 92: -0.43R |
| A3 1 month | -6.24% a year | -3.59% a year |
| A3 3 months | -3.74% a year | -3.40% a year |
| A3 6 months | -3.76% a year | -2.09% a year |
| A3 9 months | -1.94% a year | -3.45% a year |
| A3 12 months | -2.25% a year | -0.91% a year |
| B5 cointegration | 10: -0.04% | 7: -3.33% |
| B5 without screening | 80: -0.34% | 122: -1.69% |
| B7 Kalman, fitted speed | 17: +0.22% | 20: -0.92% |
| B7 Kalman, one-year memory | 8: -0.50% | 10: -2.95% |
| B7 fitted speed, without screening | 162: +0.04% | 205: -1.04% |
| B7 one-year memory, without screening | 65: -0.60% | 115: -1.71% |
| B6 distance | 126: +0.46% | 203: -1.47% |
| B6 cointegration | 37: -0.17% | 41: -1.81% |
| B6 copula | 388: -0.16% | 459: -2.04% |
| C10a monthly residual | -3.16% a year | +1.30% a year |
| C10b monthly plain | -1.74% a year | -1.06% a year |
| C10c weekly residual | -3.80% a year | -5.86% a year |
| C10d weekly plain | -4.57% a year | -2.77% a year |
| C10e Nasdaq against S&P 500 | +1.95% a year | -4.73% a year |
| C10f five indices | 477: +0.20% | 263: +0.09% |
| C10f Nasdaq (found here) | 118: +0.46% | 68: +0.39% |

#### Costs under stress, net result a year

Slippage per side in spreads. Commission of 7 USD per lot and round turn is an assumption; only the .Z currencies can carry one, so gold and indices are left at zero. A1 and A2: rerun; the others: 0.007 % of the value of every currency position.

| Rule | Base | Slippage 0.5 | Slippage 1 | Swap x1.5 | Commission 7 USD |
|---|---|---|---|---|---|
| A1 12 months | -0.09% | -0.11% | -0.13% | -0.16% | -0.10% |
| A1 6 months | -0.14% | -0.16% | -0.18% | -0.23% | -0.15% |
| A1 3 months | -0.09% | -0.11% | -0.13% | -0.17% | -0.10% |
| A1 1 month | -0.17% | -0.19% | -0.21% | -0.25% | -0.18% |
| A2 SMA 20/100 | -0.06% | -0.09% | -0.10% | -0.22% | -0.07% |
| A2 SMA 50/200 | -0.26% | -0.27% | -0.27% | -0.39% | -0.27% |
| A2 Donchian 20/10 | -0.61% | -0.64% | -0.68% | -0.79% | -0.63% |
| A2 Donchian 55/20 | -0.24% | -0.25% | -0.27% | -0.42% | -0.25% |
| A3 1 month | -9.83% | -11.53% | -13.23% | -11.47% | -9.96% |
| A3 3 months | -7.14% | -8.23% | -9.31% | -8.78% | -7.23% |
| A3 6 months | -5.85% | -6.77% | -7.68% | -7.59% | -5.92% |
| A3 9 months | -5.39% | -6.20% | -7.02% | -7.21% | -5.45% |
| A3 12 months | -3.16% | -3.84% | -4.53% | -4.96% | -3.21% |
| B5 cointegration | -0.29% | -0.30% | -0.31% | -0.33% | -0.29% |
| B5 without screening | -2.64% | -2.76% | -2.90% | -3.30% | -2.66% |
| B7 Kalman, fitted speed | -0.13% | -0.16% | -0.19% | -0.15% | -0.13% |
| B7 Kalman, one-year memory | -0.41% | -0.42% | -0.44% | -0.46% | -0.41% |
| B7 fitted speed, without screening | -2.20% | -2.51% | -2.81% | -2.61% | -2.23% |
| B7 one-year memory, without screening | -2.72% | -2.86% | -2.99% | -3.29% | -2.74% |
| B6 distance | -1.12% | -1.23% | -1.34% | -2.00% | -1.13% |
| B6 cointegration | -0.39% | -0.42% | -0.44% | -0.58% | -0.40% |
| B6 copula | -4.64% | -4.95% | -5.25% | -7.30% | -4.68% |
| C10a monthly residual | -1.86% | -3.60% | -5.34% | -3.59% | -2.00% |
| C10b monthly plain | -2.80% | -4.52% | -6.24% | -4.47% | -2.94% |
| C10c weekly residual | -9.66% | -17.23% | -24.79% | -11.27% | -10.26% |
| C10d weekly plain | -7.34% | -14.76% | -22.18% | -9.02% | -7.91% |
| C10e Nasdaq against S&P 500 | -2.77% | -2.96% | -3.14% | -3.56% | -2.77% |
| C10f five indices | +4.58% | +4.16% | +3.72% | +4.44% | +4.58% |
| C10f Nasdaq (found here) | +11.71% | +11.43% | +11.09% | +11.52% | +11.71% |

#### Order of the events shuffled 10,000 times: largest drawdown of the summed results

Describes the risk of an unlucky order. It proves no edge. Place: share of the shuffled orders with a smaller or equal drawdown than the real one.

| Rule | Real order | Median | 95 % value | Place of the real one |
|---|---|---|---|---|
| A1 12 months | 1.4% | 1.3% | 1.8% | 59% |
| A1 6 months | 1.8% | 1.6% | 2.1% | 72% |
| A1 3 months | 1.4% | 1.4% | 1.9% | 52% |
| A1 1 month | 1.8% | 1.7% | 2.2% | 66% |
| A2 SMA 20/100 | 2.4% | 2.6% | 3.7% | 43% |
| A2 SMA 50/200 | 2.9% | 2.8% | 3.7% | 58% |
| A2 Donchian 20/10 | 5.9% | 5.9% | 7.1% | 51% |
| A2 Donchian 55/20 | 4.0% | 3.1% | 4.2% | 92% |
| A3 1 month | 85.1% | 81.4% | 90.2% | 80% |
| A3 3 months | 66.7% | 60.9% | 70.4% | 86% |
| A3 6 months | 53.2% | 50.2% | 60.4% | 70% |
| A3 9 months | 43.3% | 44.6% | 53.4% | 38% |
| A3 12 months | 39.6% | 32.1% | 42.9% | 88% |
| B5 cointegration | 2.1% | 1.9% | 2.2% | 85% |
| B5 without screening | 16.6% | 17.1% | 18.2% | 6% |
| B7 Kalman, fitted speed | 2.2% | 1.8% | 2.5% | 84% |
| B7 Kalman, one-year memory | 2.5% | 2.5% | 2.8% | 48% |
| B7 fitted speed, without screening | 14.7% | 15.2% | 16.2% | 3% |
| B7 one-year memory, without screening | 16.8% | 17.2% | 18.3% | 10% |
| B6 distance | 9.6% | 8.4% | 9.1% | 99% |
| B6 cointegration | 3.7% | 3.0% | 3.5% | 98% |
| B6 copula | 34.0% | 33.5% | 34.1% | 93% |
| C10a monthly residual | 13.2% | 16.3% | 22.6% | 17% |
| C10b monthly plain | 21.9% | 21.1% | 28.6% | 57% |
| C10c weekly residual | 72.0% | 72.7% | 79.4% | 40% |
| C10d weekly plain | 57.0% | 59.5% | 70.0% | 30% |
| C10e Nasdaq against S&P 500 | 16.2% | 17.0% | 22.8% | 40% |
| C10f five indices | 7.0% | 11.1% | 17.7% | 2% |
| C10f Nasdaq (found here) | 7.4% | 12.4% | 19.7% | 1% |

### 2026 (1 January to 30 December)

#### Events and equity curve, after costs

| Rule | From | Events | Won | Average win | Average loss | Mean | Profit factor | Days held | Wins in a row | Losses in a row | Mean largest move for | against | Sharpe | Sortino | Recovery | Skew |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| A1 12 months | 2026-01-02 | 66 | 47% | +0.45R | -0.46R | -0.03R | 0.87 | 29.8 | 5 | 4 | +0.35R | -0.39R | -0.44 | -0.61 | -0.40 | +0.0 |
| A1 6 months | 2026-01-02 | 66 | 41% | +0.47R | -0.44R | -0.07R | 0.74 | 29.6 | 5 | 10 | +0.31R | -0.42R | -0.86 | -1.19 | -0.39 | +0.2 |
| A1 3 months | 2026-01-02 | 66 | 45% | +0.45R | -0.46R | -0.05R | 0.81 | 29.6 | 4 | 7 | +0.33R | -0.40R | -0.64 | -0.88 | -0.45 | +0.0 |
| A1 1 month | 2026-01-02 | 66 | 47% | +0.42R | -0.48R | -0.06R | 0.78 | 29.6 | 3 | 4 | +0.36R | -0.37R | -0.66 | -0.90 | -0.49 | +0.1 |
| A2 SMA 20/100 | 2026-01-02 | 29 | 28% | +1.91R | -0.94R | -0.15R | 0.78 | 43.2 | 1 | 6 | +1.52R | -0.80R | -0.39 | -0.52 | -0.28 | -0.1 |
| A2 SMA 50/200 | 2026-01-02 | 13 | 15% | +3.80R | -1.05R | -0.30R | 0.66 | 37.1 | 1 | 7 | +0.98R | -0.92R | -0.80 | -1.02 | -0.58 | -0.8 |
| A2 Donchian 20/10 | 2026-01-02 | 49 | 31% | +2.03R | -0.87R | +0.02R | 1.03 | 31.1 | 1 | 7 | +1.72R | -0.73R | +0.04 | +0.05 | +0.03 | -0.7 |
| A2 Donchian 55/20 | 2026-01-02 | 36 | 19% | +2.30R | -1.03R | -0.38R | 0.54 | 24.1 | 1 | 6 | +1.32R | -0.96R | -0.87 | -1.09 | -0.47 | -1.3 |
| A3 1 month | 2026-01-02 | 12 | 33% | +0.66% | -1.30% | -0.65% | 0.26 | 30.1 | 1 | 4 | +0.83% | -1.28% | -1.19 | -1.57 | -0.59 | -0.2 |
| A3 3 months | 2026-01-02 | 12 | 58% | +0.98% | -2.04% | -0.27% | 0.68 | 30.1 | 5 | 3 | +1.10% | -1.07% | -0.54 | -0.71 | -0.38 | -0.3 |
| A3 6 months | 2026-01-02 | 12 | 67% | +0.81% | -2.27% | -0.22% | 0.71 | 30.1 | 2 | 2 | +0.99% | -1.01% | -0.43 | -0.57 | -0.35 | -0.5 |
| A3 9 months | 2026-01-02 | 12 | 50% | +1.39% | -1.84% | -0.23% | 0.75 | 30.1 | 2 | 2 | +1.23% | -1.23% | -0.39 | -0.52 | -0.35 | -0.6 |
| A3 12 months | 2026-01-02 | 12 | 50% | +0.94% | -1.88% | -0.47% | 0.50 | 30.1 | 2 | 2 | +1.13% | -1.26% | -0.86 | -1.17 | -0.68 | -0.2 |
| B5 cointegration | 2026-01-02 | 7 | 71% | +1.32% | -5.99% | -0.77% | 0.55 | 39.3 | 3 | 1 | +4.60% | -1.96% | -0.65 | -0.94 | -0.59 | +1.1 |
| B5 without screening | 2026-01-02 | 42 | 62% | +2.34% | -6.05% | -0.85% | 0.63 | 39.8 | 6 | 3 | +3.02% | -3.80% | -1.13 | -1.56 | -0.68 | +0.4 |
| B7 Kalman, fitted speed | 2026-01-02 | 5 | 60% | +0.31% | -4.37% | -1.56% | 0.11 | 12.2 | 3 | 2 | +0.55% | -2.18% | -1.88 | -1.99 | -0.83 | -5.3 |
| B7 Kalman, one-year memory | 2026-01-02 | 6 | 50% | +1.68% | -4.09% | -1.21% | 0.41 | 39.6 | 2 | 2 | +4.96% | -2.18% | -0.92 | -1.24 | -0.63 | +0.0 |
| B7 fitted speed, without screening | 2026-01-02 | 83 | 60% | +1.22% | -3.29% | -0.58% | 0.56 | 12.5 | 7 | 7 | +1.58% | -2.86% | -1.68 | -2.04 | -0.76 | -1.1 |
| B7 one-year memory, without screening | 2026-01-02 | 37 | 54% | +2.71% | -4.96% | -0.81% | 0.64 | 38.6 | 5 | 3 | +3.30% | -4.34% | -0.97 | -1.38 | -0.72 | +0.7 |
| B6 distance | 2026-01-02 | 63 | 65% | +2.66% | -2.85% | +0.74% | 1.74 | 51.8 | 11 | 7 | +5.92% | -4.75% | +1.34 | +2.43 | +2.44 | +1.7 |
| B6 cointegration | 2026-01-02 | 27 | 41% | +2.18% | -6.39% | -2.90% | 0.23 | 65.9 | 5 | 4 | +7.26% | -5.13% | -1.51 | -2.01 | -0.75 | +0.1 |
| B6 copula | 2026-01-02 | 122 | 53% | +1.39% | -3.66% | -0.97% | 0.43 | 58.1 | 9 | 8 | +3.93% | -3.39% | -1.39 | -1.95 | -0.85 | +0.5 |
| C10a monthly residual | 2026-01-02 | 12 | 17% | +1.32% | -1.16% | -0.75% | 0.23 | 30.1 | 1 | 6 | +0.89% | -0.91% | -1.77 | -2.31 | -0.90 | +0.0 |
| C10b monthly plain | 2026-01-02 | 12 | 50% | +0.62% | -1.17% | -0.28% | 0.53 | 30.1 | 4 | 3 | +1.28% | -0.83% | -0.51 | -0.72 | -0.62 | +0.1 |
| C10c weekly residual | 2026-01-02 | 52 | 29% | +0.47% | -0.54% | -0.25% | 0.36 | 6.9 | 4 | 7 | +0.40% | -0.35% | -2.20 | -2.99 | -0.99 | +1.0 |
| C10d weekly plain | 2026-01-02 | 52 | 37% | +0.61% | -0.68% | -0.21% | 0.52 | 6.9 | 3 | 6 | +0.51% | -0.43% | -1.50 | -2.18 | -0.84 | +1.4 |
| C10e Nasdaq against S&P 500 | 2026-01-02 | 16 | 38% | +0.75% | -0.88% | -0.27% | 0.51 | 6.7 | 3 | 5 | +0.57% | -0.66% | -1.31 | -1.73 | -0.73 | -0.2 |
| C10f five indices | 2026-01-02 | 57 | 65% | +0.45% | -0.23% | +0.21% | 3.63 | 1.1 | 9 | 2 | +0.88% | -0.48% | +2.46 | +8.34 | +14.92 | +5.1 |
| C10f Nasdaq (found here) | 2026-01-02 | 24 | 54% | +2.10% | -1.12% | +0.62% | 2.22 | 1.3 | 6 | 3 | +1.55% | -0.84% | +1.31 | +3.47 | +3.32 | +6.2 |

#### Buying against selling, after costs

A1, A2, pairs, C10f: number and mean per trade (pairs: the spread bought or sold). A3 and C10 a to e: yearly result of the bought and of the sold half; together they give the whole.

| Rule | Bought | Sold |
|---|---|---|
| A1 12 months | 49: -0.07R | 17: +0.07R |
| A1 6 months | 39: -0.12R | 27: -0.00R |
| A1 3 months | 32: -0.11R | 34: +0.01R |
| A1 1 month | 31: -0.12R | 35: +0.00R |
| A2 SMA 20/100 | 13: -0.49R | 16: +0.13R |
| A2 SMA 50/200 | 5: -0.69R | 8: -0.06R |
| A2 Donchian 20/10 | 26: -0.25R | 23: +0.32R |
| A2 Donchian 55/20 | 18: -0.73R | 18: -0.04R |
| A3 1 month | -10.22% a year | +2.65% a year |
| A3 3 months | -6.87% a year | +3.65% a year |
| A3 6 months | -7.08% a year | +4.52% a year |
| A3 9 months | -6.08% a year | +3.41% a year |
| A3 12 months | -8.93% a year | +3.41% a year |
| B5 cointegration | 4: +0.23% | 3: -2.10% |
| B5 without screening | 20: -0.72% | 22: -0.98% |
| B7 Kalman, fitted speed | 3: +0.10% | 2: -4.05% |
| B7 Kalman, one-year memory | 4: -0.17% | 2: -3.29% |
| B7 fitted speed, without screening | 42: -0.68% | 41: -0.47% |
| B7 one-year memory, without screening | 20: +0.15% | 17: -1.95% |
| B6 distance | 30: +0.98% | 33: +0.51% |
| B6 cointegration | 12: -2.48% | 15: -3.23% |
| B6 copula | 60: -0.02% | 62: -1.88% |
| C10a monthly residual | -12.02% a year | +3.26% a year |
| C10b monthly plain | -8.30% a year | +5.06% a year |
| C10c weekly residual | -13.25% a year | +0.79% a year |
| C10d weekly plain | -10.87% a year | +0.29% a year |
| C10e Nasdaq against S&P 500 | -1.27% a year | -4.61% a year |
| C10f five indices | 76: +0.62% | 57: +0.25% |
| C10f Nasdaq (found here) | 12: +0.70% | 12: +0.54% |

#### Costs under stress, net result a year

Slippage per side in spreads. Commission of 7 USD per lot and round turn is an assumption; only the .Z currencies can carry one, so gold and indices are left at zero. A1 and A2: rerun; the others: 0.007 % of the value of every currency position.

| Rule | Base | Slippage 0.5 | Slippage 1 | Swap x1.5 | Commission 7 USD |
|---|---|---|---|---|---|
| A1 12 months | -0.17% | -0.21% | -0.25% | -0.25% | -0.18% |
| A1 6 months | -0.37% | -0.41% | -0.44% | -0.43% | -0.38% |
| A1 3 months | -0.25% | -0.29% | -0.32% | -0.30% | -0.26% |
| A1 1 month | -0.30% | -0.33% | -0.37% | -0.36% | -0.30% |
| A2 SMA 20/100 | -0.40% | -0.43% | -0.47% | -0.52% | -0.42% |
| A2 SMA 50/200 | -0.33% | -0.32% | -0.32% | -0.36% | -0.32% |
| A2 Donchian 20/10 | +0.05% | -0.03% | -0.09% | -0.09% | +0.03% |
| A2 Donchian 55/20 | -1.06% | -1.07% | -1.09% | -1.13% | -1.08% |
| A3 1 month | -7.57% | -9.43% | -11.28% | -9.26% | -7.72% |
| A3 3 months | -3.22% | -4.45% | -5.69% | -4.62% | -3.31% |
| A3 6 months | -2.56% | -3.65% | -4.73% | -3.74% | -2.63% |
| A3 9 months | -2.67% | -3.58% | -4.49% | -3.57% | -2.74% |
| A3 12 months | -5.52% | -6.44% | -7.36% | -6.32% | -5.59% |
| B5 cointegration | -0.37% | -0.41% | -0.45% | -0.44% | -0.38% |
| B5 without screening | -2.54% | -2.73% | -2.93% | -3.44% | -2.55% |
| B7 Kalman, fitted speed | -0.56% | -0.59% | -0.62% | -0.56% | -0.56% |
| B7 Kalman, one-year memory | -0.51% | -0.54% | -0.57% | -0.56% | -0.51% |
| B7 fitted speed, without screening | -3.41% | -3.71% | -4.00% | -4.15% | -3.43% |
| B7 one-year memory, without screening | -2.14% | -2.32% | -2.50% | -3.04% | -2.15% |
| B6 distance | +3.08% | +2.83% | +2.59% | +1.66% | +3.07% |
| B6 cointegration | -2.44% | -2.55% | -2.65% | -3.61% | -2.44% |
| B6 copula | -4.87% | -5.30% | -5.72% | -8.45% | -4.91% |
| C10a monthly residual | -8.76% | -10.68% | -12.60% | -10.40% | -8.91% |
| C10b monthly plain | -3.24% | -5.10% | -6.95% | -5.10% | -3.38% |
| C10c weekly residual | -12.46% | -19.79% | -27.11% | -14.12% | -13.05% |
| C10d weekly plain | -10.59% | -17.62% | -24.66% | -12.34% | -11.13% |
| C10e Nasdaq against S&P 500 | -5.85% | -6.11% | -6.35% | -7.03% | -5.85% |
| C10f five indices | +11.91% | +11.54% | +11.12% | +11.83% | +11.91% |
| C10f Nasdaq (found here) | +14.63% | +14.51% | +14.33% | +14.47% | +14.63% |

#### Order of the events shuffled 10,000 times: largest drawdown of the summed results

Describes the risk of an unlucky order. It proves no edge. Place: share of the shuffled orders with a smaller or equal drawdown than the real one.

| Rule | Real order | Median | 95 % value | Place of the real one |
|---|---|---|---|---|
| A1 12 months | 0.2% | 0.4% | 0.6% | 1% |
| A1 6 months | 0.5% | 0.5% | 0.7% | 46% |
| A1 3 months | 0.4% | 0.5% | 0.7% | 9% |
| A1 1 month | 0.5% | 0.5% | 0.7% | 57% |
| A2 SMA 20/100 | 0.8% | 0.9% | 1.3% | 30% |
| A2 SMA 50/200 | 0.8% | 0.7% | 0.9% | 62% |
| A2 Donchian 20/10 | 0.9% | 0.9% | 1.4% | 40% |
| A2 Donchian 55/20 | 1.2% | 1.4% | 1.9% | 14% |
| A3 1 month | 9.8% | 8.4% | 9.8% | 94% |
| A3 3 months | 8.4% | 6.8% | 9.4% | 81% |
| A3 6 months | 5.8% | 6.4% | 8.4% | 37% |
| A3 9 months | 7.8% | 7.0% | 10.4% | 64% |
| A3 12 months | 6.8% | 8.1% | 10.9% | 21% |
| B5 cointegration | n/a | n/a | n/a | n/a |
| B5 without screening | 4.1% | 3.4% | 4.4% | 88% |
| B7 Kalman, fitted speed | n/a | n/a | n/a | n/a |
| B7 Kalman, one-year memory | n/a | n/a | n/a | n/a |
| B7 fitted speed, without screening | 4.3% | 4.0% | 4.9% | 75% |
| B7 one-year memory, without screening | 3.3% | 3.0% | 4.0% | 71% |
| B6 distance | 1.0% | 0.6% | 0.9% | 97% |
| B6 cointegration | 3.1% | 2.7% | 3.0% | 99% |
| B6 copula | 4.1% | 4.1% | 4.5% | 36% |
| C10a monthly residual | 9.0% | 9.3% | 11.4% | 38% |
| C10b monthly plain | 3.7% | 5.3% | 6.8% | 7% |
| C10c weekly residual | 12.8% | 13.3% | 15.0% | 23% |
| C10d weekly plain | 11.1% | 12.2% | 14.7% | 14% |
| C10e Nasdaq against S&P 500 | 6.6% | 5.7% | 7.5% | 79% |
| C10f five indices | 0.8% | 1.3% | 2.1% | 4% |
| C10f Nasdaq (found here) | 4.6% | 4.6% | 7.5% | 50% |

### How long a currency stays on one side

A3 1 month 36 days, A3 3 months 59 days, A3 6 months 73 days, A3 9 months 88 days, A3 12 months 96 days, C10a monthly residual 35 days, C10b monthly plain 36 days, C10c weekly residual 8 days, C10d weekly plain 9 days, C10e Nasdaq against S&P 500 9 days.

### Was the best variant luck? (to 2025)

**Deflated Sharpe:** chance that the best rule of a strategy is really above what the best of so many trials reaches by luck. 95 % is needed.

| Strategy | Best rule | Trials | Deflated Sharpe |
|---|---|---|---|
| A1 | A1 3 months | 28 | 0.9% |
| A2 | A2 SMA 20/100 | 28 | 1.5% |
| A3 | A3 12 months | 5 | 2.4% |
| B5 | B5 cointegration | 16 | 0.0% |
| B7 | B7 Kalman, fitted speed | 32 | 0.1% |
| B6 | B6 cointegration | 3 | 0.0% |
| C10 | C10a monthly residual | 5 | 4.3% |
| C10f | C10f five indices | 224 | 14.1% |
| C10f | C10f Nasdaq (found here) | 224 | 59.7% |

C10f was found among the 216 tests of H1 to H7, so 224 trials are counted for it.

**Probability of overfitting** (chance that the best variant of one half is below the middle in the other; below 20 % is wanted): pairs, 42 variants, 751 days: **12%**; A3 and C10, 10 variants, 1278 days: **57%**. A1 81 %, A2: see their tables. C10f, B5, B6 and B7 as rules: fewer than 10 variants, **not available**.

### Walk-forward

No parameter was ever fitted, so there is nothing to refit each year. What can be tested is choosing among the published variants by their past: each January the variant with the best Sharpe ratio so far is taken for one year.

| Strategy | From | Chosen variants | Result a year to 2025 | Mean of all variants | p (profit) | 2026 | Mean of all variants 2026 |
|---|---|---|---|---|---|---|---|
| A1 | 2020 | 2020: 12 months, 2021: 6 months, 2022: 6 months, 2023: 6 months, 2024: 3 months, 2025: 6 months, 2026: 3 months | -0.20% | -0.09% | 0.889 | -0.25% | -0.27% |
| A2 | 2020 | 2020: SMA 20/100, 2021: SMA 50/200, 2022: SMA 50/200, 2023: SMA 20/100, 2024: SMA 20/100, 2025: SMA 20/100, 2026: SMA 20/100 | -0.36% | -0.23% | 0.858 | -0.40% | -0.43% |
| A3 | 2020 | 2020: 12 months, 2021: 12 months, 2022: 12 months, 2023: 12 months, 2024: 12 months, 2025: 12 months, 2026: 12 months | -3.67% | -4.66% | 0.862 | -5.52% | -4.31% |
| B5 | 2020 | 2020: without screening, 2021: cointegration, 2022: cointegration, 2023: cointegration, 2024: cointegration, 2025: cointegration, 2026: cointegration | -1.21% | -1.69% | 0.986 | -0.37% | -1.45% |
| B7 | 2020 | 2020: Kalman, fitted speed, 2021: Kalman, fitted speed, 2022: Kalman, fitted speed, 2023: Kalman, fitted speed, 2024: Kalman, fitted speed, 2025: Kalman, fitted speed, 2026: Kalman, fitted speed | -0.20% | -1.64% | 0.720 | -0.56% | -1.65% |
| B6 | 2020 | 2020: distance, 2021: distance, 2022: distance, 2023: distance, 2024: distance, 2025: distance, 2026: cointegration | -1.46% | -2.40% | 0.980 | -2.44% | -1.41% |
| C10 | 2020 | 2020: weekly residual, 2021: Nasdaq against S&P 500, 2022: monthly plain, 2023: monthly plain, 2024: monthly plain, 2025: monthly residual, 2026: monthly residual | -5.57% | -5.49% | 0.965 | -8.76% | -8.18% |

C10f has one rule and no variants: walk-forward does not apply.

### What exists now, and what still cannot be computed

| Measurement | A1 | A2 | A3 | B5 | B6 | B7 | C10 a-e | C10f |
|---|---|---|---|---|---|---|---|---|
| Average win and loss, holding time, profit factor, streaks | yes | yes | yes | yes | yes | yes | yes | yes |
| Sortino, recovery, skew | yes | yes | yes | yes | yes | yes | yes | yes |
| Largest move for and against | hourly highs and lows | hourly highs and lows | daily closes of the basket | hourly closes of both legs | hourly closes of both legs | hourly closes of both legs | daily closes of the basket | hourly closes |
| Buying against selling | yes | yes | yes | yes | yes | yes | yes | yes |
| Volatility and regimes | see [M5_REGIMES](#p-m5_regimes) | see [M5_REGIMES](#p-m5_regimes) | see [M5_REGIMES](#p-m5_regimes) | see [M5_REGIMES](#p-m5_regimes) | see [M5_REGIMES](#p-m5_regimes) | see [M5_REGIMES](#p-m5_regimes) | see [M5_REGIMES](#p-m5_regimes) | see [M5_REGIMES](#p-m5_regimes) |
| Slippage, swap x1.5 | yes | yes | yes | yes | yes | yes | yes | yes |
| Commission stress (assumed 7 USD) | yes | yes | yes | yes | yes | yes | yes | yes |
| Deflated Sharpe | yes | yes | yes | yes | yes | yes | yes | yes |
| Probability of overfitting | yes | yes | with C10 | single pairs, with B7 | **not available**: 3 variants | single pairs, with B5 | with A3 | **not available**: 1 rule |
| Shuffled order | yes | yes | yes | yes | yes | yes | yes | yes |
| Walk-forward by choice of variant | yes | yes | yes | yes | yes | yes | yes | does not apply |

**Data that would be needed for the rest:** the commission from the account's contract terms; real fills for slippage; ticks before 2026 for moves inside an hour; swap rates of earlier years.

*Source: `docs/results/M5_MEASUREMENTS.md`*


---

# Part 4. Tables of Phase 3B

<a id="p-m5_classes"></a>

## Phase 3B: final classes

Generated by `scripts/m5_classes.py`; rule fixed beforehand in [M5_3B_PROTOCOL](docs/M5_3B_PROTOCOL.md), section 10. After modelled costs, 10 % volatility target, to 31 December 2025. Inconclusive: the interval still contains a Sharpe ratio of 0.5, so a useful profit is not excluded. Rejected: it is excluded. **Validated: none.**

### Rules

| Rule | Sharpe | 95 % interval | Class |
|---|---|---|---|
| A1 12 months | -0.18 | -0.90 to +0.55 | inconclusive |
| A1 6 months | -0.43 | -1.15 to +0.28 | **rejected in this form** |
| A1 3 months | -0.38 | -1.02 to +0.26 | **rejected in this form** |
| A1 1 month | -0.32 | -1.02 to +0.38 | **rejected in this form** |
| A2 SMA 20/100 | -0.05 | -0.73 to +0.63 | inconclusive |
| A2 SMA 50/200 | -0.25 | -0.93 to +0.44 | **rejected in this form** |
| A2 Donchian 20/10 | -0.50 | -1.08 to +0.08 | **rejected in this form** |
| A2 Donchian 55/20 | -0.27 | -0.88 to +0.33 | **rejected in this form** |
| A3 1 month | -1.23 | -1.93 to -0.52 | **rejected in this form** |
| A3 3 months | -0.93 | -1.61 to -0.24 | **rejected in this form** |
| A3 6 months | -0.66 | -1.39 to +0.06 | **rejected in this form** |
| A3 9 months | -0.54 | -1.19 to +0.12 | **rejected in this form** |
| A3 12 months | -0.26 | -1.02 to +0.49 | **rejected in this form** |
| B5 published | -0.60 | -1.22 to +0.01 | **rejected in this form** |
| B5 unscreened | -1.26 | -1.95 to -0.56 | **rejected in this form** |
| B7 fitted | -0.76 | -1.74 to +0.23 | **rejected in this form** |
| B7 one-year | -0.79 | -1.53 to -0.05 | **rejected in this form** |
| B7 fitted, unscreened | -1.26 | -2.06 to -0.46 | **rejected in this form** |
| B7 one-year, unscreened | -1.30 | -2.01 to -0.59 | **rejected in this form** |
| B6 distance | -0.64 | -1.29 to +0.00 | **rejected in this form** |
| B6 cointegration | -0.65 | -1.23 to -0.07 | **rejected in this form** |
| B6 copula | -2.38 | -3.09 to -1.67 | **rejected in this form** |
| C10a monthly residual | -0.34 | -1.12 to +0.44 | **rejected in this form** |
| C10b monthly plain | -0.29 | -1.05 to +0.47 | **rejected in this form** |
| C10c weekly residual | -1.42 | -2.16 to -0.68 | **rejected in this form** |
| C10d weekly plain | -1.06 | -1.83 to -0.29 | **rejected in this form** |
| C10e Nasdaq / S&P 500 | -0.75 | -1.58 to +0.08 | **rejected in this form** |
| C10f five indices | +0.62 | -0.12 to +1.35 | exploratory, worth following (already followed forward) |
| C10f Nasdaq (found here) | +1.03 | +0.16 to +1.89 | exploratory; found on this market, so its result proves nothing |

### Portfolios

| Portfolio | Sharpe | 95 % interval | Class |
|---|---|---|---|
| S7 EC | -1.43 | -2.12 to -0.73 | **rejected in this form** |
| S7 ER | -1.59 | -2.33 to -0.85 | **rejected in this form** |
| S7 IV | -1.78 | -2.51 to -1.05 | **rejected in this form** |
| S7 CA | -1.74 | -2.50 to -0.98 | **rejected in this form** |
| S7 RG1 | -1.26 | -1.95 to -0.57 | **rejected in this form** |
| S7 RG2 | -0.45 | -1.28 to +0.38 | **rejected in this form** |
| S8 EC | -0.52 | -1.33 to +0.30 | **rejected in this form** |
| S8 ER | -1.28 | -2.00 to -0.56 | **rejected in this form** |
| S8 IV | -1.33 | -2.03 to -0.63 | **rejected in this form** |
| S8 CA | -1.20 | -1.92 to -0.48 | **rejected in this form** |
| S8 RG1 | -0.82 | -1.52 to -0.12 | **rejected in this form** |
| S8 RG2 | -0.29 | -1.12 to +0.54 | inconclusive |
| ALL28 | -1.63 | -2.33 to -0.94 | **rejected in this form** |
| WF | -0.57 | -1.49 to +0.36 | **rejected in this form** |
| V1 trend vote | -0.13 | -0.81 to +0.55 | inconclusive |
| V2 currency vote | -0.38 | -1.08 to +0.33 | **rejected in this form** |
| V3 pairs vote | -1.20 | -1.94 to -0.45 | **rejected in this form** |

### Pairs of strategies

| Pair | Sharpe | 95 % interval | Class |
|---|---|---|---|
| A1+A2 | -0.28 | -0.96 to +0.39 | **rejected in this form** |
| A1+A3 | -0.65 | -1.33 to +0.02 | **rejected in this form** |
| A1+B5 | -0.56 | -1.33 to +0.21 | **rejected in this form** |
| A1+B6 | -1.48 | -2.21 to -0.74 | **rejected in this form** |
| A1+B7 | -0.47 | -1.25 to +0.31 | **rejected in this form** |
| A1+C10 | -0.17 | -1.02 to +0.68 | inconclusive |
| A1+C10f | +0.25 | -0.50 to +0.99 | inconclusive |
| A2+A3 | -0.57 | -1.22 to +0.09 | **rejected in this form** |
| A2+B5 | -0.57 | -1.25 to +0.11 | **rejected in this form** |
| A2+B6 | -1.48 | -2.15 to -0.81 | **rejected in this form** |
| A2+B7 | -0.48 | -1.19 to +0.23 | **rejected in this form** |
| A2+C10 | -0.35 | -1.19 to +0.49 | **rejected in this form** |
| A2+C10f | +0.27 | -0.53 to +1.07 | inconclusive |
| A3+B5 | -1.23 | -2.00 to -0.47 | **rejected in this form** |
| A3+B6 | -2.03 | -2.80 to -1.25 | **rejected in this form** |
| A3+B7 | -1.05 | -1.73 to -0.36 | **rejected in this form** |
| A3+C10 | -1.61 | -2.41 to -0.82 | **rejected in this form** |
| A3+C10f | -0.06 | -0.95 to +0.82 | inconclusive |
| B5+B6 | -1.92 | -2.63 to -1.21 | **rejected in this form** |
| B5+B7 | -0.75 | -1.71 to +0.21 | **rejected in this form** |
| B5+C10 | -0.54 | -1.28 to +0.20 | **rejected in this form** |
| B5+C10f | +0.18 | -0.51 to +0.86 | inconclusive |
| B6+B7 | -1.73 | -2.62 to -0.84 | **rejected in this form** |
| B6+C10 | -1.28 | -2.02 to -0.55 | **rejected in this form** |
| B6+C10f | -0.62 | -1.22 to -0.02 | **rejected in this form** |
| B7+C10 | -0.41 | -1.24 to +0.43 | **rejected in this form** |
| B7+C10f | -0.08 | -0.77 to +0.62 | inconclusive |
| C10+C10f | +0.14 | -0.61 to +0.89 | inconclusive |

*Source: `docs/results/M5_CLASSES.md`*

<a id="p-m5_benchmark"></a>

## Phase 3B: annual benchmark

Generated by `scripts/m5_benchmark.py`; definitions in [M5_3B_PROTOCOL](docs/M5_3B_PROTOCOL.md), section 3. Every figure per rule and year, also those not printed here: `results/m5_annual.csv`. Daily returns: `results/m5_returns.csv` (native, net and gross), `results/m5_normalised.csv`.

**Two views.** *Native:* the rule's own position size. A1 and A2 risk 0.5 % per trade on one sixth of the capital each, the rankings hold twice the capital, so the sizes of these figures say nothing about quality. *Normalised:* every rule is brought to about 10 % volatility a year with a factor that uses only earlier days. Only this view compares strategies.

**Not complete:** 2018 (warm-up, gold and Nasdaq from September), the first year of every rule, 2026 (to 30 December). C10a and C10b start in 2021. 2026 is a used year. Modelled costs.

### Implementation status

| Strategy | Status | Rules compared here |
|---|---|---|
| A1 | implemented, tested | A1 12 months, A1 6 months, A1 3 months, A1 1 month |
| A2 | implemented, tested, compared with MT5 | A2 SMA 20/100, A2 SMA 50/200, A2 Donchian 20/10, A2 Donchian 55/20 |
| A3 | implemented, tested | A3 1 month, A3 3 months, A3 6 months, A3 9 months, A3 12 months |
| A4 | **not implemented:** no futures curve | none |
| B5 | implemented, tested | B5 published, B5 unscreened |
| B6 | implemented, tested | B6 distance, B6 cointegration, B6 copula |
| B7 | implemented, tested | B7 fitted, B7 one-year, B7 fitted, unscreened, B7 one-year, unscreened |
| C8 | **not implemented:** no interest rates | none |
| C9 | **not implemented:** no prices per expiry | none |
| C10 | implemented, tested | C10a monthly residual, C10b monthly plain, C10c weekly residual, C10d weekly plain, C10e Nasdaq / S&P 500 |
| C11 | **not implemented:** no price indices | none |
| D12 | **not implemented:** no commodity futures | none |

C10f, the volatility-jump rule, is the project's own observation and not one of the 12. On the Nasdaq it was found, so that line proves nothing.

### Net return per year, normalised to 10 % volatility

Compounded, from first to last equity of the year. Empty: not enough history. The largest factor shows how much a rule had to be enlarged.

| Rule | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 | Median factor |
|---|---|---|---|---|---|---|---|---|---|---|
| A1 12 months |  | +0.5% | -9.5% | -6.5% | +10.9% | -8.6% | -5.7% | +4.7% | -6.5% | 25.2 |
| A1 6 months |  | +0.1% | -11.7% | -1.5% | +5.7% | -12.5% | -1.0% | -12.7% | -13.3% | 25.2 |
| A1 3 months | -0.6% | -15.7% | -9.0% | -4.1% | +13.7% | -11.0% | -2.3% | -1.2% | -7.5% | 24.2 |
| A1 1 month | -4.6% | -19.4% | +4.7% | -6.4% | -5.1% | -5.6% | -4.3% | +15.5% | -6.7% | 23.0 |
| A2 SMA 20/100 |  | -2.2% | -4.5% | +6.4% | +14.9% | -5.6% | -7.8% | -7.1% | -6.0% | 10.8 |
| A2 SMA 50/200 |  | +6.6% | -1.1% | -1.7% | -3.1% | -6.7% | +0.7% | -16.4% | -6.4% | 12.8 |
| A2 Donchian 20/10 | -2.0% | -14.6% | -8.6% | -11.2% | -0.8% | +2.8% | -3.0% | -8.2% | -0.7% | 8.3 |
| A2 Donchian 55/20 | +0.7% | -12.6% | -1.4% | -10.3% | +10.1% | -8.6% | -6.7% | +3.8% | -9.7% | 9.2 |
| A3 1 month | -15.7% | -24.4% | +4.1% | -20.2% | -13.9% | -11.7% | -14.3% | +2.2% | -13.0% | 1.4 |
| A3 3 months | -13.6% | -19.2% | -4.3% | -20.1% | -6.9% | -9.0% | -9.0% | +11.3% | -5.5% | 1.4 |
| A3 6 months |  | -13.4% | +11.5% | -13.9% | -7.3% | -8.6% | -13.2% | -7.1% | -4.7% | 1.5 |
| A3 9 months |  | -16.9% | +0.6% | -9.2% | -10.5% | -1.1% | -2.6% | -3.0% | -3.8% | 1.3 |
| A3 12 months |  | -5.6% | +7.9% | -9.9% | +4.2% | -7.6% | -4.9% | -6.9% | -10.7% | 1.3 |
| B5 published |  | +0.0% | -8.7% | -8.5% | +4.5% | +0.0% | -19.9% | -0.2% | -7.5% | 26.6 |
| B5 unscreened |  | -1.0% | -19.1% | -6.9% | -16.7% | -1.2% | -16.7% | -25.4% | -17.6% | 4.7 |
| B7 fitted |  | +0.0% | -30.7% | -1.8% | +8.7% | +0.0% | -22.6% | +0.2% | -15.6% | 22.8 |
| B7 one-year |  | +0.0% | -13.2% | -8.9% | +2.8% | +0.0% | -19.6% | -0.2% | -10.7% | 26.9 |
| B7 fitted, unscreened |  | -0.1% | -22.4% | -5.3% | -20.4% | -24.8% | -16.7% | -10.6% | -22.4% | 5.4 |
| B7 one-year, unscreened |  | -2.1% | -18.8% | -8.9% | -18.9% | +0.8% | -17.6% | -23.2% | -17.2% | 4.8 |
| B6 distance |  | +4.6% | -5.4% | +2.6% | -7.5% | -2.5% | -19.0% | -19.6% | +32.0% | 6.2 |
| B6 cointegration |  | +0.4% | -7.7% | -9.0% | -6.0% | -12.7% | -4.9% | -8.8% | -12.6% | 15.6 |
| B6 copula |  | +0.4% | -19.8% | -27.3% | -26.8% | -13.3% | -21.9% | -36.3% | -15.6% | 4.7 |
| C10a monthly residual |  |  |  | -0.7% | -1.0% | -5.4% | +5.9% | -16.6% | -18.1% | 1.7 |
| C10b monthly plain |  |  |  | +8.1% | +2.3% | -6.8% | -0.7% | -17.6% | -6.8% | 1.4 |
| C10c weekly residual |  | -4.9% | -31.1% | -19.8% | -14.4% | -9.7% | -23.9% | -7.4% | -21.5% | 1.6 |
| C10d weekly plain |  | -5.5% | -18.9% | -19.1% | -5.9% | -12.1% | -22.7% | +2.2% | -16.3% | 1.3 |
| C10e Nasdaq / S&P 500 |  |  | +2.6% | -4.7% | +1.4% | -18.4% | -15.4% | -0.8% | -9.6% | 2.6 |
| C10f five indices |  | -2.3% | +19.2% | +13.9% | +3.7% | -1.9% | -2.5% | +29.8% | +36.1% | 2.1 |
| C10f Nasdaq (found here) |  | -0.9% | +41.1% | +13.2% | +2.0% | +5.6% | +9.6% | +34.7% | +19.1% | 1.3 |

### Net return per year, native size (gross in brackets)

| Rule | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |
|---|---|---|---|---|---|---|---|---|---|
| A1 12 months | +0.0% (+0.0%) | -0.0% (+0.2%) | -0.3% (-0.1%) | -0.3% (-0.0%) | +0.4% (+0.5%) | -0.5% (-0.3%) | -0.2% (+0.0%) | +0.2% (+0.4%) | -0.2% (+0.0%) |
| A1 6 months | +0.1% (+0.1%) | -0.2% (+0.1%) | -0.3% (-0.0%) | -0.0% (+0.2%) | +0.3% (+0.3%) | -0.5% (-0.3%) | -0.0% (+0.3%) | -0.5% (-0.3%) | -0.4% (-0.2%) |
| A1 3 months | +0.3% (+0.3%) | -0.7% (-0.4%) | -0.3% (-0.1%) | -0.1% (+0.1%) | +0.6% (+0.7%) | -0.4% (-0.2%) | -0.1% (+0.2%) | -0.0% (+0.2%) | -0.3% (-0.1%) |
| A1 1 month | -0.5% (-0.3%) | -0.8% (-0.6%) | +0.2% (+0.5%) | -0.3% (-0.1%) | -0.2% (-0.1%) | -0.4% (-0.2%) | -0.1% (+0.1%) | +0.6% (+0.9%) | -0.3% (-0.1%) |
| A2 SMA 20/100 | -0.1% (-0.0%) | -0.7% (-0.2%) | -0.5% (-0.4%) | +0.5% (+0.8%) | +1.7% (+1.8%) | -0.4% (+0.1%) | -0.5% (-0.2%) | -0.5% (-0.1%) | -0.4% (-0.2%) |
| A2 SMA 50/200 | +0.0% (+0.0%) | -0.2% (-0.2%) | +0.3% (+0.6%) | -0.1% (+0.3%) | -0.2% (-0.0%) | -0.3% (-0.1%) | +0.1% (+0.5%) | -1.8% (-1.4%) | -0.3% (-0.3%) |
| A2 Donchian 20/10 | -0.1% (+0.0%) | -1.6% (-1.0%) | -1.0% (-0.4%) | -1.3% (-0.9%) | +0.1% (+0.3%) | +0.3% (+0.8%) | -0.3% (+0.2%) | -1.1% (-0.7%) | +0.0% (+0.4%) |
| A2 Donchian 55/20 | -0.1% (+0.1%) | -1.1% (-0.6%) | +0.1% (+0.5%) | -1.0% (-0.7%) | +1.0% (+1.2%) | -0.8% (-0.4%) | -0.6% (-0.2%) | +0.5% (+1.0%) | -1.1% (-0.9%) |
| A3 1 month | -15.3% (-12.0%) | -18.4% (-14.1%) | -0.4% (+5.1%) | -12.9% (-8.5%) | -11.8% (-7.2%) | -8.9% (-3.8%) | -9.4% (-3.9%) | +0.8% (+5.5%) | -7.7% (-2.6%) |
| A3 3 months | -13.4% (-10.5%) | -13.3% (-8.7%) | -7.1% (-2.3%) | -13.2% (-9.6%) | -4.3% (-0.1%) | -4.9% (-1.2%) | -6.0% (-1.0%) | +7.1% (+10.9%) | -3.4% (+0.6%) |
| A3 6 months | -0.7% (+1.3%) | -13.5% (-8.9%) | -0.2% (+6.1%) | -9.0% (-5.9%) | -3.8% (-0.2%) | -5.4% (-1.4%) | -7.9% (-3.1%) | -4.8% (-1.1%) | -2.8% (+0.7%) |
| A3 9 months | -3.5% (-2.6%) | -14.7% (-9.6%) | -7.5% (-1.1%) | -6.9% (-4.5%) | -5.3% (-1.5%) | +1.0% (+4.6%) | -1.3% (+3.5%) | -2.1% (+2.5%) | -2.9% (-0.2%) |
| A3 12 months |  | +0.0% (+4.7%) | -8.3% (-1.5%) | -7.7% (-5.0%) | +4.4% (+7.7%) | -5.0% (-1.4%) | -2.3% (+2.4%) | -5.0% (-0.6%) | -5.7% (-3.2%) |
| B5 published |  | -0.5% (-0.3%) | -0.2% (+0.1%) | -0.5% (-0.2%) | +0.2% (+0.3%) | +0.0% (+0.0%) | -1.1% (-0.4%) | -0.0% (+0.1%) | -0.4% (+0.3%) |
| B5 unscreened |  | +0.1% (+0.9%) | -5.9% (-4.8%) | -1.2% (+0.3%) | -3.8% (-0.8%) | -0.2% (+1.8%) | -2.1% (+0.6%) | -5.6% (-3.5%) | -2.6% (+0.1%) |
| B7 fitted |  | +0.3% (+0.3%) | -0.5% (-0.2%) | -0.1% (-0.0%) | +0.4% (+0.5%) | +0.0% (+0.0%) | -1.1% (-0.9%) | +0.0% (+0.1%) | -0.6% (-0.1%) |
| B7 one-year |  | -0.5% (-0.3%) | -0.9% (-0.5%) | -0.6% (-0.3%) | +0.1% (+0.2%) | +0.0% (+0.0%) | -1.1% (-0.4%) | -0.0% (+0.1%) | -0.5% (+0.1%) |
| B7 fitted, unscreened |  | +1.4% (+1.7%) | -4.9% (-3.3%) | -0.4% (+0.6%) | -3.2% (-1.5%) | -5.0% (-3.6%) | -2.2% (-0.9%) | -1.4% (-0.1%) | -3.5% (-1.2%) |
| B7 one-year, unscreened |  | -0.1% (+0.6%) | -6.3% (-5.0%) | -1.5% (-0.3%) | -4.6% (-1.2%) | +0.2% (+2.1%) | -2.2% (-0.2%) | -4.7% (-3.8%) | -2.2% (+1.1%) |
| B6 distance |  | +0.9% (+1.6%) | -1.0% (+0.5%) | +0.3% (+0.9%) | -1.5% (+2.0%) | -0.1% (+1.3%) | -2.0% (-0.2%) | -4.6% (-0.9%) | +3.2% (+6.5%) |
| B6 cointegration |  | -0.1% (+0.1%) | -0.1% (+0.3%) | -0.7% (+0.3%) | -0.4% (-0.2%) | -1.0% (-0.5%) | -0.3% (+0.1%) | -0.4% (-0.2%) | -2.5% (-0.0%) |
| B6 copula |  | -0.7% (+1.7%) | -4.6% (-0.1%) | -5.3% (+2.2%) | -7.1% (-0.4%) | -2.5% (+2.4%) | -3.4% (+2.9%) | -8.9% (-1.6%) | -4.9% (+2.8%) |
| C10a monthly residual |  |  |  | -1.6% (+3.3%) | -0.1% (+5.9%) | -4.2% (+0.1%) | +3.3% (+9.4%) | -7.7% (-2.3%) | -8.7% (-3.7%) |
| C10b monthly plain |  |  |  | +1.8% (+6.2%) | +1.6% (+7.1%) | -7.0% (-2.6%) | -0.1% (+5.5%) | -11.2% (-5.6%) | -3.5% (+2.2%) |
| C10c weekly residual |  | -4.2% (+6.2%) | -17.1% (-8.0%) | -11.5% (-1.1%) | -8.8% (+2.0%) | -6.9% (+4.9%) | -14.7% (-4.3%) | -4.0% (+7.5%) | -12.1% (-2.0%) |
| C10d weekly plain |  | -7.2% (+2.9%) | -9.1% (+0.6%) | -12.2% (-2.6%) | -2.3% (+9.6%) | -9.3% (+1.8%) | -15.2% (-4.6%) | +3.2% (+16.4%) | -10.5% (-0.3%) |
| C10e Nasdaq / S&P 500 |  | -0.6% (-0.4%) | -0.2% (+3.3%) | -4.0% (-2.8%) | +0.6% (+2.6%) | -7.8% (-6.6%) | -6.0% (-3.9%) | -0.2% (+0.6%) | -5.9% (-3.4%) |
| C10f five indices |  | -1.0% (-0.5%) | +11.6% (+12.4%) | +7.8% (+8.5%) | +1.8% (+2.8%) | -0.8% (-0.1%) | -0.9% (-0.1%) | +12.9% (+13.8%) | +12.8% (+13.6%) |
| C10f Nasdaq (found here) |  | -0.7% (+0.1%) | +41.9% (+43.2%) | +12.6% (+13.5%) | +2.3% (+3.0%) | +2.8% (+3.4%) | +3.7% (+4.6%) | +24.6% (+25.7%) | +15.4% (+16.2%) |

### All years together, normalised, to 31 December 2025

Four separate views, no overall ranking. 95 % interval: arithmetic mean a year. Positive years: complete years only.

| Rule | From | Return a year, compounded | 95 % interval | Sharpe | Sortino | Largest drawdown | Recovery | Positive years | Spread of the years | 2026 return | 2026 Sharpe |
|---|---|---|---|---|---|---|---|---|---|---|---|
| A1 12 months | 2019-08-01 | -2.4% | -9.5% to +5.8% | -0.18 | -0.24 | 29% | -0.50 | 2 of 6 | 7.6% | -6.5% | -0.52 |
| A1 6 months | 2019-02-01 | -5.0% | -12.0% to +3.0% | -0.43 | -0.58 | 36% | -0.80 | 1 of 6 | 7.1% | -13.3% | -1.16 |
| A1 3 months | 2018-11-01 | -4.5% | -10.8% to +2.8% | -0.38 | -0.52 | 33% | -0.85 | 1 of 7 | 8.8% | -7.5% | -0.65 |
| A1 1 month | 2018-10-01 | -3.8% | -10.8% to +4.1% | -0.32 | -0.45 | 38% | -0.66 | 2 of 7 | 9.9% | -6.7% | -0.57 |
| A2 SMA 20/100 | 2019-04-01 | -1.1% | -7.8% to +6.7% | -0.05 | -0.07 | 25% | -0.25 | 2 of 6 | 8.4% | -6.0% | -0.43 |
| A2 SMA 50/200 | 2019-08-01 | -3.5% | -11.0% to +5.2% | -0.25 | -0.34 | 33% | -0.54 | 1 of 6 | 5.7% | -6.4% | -0.68 |
| A2 Donchian 20/10 | 2018-09-03 | -6.2% | -12.3% to +0.9% | -0.50 | -0.70 | 40% | -0.95 | 1 of 7 | 5.7% | -0.7% | -0.01 |
| A2 Donchian 55/20 | 2018-10-01 | -3.6% | -9.8% to +3.7% | -0.27 | -0.38 | 33% | -0.72 | 2 of 7 | 7.6% | -9.7% | -0.87 |
| A3 1 month | 2018-09-03 | -12.9% | -20.8% to -5.7% | -1.23 | -1.64 | 67% | -0.96 | 2 of 7 | 9.9% | -13.0% | -1.14 |
| A3 3 months | 2018-11-01 | -10.0% | -17.4% to -2.6% | -0.93 | -1.26 | 61% | -0.89 | 1 of 7 | 9.7% | -5.5% | -0.45 |
| A3 6 months | 2019-02-01 | -7.6% | -15.3% to +0.7% | -0.66 | -0.91 | 51% | -0.79 | 1 of 6 | 8.5% | -4.7% | -0.37 |
| A3 9 months | 2019-05-01 | -6.4% | -13.3% to +1.3% | -0.54 | -0.73 | 41% | -0.88 | 1 of 6 | 4.1% | -3.8% | -0.27 |
| A3 12 months | 2019-08-01 | -3.6% | -11.8% to +5.7% | -0.26 | -0.38 | 42% | -0.43 | 2 of 6 | 6.6% | -10.7% | -0.89 |
| B5 published | 2019-08-01 | -5.3% | -10.3% to +0.1% | -0.60 | -0.83 | 32% | -0.92 | 1 of 6 | 8.0% | -7.5% | -0.53 |
| B5 unscreened | 2019-07-01 | -13.4% | -21.4% to -6.2% | -1.26 | -1.64 | 62% | -0.99 | 0 of 6 | 8.0% | -17.6% | -1.52 |
| B7 fitted | 2019-09-02 | -8.2% | -18.2% to +2.4% | -0.76 | -0.84 | 47% | -0.90 | 2 of 6 | 14.0% | -15.6% | -1.88 |
| B7 one-year | 2019-08-01 | -6.3% | -12.0% to -0.4% | -0.79 | -1.01 | 36% | -0.96 | 1 of 6 | 8.1% | -10.7% | -0.82 |
| B7 fitted, unscreened | 2019-08-01 | -15.6% | -26.3% to -5.9% | -1.26 | -1.61 | 72% | -0.88 | 0 of 6 | 6.8% | -22.4% | -1.75 |
| B7 one-year, unscreened | 2019-07-01 | -13.6% | -21.8% to -6.3% | -1.30 | -1.68 | 63% | -1.00 | 1 of 6 | 8.1% | -17.2% | -1.39 |
| B6 distance | 2019-08-01 | -7.5% | -14.5% to +0.0% | -0.64 | -0.90 | 45% | -0.82 | 1 of 6 | 8.2% | +32.0% | +1.85 |
| B6 cointegration | 2019-08-01 | -7.4% | -13.4% to -0.8% | -0.65 | -0.88 | 42% | -0.94 | 0 of 6 | 2.5% | -12.6% | -0.71 |
| B6 copula | 2019-08-01 | -22.5% | -32.4% to -17.5% | -2.38 | -2.93 | 83% | -0.92 | 0 of 6 | 7.1% | -15.6% | -1.18 |
| C10a monthly residual | 2021-08-02 | -4.2% | -12.3% to +4.8% | -0.34 | -0.49 | 21% | -0.80 | 1 of 4 | 8.2% | -18.1% | -1.77 |
| C10b monthly plain | 2021-08-02 | -3.7% | -11.3% to +5.0% | -0.29 | -0.42 | 28% | -0.48 | 1 of 4 | 7.6% | -6.8% | -0.55 |
| C10c weekly residual | 2019-08-01 | -17.2% | -27.6% to -8.6% | -1.42 | -1.80 | 72% | -0.96 | 0 of 6 | 8.2% | -21.5% | -1.93 |
| C10d weekly plain | 2019-08-01 | -12.8% | -22.2% to -3.6% | -1.06 | -1.37 | 61% | -0.97 | 1 of 6 | 8.6% | -16.3% | -1.35 |
| C10e Nasdaq / S&P 500 | 2020-05-01 | -6.4% | -13.2% to +0.6% | -0.75 | -1.02 | 37% | -0.82 | 1 of 5 | 7.9% | -9.6% | -0.81 |
| C10f five indices | 2019-11-01 | +8.8% | -1.8% to +21.0% | +0.62 | +1.25 | 12% | +5.09 | 4 of 6 | 11.7% | +36.1% | +2.42 |
| C10f Nasdaq (found here) | 2019-11-01 | +15.6% | +2.5% to +28.8% | +1.03 | +2.01 | 11% | +6.73 | 6 of 6 | 14.8% | +19.1% | +1.17 |

### Leaders and last places per year (normalised)

Best three and worst rule by return, best by Sharpe ratio, smallest drawdown. Rules with fewer than 10 days with a result in the year are left out: a rule that does not trade has no drawdown.

| Year | Rules | Best three | Worst | Best Sharpe | Smallest drawdown | Rules above zero |
|---|---|---|---|---|---|---|
| 2018 | 4 | A2 Donchian 55/20 +0.7%; A2 Donchian 20/10 -2.0%; A1 1 month -4.6% | A3 1 month -15.7% | A2 Donchian 55/20 +0.57 | A2 Donchian 55/20 3.0% | 1 of 4 |
| 2019 | 21 | A2 SMA 50/200 +6.6%; B6 distance +4.6%; A1 12 months +0.5% | A3 1 month -24.4% | A2 SMA 50/200 +0.86 | B6 cointegration 1.8% | 6 of 21 |
| 2020 | 27 | C10f Nasdaq (found here) +41.1%; C10f five indices +19.2%; A3 6 months +11.5% | C10c weekly residual -31.1% | C10f Nasdaq (found here) +1.77 | C10e Nasdaq / S&P 500 5.3% | 8 of 27 |
| 2021 | 29 | C10f five indices +13.9%; C10f Nasdaq (found here) +13.2%; C10b monthly plain +8.1% | B6 copula -27.3% | C10f five indices +1.80 | B7 fitted 3.1% | 5 of 29 |
| 2022 | 29 | A2 SMA 20/100 +14.9%; A1 3 months +13.7%; A1 12 months +10.9% | B6 copula -26.8% | B7 fitted +1.92 | B7 fitted 1.1% | 13 of 29 |
| 2023 | 26 | C10f Nasdaq (found here) +5.6%; A2 Donchian 20/10 +2.8%; B7 one-year, unscreened +0.8% | B7 fitted, unscreened -24.8% | C10f Nasdaq (found here) +0.59 | C10f five indices 4.1% | 3 of 26 |
| 2024 | 29 | C10f Nasdaq (found here) +9.6%; C10a monthly residual +5.9%; A2 SMA 50/200 +0.7% | C10c weekly residual -23.9% | C10f Nasdaq (found here) +0.85 | C10a monthly residual 8.0% | 3 of 29 |
| 2025 | 28 | C10f Nasdaq (found here) +34.7%; C10f five indices +29.8%; A1 1 month +15.5% | B6 copula -36.3% | A1 1 month +1.38 | B5 published 3.1% | 8 of 28 |
| 2026 | 29 | C10f five indices +36.1%; B6 distance +32.0%; C10f Nasdaq (found here) +19.1% | B7 fitted, unscreened -22.4% | C10f five indices +2.42 | C10f five indices 2.1% | 3 of 29 |

The place of a rule changes strongly from year to year: rank correlation between neighbouring years 2019/2020 -0.46, 2020/2021 +0.17, 2021/2022 +0.46, 2022/2023 +0.09, 2023/2024 +0.37, 2024/2025 +0.12, 2025/2026 +0.40. Near zero means last year's leader says nothing about the next.

### Strongest and weakest year of every rule (native, complete years and 2026)

| Rule | Strongest | Weakest |
|---|---|---|
| A1 12 months | 2022: +0.4% | 2023: -0.5% |
| A1 6 months | 2022: +0.3% | 2025: -0.5% |
| A1 3 months | 2022: +0.6% | 2019: -0.7% |
| A1 1 month | 2025: +0.6% | 2019: -0.8% |
| A2 SMA 20/100 | 2022: +1.7% | 2019: -0.7% |
| A2 SMA 50/200 | 2020: +0.3% | 2025: -1.8% |
| A2 Donchian 20/10 | 2023: +0.3% | 2019: -1.6% |
| A2 Donchian 55/20 | 2022: +1.0% | 2019: -1.1% |
| A3 1 month | 2025: +0.8% | 2019: -18.4% |
| A3 3 months | 2025: +7.1% | 2018: -13.4% |
| A3 6 months | 2020: -0.2% | 2019: -13.5% |
| A3 9 months | 2023: +1.0% | 2019: -14.7% |
| A3 12 months | 2022: +4.4% | 2020: -8.3% |
| B5 published | 2022: +0.2% | 2024: -1.1% |
| B5 unscreened | 2019: +0.1% | 2020: -5.9% |
| B7 fitted | 2022: +0.4% | 2024: -1.1% |
| B7 one-year | 2022: +0.1% | 2024: -1.1% |
| B7 fitted, unscreened | 2019: +1.4% | 2023: -5.0% |
| B7 one-year, unscreened | 2023: +0.2% | 2020: -6.3% |
| B6 distance | 2026: +3.2% | 2025: -4.6% |
| B6 cointegration | 2019: -0.1% | 2026: -2.5% |
| B6 copula | 2019: -0.7% | 2025: -8.9% |
| C10a monthly residual | 2024: +3.3% | 2026: -8.7% |
| C10b monthly plain | 2021: +1.8% | 2025: -11.2% |
| C10c weekly residual | 2025: -4.0% | 2020: -17.1% |
| C10d weekly plain | 2025: +3.2% | 2024: -15.2% |
| C10e Nasdaq / S&P 500 | 2022: +0.6% | 2023: -7.8% |
| C10f five indices | 2025: +12.9% | 2019: -1.0% |
| C10f Nasdaq (found here) | 2020: +41.9% | 2019: -0.7% |

### Trades, sides and costs per year

Events: trades, or rebalancing periods for A3 and C10 a to e, or evenings for C10f. Costs as a share of the gross return only where the gross return is positive; above 100 % means costs took more than everything that was earned.

| Rule | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |
|---|---|---|---|---|---|---|---|---|---|
| A1 12 months |  | 44, 50% won, costs 102% | 72, 39% won, costs n/a | 72, 56% won, costs n/a | 72, 56% won, costs 18% | 73, 41% won, costs n/a | 71, 48% won, costs 11120% | 78, 53% won, costs 57% | 66, 47% won, costs 1816% |
| A1 6 months | 17, 59% won, costs 13% | 63, 49% won, costs 243% | 72, 40% won, costs n/a | 72, 58% won, costs 126% | 72, 50% won, costs 24% | 73, 42% won, costs n/a | 71, 59% won, costs 106% | 78, 45% won, costs n/a | 66, 41% won, costs n/a |
| A1 3 months | 29, 62% won, costs 9% | 69, 38% won, costs n/a | 72, 40% won, costs n/a | 72, 56% won, costs 237% | 72, 49% won, costs 16% | 73, 56% won, costs n/a | 71, 48% won, costs 140% | 78, 50% won, costs 104% | 66, 45% won, costs n/a |
| A1 1 month | 33, 30% won, costs n/a | 69, 43% won, costs n/a | 72, 47% won, costs 47% | 72, 50% won, costs n/a | 72, 43% won, costs n/a | 72, 47% won, costs n/a | 72, 53% won, costs 243% | 78, 60% won, costs 27% | 66, 47% won, costs n/a |
| A2 SMA 20/100 | 4, 0% won, costs n/a | 23, 26% won, costs n/a | 14, 7% won, costs n/a | 15, 13% won, costs 36% | 16, 38% won, costs 6% | 23, 30% won, costs 455% | 20, 10% won, costs n/a | 17, 35% won, costs n/a | 29, 28% won, costs n/a |
| A2 SMA 50/200 |  | 5, 0% won, costs n/a | 6, 0% won, costs 46% | 10, 20% won, costs 131% | 6, 17% won, costs n/a | 12, 8% won, costs n/a | 10, 0% won, costs 74% | 14, 14% won, costs n/a | 13, 15% won, costs n/a |
| A2 Donchian 20/10 | 27, 26% won, costs 417% | 58, 21% won, costs n/a | 52, 29% won, costs n/a | 57, 33% won, costs n/a | 54, 37% won, costs 83% | 47, 40% won, costs 57% | 54, 35% won, costs 318% | 59, 32% won, costs n/a | 49, 31% won, costs 88% |
| A2 Donchian 55/20 | 12, 17% won, costs 385% | 30, 17% won, costs n/a | 25, 40% won, costs 85% | 29, 21% won, costs n/a | 22, 41% won, costs 12% | 27, 30% won, costs n/a | 30, 23% won, costs n/a | 29, 41% won, costs 52% | 36, 19% won, costs n/a |
| A3 1 month | 10, 30% won, costs n/a | 12, 8% won, costs n/a | 12, 42% won, costs 108% | 12, 42% won, costs n/a | 12, 33% won, costs n/a | 12, 42% won, costs n/a | 12, 42% won, costs n/a | 12, 50% won, costs 85% | 12, 33% won, costs n/a |
| A3 3 months | 8, 25% won, costs n/a | 12, 25% won, costs n/a | 12, 50% won, costs n/a | 12, 17% won, costs n/a | 12, 42% won, costs n/a | 12, 42% won, costs n/a | 12, 42% won, costs n/a | 12, 67% won, costs 35% | 12, 58% won, costs 628% |
| A3 6 months | 5, 40% won, costs 151% | 12, 17% won, costs n/a | 12, 67% won, costs 103% | 12, 25% won, costs n/a | 12, 50% won, costs n/a | 12, 33% won, costs n/a | 12, 33% won, costs n/a | 12, 42% won, costs n/a | 12, 67% won, costs 484% |
| A3 9 months | 2, 0% won, costs n/a | 12, 25% won, costs n/a | 12, 58% won, costs n/a | 12, 25% won, costs n/a | 12, 42% won, costs n/a | 12, 67% won, costs 78% | 12, 33% won, costs 138% | 12, 42% won, costs 183% | 12, 50% won, costs n/a |
| A3 12 months |  | 11, 45% won, costs 100% | 12, 50% won, costs n/a | 12, 50% won, costs n/a | 12, 67% won, costs 43% | 12, 58% won, costs n/a | 12, 42% won, costs 195% | 12, 42% won, costs n/a | 12, 50% won, costs n/a |
| B5 published |  | 1, 0% won, costs n/a | 7, 71% won, costs 441% | 3, 0% won, costs n/a | 2, 100% won, costs 28% |  | 3, 0% won, costs n/a | 1, 0% won, costs 106% | 7, 71% won, costs 235% |
| B5 unscreened |  | 13, 46% won, costs 86% | 32, 47% won, costs n/a | 18, 33% won, costs 546% | 33, 42% won, costs n/a | 32, 50% won, costs 112% | 44, 55% won, costs 488% | 30, 23% won, costs n/a | 42, 62% won, costs 2083% |
| B7 fitted |  | 1, 100% won, costs 6% | 17, 47% won, costs n/a | 3, 33% won, costs n/a | 4, 100% won, costs 7% |  | 10, 40% won, costs n/a | 2, 50% won, costs 59% | 5, 60% won, costs n/a |
| B7 one-year |  | 1, 0% won, costs n/a | 8, 62% won, costs n/a | 3, 0% won, costs n/a | 2, 100% won, costs 36% |  | 3, 0% won, costs n/a | 1, 0% won, costs 105% | 6, 50% won, costs 544% |
| B7 fitted, unscreened |  | 22, 73% won, costs 21% | 69, 52% won, costs n/a | 35, 51% won, costs 160% | 78, 53% won, costs n/a | 41, 29% won, costs n/a | 64, 44% won, costs n/a | 58, 47% won, costs n/a | 83, 60% won, costs n/a |
| B7 one-year, unscreened |  | 10, 50% won, costs 125% | 30, 50% won, costs n/a | 14, 14% won, costs n/a | 35, 43% won, costs n/a | 28, 57% won, costs 89% | 34, 50% won, costs n/a | 29, 21% won, costs n/a | 37, 54% won, costs 292% |
| B6 distance |  | 32, 75% won, costs 43% | 55, 44% won, costs 283% | 28, 64% won, costs 65% | 67, 54% won, costs 175% | 39, 46% won, costs 110% | 44, 45% won, costs n/a | 64, 34% won, costs n/a | 63, 65% won, costs 51% |
| B6 cointegration |  | 3, 100% won, costs 170% | 26, 73% won, costs 140% | 19, 42% won, costs 287% | 10, 50% won, costs n/a | 8, 12% won, costs n/a | 9, 67% won, costs 386% | 3, 33% won, costs n/a | 27, 41% won, costs n/a |
| B6 copula |  | 84, 65% won, costs 139% | 108, 56% won, costs n/a | 101, 52% won, costs 348% | 126, 48% won, costs n/a | 128, 56% won, costs 206% | 144, 62% won, costs 218% | 156, 38% won, costs n/a | 122, 53% won, costs 279% |
| C10a monthly residual |  |  |  | 11, 55% won, costs 149% | 12, 58% won, costs 101% | 12, 42% won, costs 3132% | 12, 58% won, costs 65% | 12, 25% won, costs n/a | 12, 17% won, costs n/a |
| C10b monthly plain |  |  |  | 11, 55% won, costs 71% | 12, 50% won, costs 77% | 12, 42% won, costs n/a | 12, 42% won, costs 102% | 12, 25% won, costs n/a | 12, 50% won, costs 256% |
| C10c weekly residual |  | 51, 51% won, costs 168% | 52, 42% won, costs n/a | 53, 40% won, costs n/a | 52, 44% won, costs 532% | 52, 35% won, costs 241% | 52, 33% won, costs n/a | 52, 44% won, costs 153% | 53, 30% won, costs n/a |
| C10d weekly plain |  | 51, 39% won, costs 350% | 52, 44% won, costs 1633% | 53, 36% won, costs n/a | 52, 52% won, costs 125% | 52, 33% won, costs 617% | 52, 40% won, costs n/a | 52, 56% won, costs 80% | 53, 38% won, costs n/a |
| C10e Nasdaq / S&P 500 |  | 1, 0% won, costs n/a | 19, 42% won, costs 105% | 7, 43% won, costs n/a | 12, 42% won, costs 77% | 7, 29% won, costs n/a | 13, 38% won, costs n/a | 5, 40% won, costs 138% | 16, 38% won, costs n/a |
| C10f five indices |  | 37, 43% won, costs n/a | 40, 57% won, costs 6% | 46, 61% won, costs 8% | 43, 63% won, costs 34% | 55, 51% won, costs n/a | 71, 58% won, costs n/a | 54, 57% won, costs 7% | 57, 65% won, costs 6% |
| C10f Nasdaq (found here) |  | 21, 43% won, costs 1083% | 27, 67% won, costs 3% | 28, 68% won, costs 7% | 22, 45% won, costs 24% | 28, 54% won, costs 18% | 29, 55% won, costs 21% | 31, 71% won, costs 4% | 24, 54% won, costs 4% |

Profit factor, expectancy, average win and loss, holding time, bought and sold side per year: `results/m5_annual.csv`.

*Source: `docs/results/M5_BENCHMARK.md`*

<a id="p-m5_regimes"></a>

## Phase 3B: results by market regime

Generated by `scripts/m5_regimes.py`; definitions in [M5_3B_PROTOCOL](docs/M5_3B_PROTOCOL.md), section 5. All figures of every cell: `results/m5_regimes.csv`. Native size, after costs. A day's result is compared with the state known at the close **before** it. To 31 December 2025; 2026 only as a check.

The four dimensions are separate. A day is, for example, *trending* and *high volatility* and *contraction* at the same time; it is counted in each.

### How often each state occurred

| Markets | trending | ranging | high | middle | low | expansion | steady | contraction | continuation | neutral | reversal-prone |
|---|---|---|---|---|---|---|---|---|---|---|---|
| six markets | 47% | 53% | 42% | 25% | 33% | 34% | 33% | 33% | 42% | 26% | 33% |
| currencies | 31% | 69% | 38% | 26% | 35% | 34% | 32% | 34% | 42% | 23% | 35% |
| pair markets | 37% | 63% | 38% | 25% | 37% | 34% | 33% | 33% | 34% | 28% | 38% |
| two US indices | 60% | 40% | 38% | 25% | 37% | 34% | 33% | 33% | 38% | 31% | 31% |
| five indices | 45% | 55% | 37% | 27% | 36% | 34% | 34% | 33% | 41% | 21% | 37% |
| Nasdaq | 50% | 50% | 40% | 24% | 36% | 34% | 33% | 33% | 37% | 30% | 33% |

### Strategy against regime: Sharpe ratio inside the state

Small print of a cell: number of events. In brackets: fewer than 120 days with a position or fewer than 3 years, **no conclusion allowed**. \*: the difference to all other days passes the corrected test.

| Rule | trending | ranging | high | middle | low | expansion | steady | contraction | continuation | neutral | reversal-prone |
|---|---|---|---|---|---|---|---|---|---|---|---|
| A1 12 months | -0.42, 238 | -0.03, 244 | -0.39, 182 | -0.19, 120 | -0.07, 180 | -0.42, 120 | -0.34, 122 | +0.07, 240 | +0.34, 194 | +0.45, 122 | -1.40, 150 |
| A1 6 months | -0.57, 251 | -0.15, 267 | -0.47, 189 | -0.66, 124 | -0.17, 184 | +0.13, 122 | -1.16, 124 | -0.25, 248 | +0.13, 198 | -0.55, 124 | -0.67, 152 |
| A1 3 months | -0.36, 262 | -0.14, 270 | -0.50, 190 | -0.03, 126 | -0.28, 186 | +0.01, 122 | -0.37, 128 | -0.62, 248 | -0.36, 198 | -0.06, 124 | -0.19, 152 |
| A1 1 month | -0.55, 262 | -0.19, 270 | -0.04, 190 | -1.11, 126 | -0.06, 186 | +0.82, 122 | -0.51, 128 | -1.34, 248 | -0.89, 198 | +0.25, 124 | -0.00, 152 |
| A2 SMA 20/100 | -0.41, 51 | +0.30, 81 | -0.45, 50 | -0.02, 37 | +0.60, 39 | +0.42, 49 | -0.81, 42 | +0.23, 34 | +0.18, 52 | -0.14, 23 | -0.12, 40 |
| A2 SMA 50/200 | -0.98, 38 | +0.37, 25 | -0.62, 26 | -0.73, 15 | +0.21, 22 | +0.14, 22 | -0.32, 22 | -1.02, 19 | -0.07, 32 | -0.44, 11 | -0.59, 18 |
| A2 Donchian 20/10 | -1.08, 178 | +0.06, 220 | -0.45, 161 | -0.84, 81 | -0.45, 133 | -0.01, 160 | -1.11, 115 | -0.72, 100 | -0.85, 134 | -0.12, 73 | -0.01, 145 |
| A2 Donchian 55/20 | -0.98, 113 | +0.91, 85 | -0.15, 82 | -0.19, 38 | -0.37, 67 | +0.26, 92 | -0.33, 48 | -0.64, 47 | -0.08, 68 | -0.07, 46 | -0.15, 62 |
| A3 1 month | -2.04, 30 | -0.83, 61 | -1.04, 26 | -1.63, 24 | -0.81, 34 | -0.18, 26 | -1.11, 21 | -2.07, 36 | -1.52, 34 | -0.22, 16 | -0.58, 29 |
| A3 3 months | -1.73, 30 | -0.43, 61 | -1.07, 26 | -0.37, 24 | -0.55, 34 | -0.68, 26 | -1.15, 21 | -0.39, 36 | -0.84, 34 | +0.45, 16 | -1.16, 29 |
| A3 6 months | -1.03, 28 | -0.54, 61 | -0.66, 26 | -0.61, 24 | -0.95, 34 | -0.12, 26 | -1.57, 21 | -0.71, 36 | -0.59, 34 | +0.24, 16 | -1.28, 29 |
| A3 9 months | -1.14, 27 | -0.41, 59 | -0.73, 26 | -0.62, 24 | -0.46, 34 | -0.52, 26 | -1.02, 21 | -0.30, 36 | -0.63, 34 | +0.95, 16 | -1.34, 29 |
| A3 12 months | -0.80, 26 | -0.15, 57 | -0.16, 25 | -0.77, 24 | -0.45, 34 | -0.17, 26 | -1.00, 21 | -0.10, 36 | +0.05, 34 | +0.44, 16 | -1.76, 29 |
| B5 published | -0.11, 9 | -0.81, 8 | -0.31, 8 | (-1.02, 7) | (-0.76, 2) | -0.79, 6 | -1.29, 4 | +0.75, 7 | +0.03, 5 | (-0.64, 5) | -1.21, 6 |
| B5 unscreened | -0.37, 67 | -1.67, 135 | -1.01, 103 | -1.68, 38 | -1.06, 61 | -0.05, 86 | -2.46, 60 | -1.34, 55 | -1.13, 69 | -2.08, 44 | -0.71, 84 |
| B7 fitted | (-0.19, 17) | -0.18, 20 | -0.36, 26 | (+0.35, 7) | (+0.06, 4) | (-0.94, 17) | (+1.13, 9) | (+0.21, 11) | (-0.09, 17) | (-0.53, 6) | (-0.59, 13) |
| B7 one-year | -0.47, 9 | -0.92, 9 | -0.70, 9 | (-1.00, 6) | (-0.87, 3) | -0.97, 7 | -1.53, 4 | (+0.42, 7) | (-0.36, 7) | (-0.54, 6) | -1.50, 4 |
| B7 fitted, unscreened | -0.86, 133 | -1.19, 234 | -1.48, 195 | -0.76, 72 | -0.73, 100 | -1.32, 150 | -0.89, 105 | -0.97, 112 | -0.60, 140 | -1.61, 80 | -1.57, 141 |
| B7 one-year, unscreened | -0.56, 64 | -1.58, 116 | -1.21, 94 | -1.45, 32 | -1.06, 54 | -0.13, 83 | -2.67, 42 | -1.22, 54 | -0.95, 60 | -1.76, 40 | -1.27, 75 |
| B6 distance | +0.13, 140 | -1.11, 189 | -0.20, 151 | -1.22, 88 | -0.97, 90 | -0.14, 137 | -1.98, 105 | -0.09, 87 | +0.65, 111 | -2.06, 85 | -1.40, 124 |
| B6 cointegration | +0.21, 31 | -1.03, 47 | +0.32, 37 | -1.76, 15 | -0.84, 26 | -0.10, 33 | -1.04, 23 | -0.55, 22 | -0.21, 29 | -0.53, 16 | -0.77, 31 |
| B6 copula | -1.43, 288 | -2.63, 559 | -1.30, 349 | -3.12, 222 | -2.69, 276 | -1.17, 337 | -3.80, 269 | -1.86, 240 | -1.07, 279 | -3.41, 228 | -2.72, 302 |
| C10a monthly residual | +0.50, 18 | -0.58, 41 | +0.39, 18 | +0.03, 16 | -1.26, 25 | -0.19, 19 | -1.06, 15 | +0.46, 25 | +0.32, 25 | -0.97, 11 | -0.59, 23 |
| C10b monthly plain | +0.49, 18 | -0.74, 41 | +0.56, 18 | -0.26, 16 | -1.52, 25 | -0.67, 19 | -0.51, 15 | +0.24, 25 | +0.36, 25 | -0.88, 11 | -0.91, 23 |
| C10c weekly residual | +0.09, 113 | -1.95, 252 | -0.99, 134 | -1.96, 84 | -1.41, 147 | -1.23, 122 | -1.48, 122 | -1.29, 120 | -0.78, 152 | -1.96, 75 | -1.54, 117 |
| C10d weekly plain | +0.25, 113 | -1.43, 252 | -0.50, 134 | -1.04, 84 | -1.41, 147 | -0.84, 122 | -1.39, 122 | -0.44, 120 | -0.56, 152 | -1.45, 75 | -0.86, 117 |
| C10e Nasdaq / S&P 500 | -0.21, 41 | -1.14, 23 | (-0.87, 16) | +0.68, 25 | -1.73, 23 | -1.32, 32 | (+0.23, 16) | (-0.05, 16) | +0.55, 26 | (-1.14, 13) | -1.97, 23 |
| C10f five indices | +1.04, 175 | +0.03, 171 | +0.89, 132 | (+0.67, 87) | (+0.32, 101) | +1.01, 216 | (+0.33, 82) | (+0.42, 22) | (+0.84, 95) | (+0.73, 76) | +0.30, 131 |
| C10f Nasdaq (found here) | (+1.17, 104) | (+0.90, 82) | (+1.63, 80) | (+0.58, 36) | (+0.68, 54) | +1.38, 128 | (+1.88, 38) | (n/a, 4) | (+1.76, 60) | (+1.40, 42) | (-0.04, 59) |

**Tests:** 319 cells, 282 with enough data, 32 with p below 0.05 (14 expected by chance), **0 pass** after correction, 0 count as a conditional strength. Trending and ranging are each other's mirror and appear twice; the cells of one strategy overlap strongly.

### Cells that pass the corrected test or have p below 0.05

Difference: yearly result inside the state minus all other days. Repeated: same direction in at least two thirds of the years and in 2026.

| Rule | State | Days | Events | Result a year inside | 95 % interval | Difference | p | Years with the same direction | 2026 difference | Passes | Repeated | Meaning |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| A2 Donchian 55/20 | ranging | 1006 | 85 | +0.8% | -0.1% to +1.7% | +2.2% | 0.0043 | 88% of 8 | -1.5% | no | no | gains there |
| A2 Donchian 55/20 | trending | 969 | 113 | -1.4% | -2.6% to -0.2% | -2.2% | 0.0043 | 88% of 8 | +1.5% | no | no | worse there |
| B6 copula | steady | 604 | 269 | -7.3% | -9.4% to -5.3% | -4.0% | 0.0102 | 71% of 7 | -9.8% | no | yes | worse there |
| C10e Nasdaq / S&P 500 | continuation | 537 | 26 | +4.1% | -3.2% to +11.3% | +10.6% | 0.0148 | 100% of 6 | +10.9% | no | yes | gains there |
| B7 one-year, unscreened | steady | 604 | 42 | -5.3% | -7.9% to -2.7% | -3.9% | 0.0150 | 71% of 7 | -5.5% | no | yes | worse there |
| B6 distance | continuation | 584 | 111 | +1.6% | -1.3% to +4.5% | +4.3% | 0.0172 | 57% of 7 | +2.5% | no | no | gains there |
| A3 12 months | reversal-prone | 583 | 29 | -13.7% | -22.8% to -4.5% | -15.2% | 0.0180 | 83% of 6 | -5.9% | no | yes | worse there |
| C10c weekly residual | trending | 560 | 113 | +0.7% | -8.3% to +9.8% | +15.0% | 0.0195 | 100% of 7 | -3.8% | no | no | gains there |
| C10c weekly residual | ranging | 1253 | 252 | -14.3% | -22.7% to -5.9% | -15.0% | 0.0195 | 100% of 7 | +3.8% | no | no | worse there |
| A1 1 month | expansion | 596 | 122 | +0.4% | -0.2% to +1.1% | +0.8% | 0.0234 | 71% of 7 | +1.0% | no | yes | gains there |
| A1 12 months | reversal-prone | 593 | 150 | -0.6% | -1.2% to -0.0% | -0.8% | 0.0255 | 86% of 7 | -0.2% | no | yes | worse there |
| C10b monthly plain | low | 541 | 25 | -10.4% | -19.1% to -1.7% | -13.2% | 0.0272 | 75% of 4 | n/a | no | no | worse there |
| B5 unscreened | expansion | 607 | 86 | -0.1% | -3.0% to +2.7% | +3.9% | 0.0290 | 100% of 7 | -9.8% | no | no | loses less there |
| B6 cointegration | high | 663 | 37 | +0.3% | -0.5% to +1.2% | +1.1% | 0.0307 | 67% of 6 | +2.7% | no | yes | gains there |
| B6 distance | steady | 604 | 105 | -2.8% | -4.6% to -1.1% | -2.6% | 0.0308 | 71% of 7 | -5.3% | no | yes | worse there |
| C10e Nasdaq / S&P 500 | middle | 396 | 25 | +5.4% | -3.8% to +14.6% | +10.8% | 0.0325 | 80% of 5 | +8.6% | no | yes | gains there |
| B6 copula | continuation | 584 | 279 | -2.5% | -5.0% to -0.0% | +3.7% | 0.0348 | 86% of 7 | -22.9% | no | no | loses less there |
| B5 published | contraction | 591 | 7 | +0.3% | -0.3% to +1.0% | +0.9% | 0.0372 | 80% of 5 | +0.9% | no | yes | gains there |
| B5 unscreened | steady | 604 | 60 | -5.1% | -8.0% to -2.3% | -3.7% | 0.0381 | 43% of 7 | -0.9% | no | no | worse there |
| A3 9 months | neutral | 378 | 16 | +7.2% | -5.4% to +19.7% | +15.0% | 0.0384 | 86% of 7 | +28.3% | no | yes | gains there |
| B7 one-year, unscreened | expansion | 607 | 83 | -0.3% | -3.3% to +2.6% | +3.7% | 0.0389 | 100% of 7 | -10.6% | no | no | loses less there |
| A1 1 month | contraction | 607 | 248 | -0.6% | -1.1% to -0.1% | -0.7% | 0.0438 | 71% of 7 | -0.2% | no | yes | worse there |
| C10e Nasdaq / S&P 500 | expansion | 534 | 32 | -9.5% | -18.7% to -0.4% | -10.1% | 0.0441 | 100% of 6 | +8.4% | no | no | worse there |
| A3 1 month | trending | 621 | 30 | -18.3% | -27.3% to -9.2% | -11.6% | 0.0453 | 75% of 8 | +1.5% | no | no | worse there |
| A3 1 month | ranging | 1354 | 61 | -6.6% | -13.7% to +0.5% | +11.6% | 0.0453 | 75% of 8 | -1.5% | no | no | loses less there |
| A3 3 months | ranging | 1354 | 61 | -3.3% | -10.0% to +3.5% | +11.9% | 0.0461 | 62% of 8 | -0.7% | no | no | loses less there |
| A3 3 months | trending | 621 | 30 | -15.2% | -24.5% to -5.9% | -11.9% | 0.0461 | 62% of 8 | +0.7% | no | no | worse there |
| C10d weekly plain | trending | 560 | 113 | +2.4% | -9.2% to +13.9% | +14.0% | 0.0471 | 100% of 7 | -11.2% | no | no | gains there |
| C10d weekly plain | ranging | 1253 | 252 | -11.7% | -20.0% to -3.4% | -14.0% | 0.0471 | 100% of 7 | +11.2% | no | no | worse there |
| C10e Nasdaq / S&P 500 | reversal-prone | 506 | 23 | -8.1% | -14.3% to -1.9% | -7.9% | 0.0484 | 80% of 5 | -4.0% | no | yes | worse there |
| A2 SMA 50/200 | trending | 897 | 38 | -0.9% | -1.7% to -0.0% | -1.1% | 0.0490 | 86% of 7 | +0.6% | no | no | worse there |
| A2 SMA 50/200 | ranging | 900 | 25 | +0.3% | -0.5% to +1.0% | +1.1% | 0.0490 | 86% of 7 | -0.6% | no | no | gains there |

### Net result a year inside each state (native size)

| Rule | trending | ranging | high | middle | low | expansion | steady | contraction | continuation | neutral | reversal-prone |
|---|---|---|---|---|---|---|---|---|---|---|---|
| A1 12 months | -0.2% | -0.0% | -0.2% | -0.1% | -0.0% | -0.2% | -0.1% | +0.0% | +0.1% | +0.2% | -0.6% |
| A1 6 months | -0.3% | -0.1% | -0.2% | -0.3% | -0.1% | +0.1% | -0.5% | -0.1% | +0.1% | -0.2% | -0.3% |
| A1 3 months | -0.2% | -0.1% | -0.3% | -0.0% | -0.1% | +0.0% | -0.2% | -0.3% | -0.2% | -0.0% | -0.1% |
| A1 1 month | -0.3% | -0.1% | -0.0% | -0.5% | -0.0% | +0.4% | -0.2% | -0.6% | -0.4% | +0.1% | -0.0% |
| A2 SMA 20/100 | -0.5% | +0.3% | -0.6% | -0.0% | +0.5% | +0.5% | -0.9% | +0.2% | +0.2% | -0.1% | -0.1% |
| A2 SMA 50/200 | -0.9% | +0.3% | -0.6% | -0.6% | +0.1% | +0.1% | -0.3% | -0.8% | -0.1% | -0.4% | -0.5% |
| A2 Donchian 20/10 | -1.5% | +0.1% | -0.7% | -1.0% | -0.5% | -0.0% | -1.2% | -0.8% | -1.2% | -0.2% | -0.0% |
| A2 Donchian 55/20 | -1.4% | +0.8% | -0.2% | -0.2% | -0.3% | +0.4% | -0.4% | -0.7% | -0.1% | -0.1% | -0.2% |
| A3 1 month | -18.3% | -6.6% | -10.7% | -11.3% | -5.4% | -1.8% | -7.6% | -16.1% | -13.2% | -1.8% | -4.6% |
| A3 3 months | -15.2% | -3.3% | -10.3% | -2.7% | -3.6% | -6.0% | -7.8% | -3.1% | -7.0% | +3.6% | -9.1% |
| A3 6 months | -9.5% | -4.3% | -6.7% | -4.7% | -6.5% | -1.2% | -11.1% | -5.7% | -5.3% | +1.9% | -10.2% |
| A3 9 months | -10.5% | -3.2% | -7.1% | -4.8% | -3.2% | -4.9% | -7.4% | -2.4% | -5.6% | +7.2% | -10.8% |
| A3 12 months | -7.5% | -1.2% | -1.6% | -5.8% | -3.0% | -1.6% | -7.1% | -0.8% | +0.5% | +3.5% | -13.7% |
| B5 published | -0.1% | -0.4% | -0.3% | too few | too few | -0.6% | -0.6% | +0.3% | +0.0% | too few | -0.5% |
| B5 unscreened | -0.9% | -3.7% | -2.7% | -3.5% | -2.0% | -0.1% | -5.1% | -2.8% | -3.0% | -4.3% | -1.5% |
| B7 fitted | too few | -0.1% | -0.4% | too few | too few | too few | too few | too few | too few | too few | too few |
| B7 one-year | -0.3% | -0.5% | -0.6% | too few | too few | -0.7% | -0.7% | too few | too few | too few | -0.6% |
| B7 fitted, unscreened | -1.7% | -2.5% | -4.1% | -1.2% | -1.1% | -3.4% | -1.4% | -1.8% | -1.5% | -2.4% | -3.3% |
| B7 one-year, unscreened | -1.3% | -3.6% | -3.4% | -2.8% | -2.0% | -0.3% | -5.3% | -2.6% | -2.6% | -3.5% | -2.6% |
| B6 distance | +0.3% | -2.0% | -0.5% | -1.6% | -1.4% | -0.3% | -2.8% | -0.2% | +1.6% | -3.1% | -2.4% |
| B6 cointegration | +0.2% | -0.8% | +0.3% | -1.1% | -0.6% | -0.1% | -0.7% | -0.3% | -0.2% | -0.3% | -0.6% |
| B6 copula | -3.3% | -5.5% | -3.3% | -5.9% | -5.2% | -2.8% | -7.3% | -3.9% | -2.5% | -6.5% | -6.0% |
| C10a monthly residual | +3.4% | -4.1% | +3.1% | +0.2% | -7.3% | -1.6% | -6.5% | +2.7% | +2.3% | -6.5% | -4.0% |
| C10b monthly plain | +4.2% | -5.8% | +5.2% | -2.0% | -10.4% | -6.4% | -3.6% | +1.8% | +3.0% | -7.3% | -7.1% |
| C10c weekly residual | +0.7% | -14.3% | -9.6% | -12.4% | -8.1% | -12.2% | -9.2% | -7.7% | -6.4% | -13.5% | -11.5% |
| C10d weekly plain | +2.4% | -11.7% | -5.6% | -7.7% | -8.8% | -9.1% | -10.0% | -3.1% | -5.3% | -11.3% | -7.1% |
| C10e Nasdaq / S&P 500 | -1.2% | -5.5% | too few | +5.4% | -6.8% | -9.5% | too few | too few | +4.1% | too few | -8.1% |
| C10f five indices | +9.5% | +0.2% | +10.9% | too few | too few | +13.2% | too few | too few | too few | too few | +1.6% |
| C10f Nasdaq (found here) | too few | too few | too few | too few | too few | +25.4% | too few | too few | too few | too few | too few |

Win rate, profit factor, expectancy and drawdown inside every state: `results/m5_regimes.csv`. The state of every day: `results/m5_regime_states.csv`.

*Source: `docs/results/M5_REGIMES.md`*

<a id="p-m5_portfolios"></a>

## Phase 3B: complementarity and portfolios

Generated by `scripts/m5_report.py` from `results/m5_portfolios.json`; definitions and all parameters in [M5_3B_PROTOCOL](docs/M5_3B_PROTOCOL.md), sections 6 to 8. **Everything here is exploratory.** 2026 is a used year. Modelled costs. Every strategy is represented by the main rule named in its old protocol, A2 and B6 by the mean of their rules.

### 1. Correlation of the daily net returns, to 31 December 2025

Pearson. Days on which both rules can trade, days without a position included.

|  | A1 | A2 | A3 | B5 | B6 | B7 | C10 | C10f |
|---|---|---|---|---|---|---|---|---|
| **A1** |  | +0.54 | +0.18 | -0.04 | -0.15 | -0.01 | -0.12 | +0.01 |
| **A2** | +0.54 |  | +0.38 | -0.12 | -0.26 | -0.10 | -0.14 | -0.08 |
| **A3** | +0.18 | +0.38 |  | -0.16 | -0.22 | -0.10 | -0.65 | -0.05 |
| **B5** | -0.04 | -0.12 | -0.16 |  | +0.38 | +0.12 | +0.05 | +0.13 |
| **B6** | -0.15 | -0.26 | -0.22 | +0.38 |  | +0.01 | +0.37 | +0.15 |
| **B7** | -0.01 | -0.10 | -0.10 | +0.12 | +0.01 |  | +0.00 | +0.22 |
| **C10** | -0.12 | -0.14 | -0.65 | +0.05 | +0.37 | +0.00 |  | +0.09 |
| **C10f** | +0.01 | -0.08 | -0.05 | +0.13 | +0.15 | +0.22 | +0.09 |  |

Only days on which **both hold a position**. B5 and B7 are in the market on one day in five or fewer, so their low figures above partly mean "was not there".

|  | A1 | A2 | A3 | B5 | B6 | B7 | C10 | C10f |
|---|---|---|---|---|---|---|---|---|
| **A1** |  | +0.55 | +0.19 | -0.09 | -0.15 | -0.02 | -0.12 | +0.01 |
| **A2** | +0.55 |  | +0.38 | -0.24 | -0.26 | -0.28 | -0.14 | -0.15 |
| **A3** | +0.19 | +0.38 |  | -0.25 | -0.22 | -0.21 | -0.65 | -0.10 |
| **B5** | -0.09 | -0.24 | -0.25 |  | +0.64 | +0.16 | +0.10 | +0.23 |
| **B6** | -0.15 | -0.26 | -0.22 | +0.64 |  | +0.02 | +0.37 | +0.25 |
| **B7** | -0.02 | -0.28 | -0.21 | +0.16 | +0.02 |  | +0.01 | +0.49 |
| **C10** | -0.12 | -0.14 | -0.65 | +0.10 | +0.37 | +0.01 |  | +0.16 |
| **C10f** | +0.01 | -0.15 | -0.10 | +0.23 | +0.25 | +0.49 | +0.16 |  |

Correlation of the **drawdown curves**. High values are normal for rules that lose steadily: both curves simply fall.

|  | A1 | A2 | A3 | B5 | B6 | B7 | C10 | C10f |
|---|---|---|---|---|---|---|---|---|
| **A1** |  | +0.84 | +0.83 | +0.84 | +0.88 | +0.60 | +0.76 | -0.16 |
| **A2** | +0.84 |  | +0.87 | +0.83 | +0.75 | +0.69 | +0.64 | -0.16 |
| **A3** | +0.83 | +0.87 |  | +0.84 | +0.96 | +0.44 | +0.60 | -0.26 |
| **B5** | +0.84 | +0.83 | +0.84 |  | +0.87 | +0.76 | +0.36 | -0.22 |
| **B6** | +0.88 | +0.75 | +0.96 | +0.87 |  | +0.53 | +0.71 | -0.29 |
| **B7** | +0.60 | +0.69 | +0.44 | +0.76 | +0.53 |  | +0.33 | +0.01 |
| **C10** | +0.76 | +0.64 | +0.60 | +0.36 | +0.71 | +0.33 |  | +0.22 |
| **C10f** | -0.16 | -0.16 | -0.26 | -0.22 | -0.29 | +0.01 | +0.22 |  |

### 2. All 28 pairs in detail

Rolling: lowest and highest correlation over 126 days. Losing days: days on which at least one of the two loses; this figure is pulled below zero by the way the days are chosen, so days on which both lose are shown as well. By chance: the share expected if the two were unrelated.

| Pair | Spearman | Rolling | At least one loses | Both lose | Days both lose (by chance) | Months both lose (by chance) | Second in the first one's deep drawdown, a year | First in the second one's | 2026 |
|---|---|---|---|---|---|---|---|---|---|
| A1 + A2 | +0.43 | -0.59 to +0.93 | +0.24 | +0.65 | 28% (21%) | 30% (25%) | -0.6% | -0.2% | +0.23 |
| A1 + A3 | +0.15 | -0.30 to +0.70 | -0.14 | +0.31 | 24% (23%) | 32% (29%) | -8.6% | -0.0% | +0.30 |
| A1 + B5 | -0.01 | -0.29 to +0.19 | -0.23 | +0.26 | 6% (6%) | 13% (11%) | -0.1% | -0.1% | -0.18 |
| A1 + B6 | -0.10 | -0.55 to +0.23 | -0.35 | +0.26 | 25% (27%) | 38% (37%) | -3.3% | -0.1% | -0.19 |
| A1 + B7 | +0.00 | -0.26 to +0.33 | -0.16 | +0.16 | 3% (3%) | 8% (6%) | +0.2% | -0.2% | -0.04 |
| A1 + C10 | -0.10 | -0.44 to +0.15 | -0.33 | +0.24 | 24% (25%) | 27% (28%) | -3.4% | +0.2% | -0.19 |
| A1 + C10f | +0.02 | -0.24 to +0.39 | -0.13 | +0.30 | 5% (4%) | 23% (22%) | +7.8% | -0.5% | -0.05 |
| A2 + A3 | +0.29 | -0.05 to +0.75 | +0.07 | +0.38 | 31% (27%) | 41% (35%) | -5.2% | -0.4% | +0.40 |
| A2 + B5 | -0.03 | -0.63 to +0.17 | -0.30 | +0.18 | 5% (6%) | 17% (12%) | +0.2% | -0.2% | -0.38 |
| A2 + B6 | -0.18 | -0.58 to +0.14 | -0.42 | +0.10 | 25% (28%) | 37% (40%) | -3.6% | -0.4% | -0.20 |
| A2 + B7 | -0.01 | -0.51 to +0.25 | -0.25 | -0.07 | 3% (3%) | 8% (6%) | +0.2% | -0.4% | -0.05 |
| A2 + C10 | -0.08 | -0.44 to +0.19 | -0.38 | +0.08 | 24% (26%) | 25% (28%) | -4.0% | +0.3% | -0.23 |
| A2 + C10f | +0.03 | -0.43 to +0.36 | -0.28 | +0.06 | 5% (4%) | 21% (23%) | +7.7% | +0.1% | -0.06 |
| A3 + B5 | -0.05 | -0.61 to +0.19 | -0.35 | +0.08 | 6% (6%) | 15% (14%) | -0.6% | -2.6% | -0.19 |
| A3 + B6 | -0.13 | -0.51 to +0.13 | -0.41 | +0.23 | 27% (29%) | 40% (45%) | -3.6% | -2.3% | -0.14 |
| A3 + B7 | -0.03 | -0.61 to +0.33 | -0.31 | +0.12 | 3% (3%) | 6% (7%) | -0.6% | +3.4% | -0.03 |
| A3 + C10 | -0.62 | -0.94 to -0.18 | -0.74 | +0.45 | 15% (28%) | 18% (30%) | -1.1% | +1.6% | -0.67 |
| A3 + C10f | +0.05 | -0.46 to +0.31 | -0.22 | +0.28 | 5% (5%) | 25% (25%) | +7.2% | -6.7% | -0.03 |
| B5 + B6 | +0.22 | -0.20 to +0.85 | +0.26 | +0.57 | 9% (7%) | 12% (15%) | -4.1% | -0.6% | +0.46 |
| B5 + B7 | +0.15 | -0.61 to +0.97 | -0.13 | +0.82 | 3% (1%) | 10% (2%) | -0.5% | -0.3% | +0.38 |
| B5 + C10 | +0.03 | -0.15 to +0.49 | -0.21 | +0.01 | 5% (5%) | 5% (9%) | -3.5% | -0.3% | +0.23 |
| B5 + C10f | -0.00 | -0.40 to +0.54 | -0.04 | n/a | 1% (1%) | 9% (8%) | +8.0% | -0.2% | -0.13 |
| B6 + B7 | +0.06 | -0.29 to +0.43 | -0.18 | +0.52 | 3% (3%) | 7% (8%) | -0.6% | -3.1% | +0.29 |
| B6 + C10 | +0.24 | -0.17 to +0.69 | +0.08 | +0.39 | 34% (30%) | 43% (39%) | -4.2% | -3.3% | +0.14 |
| B6 + C10f | -0.01 | -0.33 to +0.66 | -0.09 | +0.39 | 5% (5%) | 31% (29%) | +6.3% | -1.4% | +0.07 |
| B7 + C10 | -0.00 | -0.32 to +0.24 | -0.15 | +0.26 | 2% (2%) | 3% (5%) | -4.2% | -0.5% | +0.10 |
| B7 + C10f | -0.00 | -0.32 to +0.59 | +0.22 | n/a | 1% (0%) | 4% (5%) | +13.3% | -0.9% | -0.06 |
| C10 + C10f | -0.01 | -0.33 to +0.49 | -0.11 | +0.49 | 4% (5%) | 23% (20%) | +3.2% | +9.5% | -0.01 |

### 3. Two strategies together, equal risk

From the first day on which both have their history (January 2020 at the earliest, C10 from 2021) to 31 December 2025. Candidate: all four checks of the protocol hold. Supported: the gain in Sharpe over the better part also passes the corrected test. Profitable: the result itself passes.

| Pair | Result a year | Sharpe | p (profit) | Better part | Gain in Sharpe | p (gain) | Sharpe 2020-22 / 2023-25 | 2026 Sharpe | Checks failed | Candidate | Supported | Profitable |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| A1 + A2 | -4.0% | -0.28 | 0.793 | A2 | -0.05 | 0.594 | -0.10 / -0.57 | -0.60 | correlation; correlation when both hold; better in both halves | no | no | no |
| A1 + A3 | -7.7% | -0.65 | 0.971 | A1 | -0.38 | 0.912 | -0.59 / -0.78 | -0.97 | better in both halves | no | no | no |
| A1 + B5 | -4.7% | -0.56 | 0.922 | A1 | -0.28 | 0.920 | -0.27 / -0.97 | -1.05 | better in both halves | no | no | no |
| A1 + B6 | -13.8% | -1.48 | 1.000 | A1 | -1.20 | 1.000 | -1.16 / -1.89 | -0.97 | better in both halves | no | no | no |
| A1 + B7 | -5.0% | -0.47 | 0.880 | A1 | -0.19 | 0.812 | -0.33 / -0.76 | -1.22 | correlation when both hold; better in both halves | no | no | no |
| A1 + C10 | -1.7% | -0.17 | 0.652 | A1 | -0.17 | 0.727 | +0.47 / -0.66 | -1.60 | better in both halves | no | no | no |
| A1 + C10f | +2.7% | +0.25 | 0.256 | C10f | -0.40 | 0.920 | +0.37 / +0.08 | +1.06 | better in both halves | no | no | no |
| A2 + A3 | -7.6% | -0.57 | 0.956 | A2 | -0.33 | 0.926 | -0.44 / -0.79 | -0.95 | correlation; correlation when both hold; months; better in both halves | no | no | no |
| A2 + B5 | -4.9% | -0.57 | 0.949 | A2 | -0.33 | 0.941 | -0.22 / -1.02 | -1.08 | better in both halves | no | no | no |
| A2 + B6 | -13.6% | -1.48 | 1.000 | A2 | -1.25 | 1.000 | -1.08 / -1.97 | -1.07 | better in both halves | no | no | no |
| A2 + B7 | -5.0% | -0.48 | 0.909 | A2 | -0.25 | 0.822 | -0.29 / -0.82 | -1.23 | correlation when both hold; better in both halves | no | no | no |
| A2 + C10 | -3.4% | -0.35 | 0.795 | A2 | -0.12 | 0.679 | +0.18 / -0.75 | -1.63 | better in both halves | no | no | no |
| A2 + C10f | +2.9% | +0.27 | 0.256 | C10f | -0.38 | 0.920 | +0.47 / -0.01 | +0.93 | better in both halves | no | no | no |
| A3 + B5 | -9.5% | -1.23 | 0.999 | A3 | -0.46 | 0.964 | -1.19 / -1.31 | -1.49 | better in both halves | no | no | no |
| A3 + B6 | -17.2% | -2.03 | 1.000 | A3 | -1.26 | 1.000 | -1.84 / -2.26 | -1.44 | better in both halves | no | no | no |
| A3 + B7 | -10.3% | -1.05 | 0.999 | B7 | -0.55 | 0.881 | -1.05 / -1.17 | -1.98 | correlation when both hold; better in both halves | no | no | no |
| A3 + C10 | -9.0% | -1.61 | 1.000 | C10 | -1.38 | 0.999 | -1.78 / -1.55 | -3.62 | better in both halves | no | no | no |
| A3 + C10f | -0.6% | -0.06 | 0.556 | C10f | -0.71 | 0.947 | -0.01 / -0.15 | +0.66 | better in both halves | no | no | no |
| B5 + B6 | -14.6% | -1.92 | 1.000 | B5 | -1.14 | 0.999 | -1.55 / -2.32 | -1.16 | correlation; correlation when both hold; better in both halves | no | no | no |
| B5 + B7 | -4.6% | -0.75 | 0.936 | B7 | -0.25 | 0.850 | -0.42 / -1.11 | -1.46 | correlation when both hold; months; better in both halves | no | no | no |
| B5 + C10 | -4.4% | -0.54 | 0.925 | C10 | -0.31 | 0.887 | +0.06 / -0.99 | -1.70 | correlation when both hold; better in both halves | no | no | no |
| B5 + C10f | +1.3% | +0.18 | 0.307 | C10f | -0.47 | 0.944 | +0.42 / -0.11 | +0.63 | correlation when both hold; better in both halves | no | no | no |
| B6 + B7 | -15.4% | -1.73 | 1.000 | B7 | -1.23 | 0.987 | -1.44 / -2.24 | -1.43 | correlation when both hold; better in both halves | no | no | no |
| B6 + C10 | -14.4% | -1.28 | 1.000 | C10 | -1.05 | 1.000 | -0.80 / -1.68 | -1.54 | correlation; correlation when both hold; better in both halves | no | no | no |
| B6 + C10f | -6.7% | -0.62 | 0.979 | C10f | -1.27 | 0.988 | -0.32 / -1.02 | +0.42 | correlation when both hold; better in both halves | no | no | no |
| B7 + C10 | -3.2% | -0.41 | 0.830 | C10 | -0.17 | 0.779 | +0.20 / -0.81 | -2.39 | correlation when both hold; better in both halves | no | no | no |
| B7 + C10f | -0.8% | -0.08 | 0.586 | C10f | -0.72 | 0.989 | -0.15 / +0.05 | +1.02 | correlation; correlation when both hold; better in both halves | no | no | no |
| C10 + C10f | +1.2% | +0.14 | 0.362 | C10f | -0.47 | 0.911 | +0.20 / +0.10 | +0.31 | better in both halves | no | no | no |

### 4. The members alone, same risk rules (10 % volatility target)

From January 2020 (C10 from July 2021) to 31 December 2025.

| Strategy | Rule used | Result a year | Sharpe | Largest drawdown | p (profit) | 2020-22 / 2023-25 | 2026 return | 2026 Sharpe |
|---|---|---|---|---|---|---|---|---|
| A1 | A1 12 months | -3.1% | -0.28 | 32% | 0.770 | -0.18 / -0.44 | -4.6% | -0.44 |
| A2 | A2 SMA 20/100; A2 SMA 50/200; A2 Donchian 20/10; A2 Donchian 55/20 | -2.8% | -0.23 | 25% | 0.758 | -0.04 / -0.52 | -5.5% | -0.50 |
| A3 | A3 1 month | -7.8% | -0.77 | 50% | 0.979 | -0.76 / -0.81 | -9.4% | -1.19 |
| B5 | B5 cointegration | -4.1% | -0.78 | 24% | 0.976 | -0.44 / -1.12 | -8.3% | -0.91 |
| B6 | B6 distance; B6 cointegration; B6 copula | -16.8% | -1.91 | 66% | 1.000 | -1.58 / -2.33 | -9.5% | -0.81 |
| B7 | B7 Kalman, fitted speed | -4.7% | -0.50 | 33% | 0.875 | -0.47 / -0.74 | -8.2% | -1.89 |
| C10 | C10a monthly residual | -2.4% | -0.23 | 17% | 0.725 | +0.03 / -0.45 | -12.6% | -1.78 |
| C10f | C10f five indices | +6.9% | +0.64 | 9% | 0.047 | +0.69 / +0.63 | +17.4% | +2.45 |

### 5. Portfolio leaderboard

Sorted by Sharpe ratio to 31 December 2025, from January 2020. S7: the seven published strategies. S8: with the volatility-jump rule C10f. ER is the baseline. The order is no recommendation: the best place is still a loss.

| Portfolio | Result a year | 95 % interval | Sharpe | Sortino | Largest drawdown | Recovery | p (profit) | 2020-22 / 2023-25 | Gain in Sharpe to the baseline (p) | Gain to the best member (p) | 2026 return | 2026 Sharpe | Passes |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **V1 trend vote** | -0.5% | -3.3% to +2.3% | -0.13 | -0.18 | 9% | -0.40 | 0.645 | -0.02 / -0.25 | +1.15 (0.000) |  | -1.1% | -0.41 | no |
| **S8 RG2** | -1.0% | -3.7% to +1.8% | -0.29 | -0.38 | 13% | -0.44 | 0.754 | -0.16 / -0.47 | +0.99 (0.022) | C10f: -0.94 (0.990) | +3.2% | +0.87 | no |
| **V2 currency vote** | -3.8% | -10.8% to +3.2% | -0.38 | -0.52 | 36% | -0.56 | 0.853 | -0.59 / -0.08 | +0.90 (0.030) |  | -6.2% | -0.83 | no |
| **S7 RG2** | -1.5% | -4.3% to +1.3% | -0.45 | -0.57 | 13% | -0.69 | 0.856 | -0.29 / -0.69 | +1.14 (0.006) | C10: -0.31 (0.721) | -2.8% | -0.88 | no |
| **S8 EC** | -0.8% | -2.0% to +0.4% | -0.52 | -0.82 | 9% | -0.51 | 0.894 | -0.26 / -0.95 | +0.76 (0.045) | C10f: -1.16 (0.991) | -0.9% | -1.04 | no |
| **WF** | -1.3% | -3.5% to +0.8% | -0.57 | -0.76 | 11% | -0.64 | 0.885 | -1.13 / -0.47 | +0.74 (0.083) |  | +3.2% | +0.87 | no |
| **S8 RG1** | -7.6% | -14.1% to -1.1% | -0.82 | -1.14 | 44% | -0.84 | 0.989 | -0.27 / -1.53 | +0.46 (0.046) | C10f: -1.46 (1.000) | -13.8% | -1.70 | no |
| **V3 pairs vote** | -2.2% | -3.5% to -0.8% | -1.20 | -1.59 | 13% | -0.97 | 0.999 | -1.21 / -1.19 | +0.08 (0.445) |  | -1.7% | -0.76 | no |
| **S8 CA** | -11.5% | -18.4% to -4.6% | -1.20 | -1.66 | 55% | -0.94 | 0.999 | -1.06 / -1.33 | +0.08 (0.226) | C10f: -1.85 (1.000) | -12.2% | -1.56 | no |
| **S7 RG1** | -10.9% | -16.8% to -4.9% | -1.26 | -1.65 | 50% | -1.00 | 1.000 | -0.69 / -1.99 | +0.33 (0.091) | C10: -1.09 (0.986) | -19.9% | -2.47 | no |
| **S8 ER** | -12.6% | -19.6% to -5.5% | -1.28 | -1.70 | 56% | -0.99 | 1.000 | -1.00 / -1.65 | baseline | C10f: -1.93 (1.000) | -13.0% | -1.75 | no |
| **S8 IV** | -13.6% | -20.8% to -6.4% | -1.33 | -1.78 | 60% | -0.97 | 1.000 | -1.15 / -1.50 | -0.05 (0.609) | C10f: -1.97 (1.000) | -9.3% | -0.94 | no |
| **S7 EC** | -1.7% | -2.5% to -0.9% | -1.43 | -1.89 | 11% | -0.90 | 1.000 | -1.13 / -2.01 | +0.17 (0.322) | C10: -1.72 (0.998) | -2.8% | -3.54 | no |
| **S7 ER** | -15.2% | -22.3% to -8.1% | -1.59 | -2.04 | 62% | -1.00 | 1.000 | -1.25 / -2.09 | baseline | C10: -1.30 (0.988) | -17.6% | -2.43 | no |
| **ALL28** | -13.7% | -19.5% to -7.9% | -1.63 | -2.18 | 58% | -0.99 | 1.000 | -1.33 / -2.03 | -0.35 (0.982) |  | -13.9% | -2.01 | no |
| **S7 CA** | -14.9% | -21.4% to -8.4% | -1.74 | -2.19 | 61% | -1.00 | 1.000 | -1.42 / -2.09 | -0.14 (0.950) | C10: -1.44 (0.995) | -17.8% | -2.36 | no |
| **S7 IV** | -16.5% | -23.2% to -9.7% | -1.78 | -2.24 | 65% | -1.00 | 1.000 | -1.46 / -2.14 | -0.19 (0.979) | C10: -1.48 (0.996) | -16.5% | -1.92 | no |

**Above zero after costs to 2025: 0 of 17 portfolios, 4 of 28 pairs. Passed: 0 and 0.** Better than the baseline and the best member in both halves: none.
Best portfolio V1 trend vote: deflated Sharpe 0.0% with 74 trials (95 % needed). Probability of overfitting over the 17 portfolios, 1297 common days: 8%. That low figure only says that the order of the portfolios is stable, not that any of them earns.

### 6. Return per year

| Portfolio | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |
|---|---|---|---|---|---|---|---|
| S7 EC | -0.5% | -2.6% | -1.8% | -2.1% | -1.5% | -1.7% | -2.8% |
| S7 ER | -18.2% | -17.7% | -4.0% | -13.1% | -18.3% | -17.2% | -17.6% |
| S7 IV | -18.0% | -20.8% | -2.2% | -15.2% | -19.5% | -18.9% | -16.5% |
| S7 CA | -16.7% | -17.7% | -2.6% | -11.3% | -21.0% | -16.7% | -17.8% |
| S7 RG1 | -8.6% | -7.3% | -5.2% | -8.8% | -16.0% | -18.8% | -19.9% |
| S7 RG2 | -1.2% | -0.4% | -2.0% | +0.2% | -5.9% | -0.1% | -2.8% |
| S8 EC | +1.3% | -1.3% | -1.4% | -1.9% | -1.5% | +0.0% | -0.9% |
| S8 ER | -15.4% | -14.6% | -2.9% | -12.6% | -18.0% | -11.2% | -13.0% |
| S8 IV | -16.1% | -16.7% | -1.0% | -14.9% | -19.3% | -12.0% | -9.3% |
| S8 CA | -13.8% | -14.3% | -1.3% | -11.0% | -20.3% | -7.5% | -12.2% |
| S8 RG1 | -1.3% | -4.4% | -4.2% | -8.5% | -15.7% | -12.8% | -13.8% |
| S8 RG2 | -1.3% | +0.7% | -1.4% | -0.2% | -6.2% | +2.3% | +3.2% |
| ALL28 | -16.1% | -13.3% | -6.9% | -13.4% | -17.5% | -13.4% | -13.9% |
| WF |  | -1.3% | -1.4% | -0.2% | -6.2% | +2.3% | +3.2% |
| V1 trend vote | -2.8% | -1.5% | +3.7% | -2.6% | -0.6% | +0.1% | -1.1% |
| V2 currency vote | -7.0% | -10.9% | -4.5% | +1.6% | -0.6% | -3.9% | -6.2% |
| V3 pairs vote | -3.2% | -1.1% | -2.9% | -0.1% | -2.6% | -3.5% | -1.7% |

WF starts in 2021, because a first year is needed to choose from. Chosen: 2021: S8 EC, 2022: S8 EC, 2023: S8 RG2, 2024: S8 RG2, 2025: S8 RG2, 2026: S8 RG2.

### 7. Who contributed what (percent a year, to 2025; 2026 in brackets)

| Portfolio | A1 | A2 | A3 | B5 | B6 | B7 | C10 | C10f | Resizing |
|---|---|---|---|---|---|---|---|---|---|
| S7 EC | -0.0% (-0.0%) | -0.0% (-0.1%) | -1.0% (-1.1%) | -0.0% (-0.1%) | -0.4% (-0.2%) | -0.0% (-0.1%) | -0.2% (-1.3%) |  | -0.00% |
| S7 ER | -0.9% (-1.1%) | -0.9% (-1.8%) | -3.5% (-3.1%) | -1.2% (-2.3%) | -6.1% (-3.0%) | -1.8% (-2.4%) | -0.8% (-4.9%) |  | -0.19% |
| S7 IV | -0.6% (-0.7%) | -0.5% (-0.8%) | -3.7% (-3.2%) | -1.3% (-1.1%) | -7.9% (-1.6%) | -1.7% (-2.9%) | -0.9% (-6.8%) |  | -0.57% |
| S7 CA | -0.4% (-0.6%) | -0.8% (-0.3%) | -3.3% (-2.9%) | -1.3% (-2.5%) | -6.2% (-2.5%) | -1.9% (-3.8%) | -0.9% (-6.2%) |  | -0.34% |
| S7 RG1 | -1.2% (-0.6%) | -1.9% (-2.3%) | -2.2% (-1.6%) | -0.7% (-2.9%) | -4.7% (-8.2%) | +0.0% (-3.1%) | -0.1% (-2.6%) |  | -0.56% |
| S7 RG2 | -0.7% (+0.0%) | -0.1% (+0.3%) | +0.0% (+0.0%) | +0.0% (+0.0%) | -0.6% (+0.0%) | -0.0% (+0.0%) | -0.0% (-2.9%) |  | -0.16% |
| S8 EC | -0.0% (-0.0%) | -0.0% (-0.1%) | -0.9% (-0.9%) | -0.0% (-0.0%) | -0.3% (-0.2%) | -0.0% (-0.1%) | -0.2% (-1.1%) | +0.7% (+1.5%) | -0.00% |
| S8 ER | -0.8% (-1.0%) | -0.9% (-1.7%) | -3.3% (-3.0%) | -1.1% (-2.4%) | -5.7% (-3.1%) | -1.8% (-2.4%) | -0.7% (-4.7%) | +1.8% (+5.0%) | -0.17% |
| S8 IV | -0.6% (-0.9%) | -0.5% (-0.9%) | -3.5% (-3.3%) | -1.3% (-1.1%) | -7.6% (-1.9%) | -1.7% (-3.0%) | -0.9% (-6.6%) | +2.4% (+8.7%) | -0.68% |
| S8 CA | -0.4% (-0.6%) | -0.7% (-0.2%) | -3.0% (-2.9%) | -1.3% (-2.7%) | -5.8% (-2.6%) | -1.9% (-3.9%) | -0.8% (-5.9%) | +2.6% (+6.2%) | -0.36% |
| S8 RG1 | -1.1% (-0.5%) | -1.8% (-2.1%) | -2.1% (-1.5%) | -0.7% (-2.7%) | -4.4% (-7.7%) | -0.0% (-2.9%) | -0.1% (-2.5%) | +2.6% (+5.6%) | -0.52% |
| S8 RG2 | -0.6% (+0.0%) | -0.1% (+0.3%) | +0.0% (+0.0%) | +0.0% (+0.0%) | -0.6% (+0.0%) | -0.0% (+0.0%) | -0.0% (-2.8%) | +0.4% (+5.6%) | -0.15% |
| ALL28 | -0.7% (-2.0%) | -0.8% (-1.5%) | -2.0% (-1.9%) | -2.7% (-3.2%) | -4.1% (-3.1%) | -3.0% (-3.7%) | -2.5% (-3.9%) | +2.0% (+5.0%) | -0.15% |

Resizing is already inside the contributions.

### 8. Costs, exposure and margin

Before costs: the same weights on the results without spread and swap (approximation with mean weights). Stress: every member's own extra cost times its mean weight. Positions of different strategies are not netted; "netted" shows how small the position would be if they were.

| Portfolio | Before costs | After costs | Spread x1.5 | Slippage 0.5 | Slippage 1 | Swap x1.5 | Mean gross position (x capital) | Largest | Netted mean | Largest single market | Largest margin | Days reduced by a limit |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| S7 EC | +0.2% | -1.7% | -1.9% | -2.2% | -2.7% | -2.4% | 0.7 | 0.8 | 0.3 | 0.1 | 0.2% | 0% |
| S7 ER | +1.4% | -15.2% | -16.3% | -17.4% | -19.7% | -21.5% | 4.8 | 10.3 | 3.1 | 3.1 | 5.1% | 15% |
| S7 IV | +3.5% | -16.5% | -17.7% | -19.0% | -21.5% | -23.9% | 5.1 | 10.0 | 3.4 | 3.3 | 5.2% | 40% |
| S7 CA | +2.2% | -14.9% | -16.0% | -17.1% | -19.3% | -21.2% | 4.5 | 10.3 | 3.0 | 3.2 | 6.9% | 21% |
| S7 RG1 | -0.6% | -10.9% | -11.5% | -12.1% | -13.3% | -14.8% | 2.8 | 7.3 | 2.4 | 1.7 | 5.4% | 3% |
| S7 RG2 | +0.4% | -1.5% | -1.6% | -1.8% | -2.1% | -2.2% | 0.6 | 2.5 | 0.6 | 0.9 | 1.3% | 0% |
| S8 EC | +1.0% | -0.8% | -1.0% | -1.3% | -1.7% | -1.4% | 0.6 | 0.8 | 0.3 | 0.1 | 0.2% | 0% |
| S8 ER | +3.3% | -12.6% | -13.7% | -14.8% | -17.1% | -18.5% | 4.5 | 10.3 | 2.9 | 3.1 | 5.1% | 12% |
| S8 IV | +5.9% | -13.6% | -14.9% | -16.3% | -19.0% | -20.8% | 5.0 | 9.9 | 3.3 | 3.3 | 5.2% | 35% |
| S8 CA | +4.9% | -11.5% | -12.6% | -13.8% | -16.1% | -17.5% | 4.3 | 10.3 | 2.8 | 3.2 | 6.9% | 17% |
| S8 RG1 | +2.2% | -7.6% | -8.3% | -8.9% | -10.2% | -11.3% | 2.6 | 6.9 | 2.2 | 1.5 | 5.1% | 3% |
| S8 RG2 | +1.0% | -1.0% | -1.1% | -1.3% | -1.7% | -1.7% | 0.6 | 2.6 | 0.6 | 0.8 | 1.2% | 0% |
| ALL28 | n/a | -13.7% | n/a | n/a | n/a | n/a | 4.8 | 7.8 | 2.8 | 2.2 | 4.3% | 14% |
| WF | n/a | -1.3% | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a |
| V1 trend vote | Sharpe +0.20 | -0.5% | -0.6% | n/a | -0.6% | -1.2% | n/a | n/a | n/a | n/a | n/a | n/a |
| V2 currency vote | Sharpe +0.05 | -3.8% | -4.3% | n/a | -6.1% | -5.3% | n/a | n/a | n/a | n/a | n/a | n/a |
| V3 pairs vote | Sharpe -0.39 | -2.2% | -2.2% | n/a | -2.5% | -2.8% | n/a | n/a | n/a | n/a | n/a | n/a |

Limits: 6 x capital in all, 1.5 x per market, checked on the evening before; new positions of the day can exceed them until the next check.

### 9. Voting

| Vote | Rule | Sharpe to 2025 | Sharpe without costs | Plain mean of the same rules | 2026 | Plain mean 2026 |
|---|---|---|---|---|---|---|
| V1 trend vote | 8 rules of A1 and A2, margin 4, six markets, 1/6 x 10 % / volatility of 126 days, at most 1 | -0.13 | +0.20 | -0.26 | -0.41 | -0.67 |
| V2 currency vote | 5 look-backs of A3, at least 3 agree, gross 2 | -0.38 | +0.05 | -0.67 | -0.83 | -0.85 |
| V3 pairs vote | B5, B7 fitted, B7 one-year without screening, at least 2 agree, 1/14 each | -1.20 | -0.39 | -1.64 | -0.76 | -1.64 |

Every configuration with its hash: register, entries `M5|...`. Daily returns of all 45 and of the members: `results/m5_portfolio_returns.csv`.

*Source: `docs/results/M5_PORTFOLIOS.md`*


---

# Part 5. Tables of the risk profiles

<a id="p-risk_profiles_tables"></a>

## Four risk profiles: tables

Generated by `scripts/rp_report.py`; rules in [RISK_PROFILE_PROTOCOL](docs/RISK_PROFILE_PROTOCOL.md), verdict in [RISK_PROFILES_REPORT](#p-risk_profiles_report). Virtual accounts, modelled costs, 2018 to 30 December 2026, no orders. **Every account separately:** `results/rp_accounts.csv` (units, profiles, sizes, forms), `results/rp_experiments.csv`, `results/rp_exits.csv`.

A: capital protection, B: conservative growth, C: moderate growth, D: aggressive growth. R: result divided by the planned risk of the setup. For A1, A2, B5, B7 this is a stop or loss limit of the strategy; for B6, A3 and C10 it is **an estimate, not a limit**.

### 1. How many setups can be traded at all

All units together: single markets, pairs, indices and whole rules. A setup is opened, or rejected for the reason given.

| Account | Start | Profile | Setups opened | Units with a trade | Rejected: smallest volume | ratio of legs | largest fall | daily limit | weekly limit | open risk | margin | not measurable |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| standard | 10 USD | A | 0 | 0 of 167 | 13,269 | 0 | 0 | 0 | 0 | 0 | 0 | 3 |
| standard | 10 USD | B | 0 | 0 of 167 | 13,269 | 0 | 0 | 0 | 0 | 0 | 0 | 3 |
| standard | 10 USD | C | 0 | 0 of 167 | 13,269 | 0 | 0 | 0 | 0 | 0 | 0 | 3 |
| standard | 10 USD | D | 0 | 0 of 167 | 13,269 | 0 | 0 | 0 | 0 | 0 | 0 | 3 |
| standard | 20 USD | A | 0 | 0 of 167 | 13,269 | 0 | 0 | 0 | 0 | 0 | 0 | 3 |
| standard | 20 USD | B | 0 | 0 of 167 | 13,269 | 0 | 0 | 0 | 0 | 0 | 0 | 3 |
| standard | 20 USD | C | 0 | 0 of 167 | 13,269 | 0 | 0 | 0 | 0 | 0 | 0 | 3 |
| standard | 20 USD | D | 0 | 0 of 167 | 13,269 | 0 | 0 | 0 | 0 | 0 | 0 | 3 |
| standard | 30 USD | A | 0 | 0 of 167 | 13,269 | 0 | 0 | 0 | 0 | 0 | 0 | 3 |
| standard | 30 USD | B | 0 | 0 of 167 | 13,269 | 0 | 0 | 0 | 0 | 0 | 0 | 3 |
| standard | 30 USD | C | 0 | 0 of 167 | 13,269 | 0 | 0 | 0 | 0 | 0 | 0 | 3 |
| standard | 30 USD | D | 0 | 0 of 167 | 13,269 | 0 | 0 | 0 | 0 | 0 | 0 | 3 |
| standard | 40 USD | A | 0 | 0 of 167 | 13,269 | 0 | 0 | 0 | 0 | 0 | 0 | 3 |
| standard | 40 USD | B | 0 | 0 of 167 | 13,269 | 0 | 0 | 0 | 0 | 0 | 0 | 3 |
| standard | 40 USD | C | 0 | 0 of 167 | 13,269 | 0 | 0 | 0 | 0 | 0 | 0 | 3 |
| standard | 40 USD | D | 0 | 0 of 167 | 13,269 | 0 | 0 | 0 | 0 | 0 | 0 | 3 |
| standard | 50 USD | A | 0 | 0 of 167 | 13,269 | 0 | 0 | 0 | 0 | 0 | 0 | 3 |
| standard | 50 USD | B | 0 | 0 of 167 | 13,269 | 0 | 0 | 0 | 0 | 0 | 0 | 3 |
| standard | 50 USD | C | 0 | 0 of 167 | 13,269 | 0 | 0 | 0 | 0 | 0 | 0 | 3 |
| standard | 50 USD | D | 0 | 0 of 167 | 13,269 | 0 | 0 | 0 | 0 | 0 | 0 | 3 |
| cent (scenario) | 10 USD | A | 723 | 12 of 167 | 12,537 | 9 | 0 | 0 | 0 | 0 | 0 | 3 |
| cent (scenario) | 10 USD | B | 1,089 | 16 of 167 | 12,123 | 57 | 0 | 0 | 0 | 0 | 0 | 3 |
| cent (scenario) | 10 USD | C | 1,499 | 24 of 167 | 11,249 | 147 | 364 | 2 | 0 | 8 | 0 | 3 |
| cent (scenario) | 10 USD | D | 1,896 | 48 of 167 | 10,950 | 183 | 215 | 1 | 1 | 23 | 0 | 3 |
| cent (scenario) | 20 USD | A | 1,084 | 16 of 167 | 12,128 | 57 | 0 | 0 | 0 | 0 | 0 | 3 |
| cent (scenario) | 20 USD | B | 1,971 | 48 of 167 | 11,000 | 183 | 85 | 2 | 0 | 28 | 0 | 3 |
| cent (scenario) | 20 USD | C | 2,084 | 61 of 167 | 9,735 | 371 | 1,047 | 2 | 0 | 30 | 0 | 3 |
| cent (scenario) | 20 USD | D | 2,481 | 73 of 167 | 9,162 | 501 | 1,092 | 1 | 1 | 31 | 0 | 3 |
| cent (scenario) | 30 USD | A | 1,507 | 24 of 167 | 11,606 | 146 | 0 | 2 | 0 | 8 | 0 | 3 |
| cent (scenario) | 30 USD | B | 2,165 | 61 of 167 | 9,757 | 369 | 945 | 2 | 0 | 31 | 0 | 3 |
| cent (scenario) | 30 USD | C | 2,702 | 71 of 167 | 8,884 | 534 | 1,080 | 2 | 0 | 67 | 0 | 3 |
| cent (scenario) | 30 USD | D | 3,069 | 80 of 167 | 8,157 | 694 | 1,199 | 1 | 2 | 145 | 0 | 3 |
| cent (scenario) | 40 USD | A | 1,989 | 48 of 167 | 11,072 | 180 | 0 | 2 | 0 | 26 | 0 | 3 |
| cent (scenario) | 40 USD | B | 2,584 | 73 of 167 | 9,148 | 504 | 991 | 2 | 0 | 40 | 0 | 3 |
| cent (scenario) | 40 USD | C | 3,102 | 80 of 167 | 8,165 | 695 | 1,161 | 2 | 0 | 142 | 0 | 3 |
| cent (scenario) | 40 USD | D | 3,794 | 90 of 167 | 6,622 | 708 | 1,485 | 1 | 2 | 657 | 0 | 3 |
| cent (scenario) | 50 USD | A | 2,242 | 57 of 167 | 10,358 | 254 | 293 | 2 | 0 | 120 | 0 | 3 |
| cent (scenario) | 50 USD | B | 2,946 | 76 of 167 | 8,555 | 563 | 1,015 | 2 | 0 | 186 | 0 | 3 |
| cent (scenario) | 50 USD | C | 3,738 | 88 of 167 | 7,027 | 738 | 1,147 | 1 | 0 | 617 | 0 | 3 |
| cent (scenario) | 50 USD | D | 4,443 | 103 of 167 | 5,754 | 707 | 1,731 | 1 | 2 | 628 | 0 | 3 |
| no volume limits (theory) | any | A | 8,169 | 154 of 167 | 0 | 0 | 1,878 | 2 | 0 | 3,187 | 0 | 3 |
| no volume limits (theory) | any | B | 7,674 | 154 of 167 | 0 | 0 | 2,642 | 2 | 0 | 2,918 | 0 | 3 |
| no volume limits (theory) | any | C | 7,416 | 154 of 167 | 0 | 0 | 3,091 | 1 | 0 | 2,731 | 0 | 3 |
| no volume limits (theory) | any | D | 7,228 | 154 of 167 | 0 | 0 | 3,466 | 1 | 3 | 2,541 | 0 | 3 |

### 2. Whole rules without volume limits: what the profile alone does

Theory: any small volume is allowed. The starting size then makes no difference in percent. Closed: day on which the largest allowed fall was reached; no new trade after it.

| Rule | Signals | A: result (largest fall) | B: result (largest fall) | C: result (largest fall) | D: result (largest fall) | A: setups | B: setups | C: setups | D: setups | A: closed | B: closed | C: closed | D: closed |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| A1 12 months | 548 | -1.9% (4%) | -3.7% (6%) | -5.5% (9%) | -6.0% (10%) | 188 | 140 | 140 | 138 | open | 2024-11-22 | 2024-11-06 | 2024-10-21 |
| A1 6 months | 584 | -2.9% (4%) | -3.6% (6%) | -4.9% (8%) | -6.5% (11%) | 190 | 178 | 162 | 162 | 2026-07-15 | 2025-12-26 | 2025-04-11 | 2025-04-03 |
| A1 3 months | 602 | -1.5% (3%) | -4.4% (6%) | -5.9% (8%) | -6.8% (10%) | 206 | 166 | 158 | 78 | open | 2025-03-11 | 2024-11-12 | 2021-07-02 |
| A1 1 month | 606 | +0.1% (1%) | +0.1% (3%) | +0.0% (4%) | -0.0% (6%) | 208 | 208 | 208 | 208 | open | open | open | open |
| A2 SMA 20/100 | 161 | -3.9% (4%) | -6.2% (7%) | -8.5% (9%) | -9.9% (11%) | 19 | 16 | 15 | 13 | 2020-03-20 | 2020-03-05 | 2020-02-28 | 2019-10-07 |
| A2 SMA 50/200 | 76 | -0.4% (4%) | -0.9% (8%) | -4.9% (8%) | -6.5% (11%) | 20 | 20 | 14 | 14 | 2022-12-13 | 2022-11-15 | 2021-08-20 | 2021-08-19 |
| A2 Donchian 20/10 | 457 | -2.7% (4%) | -3.4% (6%) | -2.6% (8%) | -3.3% (10%) | 28 | 24 | 20 | 19 | 2019-03-08 | 2019-02-07 | 2018-12-04 | 2018-12-03 |
| A2 Donchian 55/20 | 240 | -2.2% (4%) | -2.7% (6%) | -3.4% (9%) | -2.5% (10%) | 25 | 20 | 15 | 13 | 2020-02-04 | 2019-10-02 | 2019-05-14 | 2019-03-08 |
| A3 1 month | 106 | -3.9% (4%) | -5.8% (6%) | -7.7% (8%) | -9.4% (10%) | 79 | 51 | 45 | 44 | 2024-12-09 | 2022-08-05 | 2022-02-28 | 2022-01-21 |
| A3 3 months | 104 | -2.9% (3%) | -5.9% (6%) | -7.8% (8%) | -9.9% (10%) | 104 | 68 | 46 | 45 | open | 2023-12-15 | 2022-02-02 | 2022-01-06 |
| A3 6 months | 101 | -2.4% (3%) | -4.8% (6%) | -7.2% (8%) | -9.2% (10%) | 101 | 101 | 82 | 81 | open | open | 2025-05-12 | 2025-04-11 |
| A3 9 months | 98 | -1.8% (2%) | -3.5% (4%) | -5.2% (6%) | -6.9% (8%) | 98 | 98 | 98 | 98 | open | open | open | open |
| A3 12 months | 95 | -1.0% (2%) | -2.0% (4%) | -3.1% (5%) | -4.1% (7%) | 95 | 95 | 95 | 95 | open | open | open | open |
| B5 published | 24 | -1.0% (1%) | -2.0% (2%) | -3.0% (3%) | -3.9% (5%) | 21 | 21 | 21 | 21 | open | open | open | open |
| B5 unscreened | 244 | -3.5% (4%) | -6.8% (7%) | -8.3% (9%) | -9.7% (10%) | 82 | 78 | 76 | 72 | 2026-03-20 | 2026-01-06 | 2025-10-27 | 2025-06-26 |
| B7 fitted | 42 | -0.3% (1%) | -0.6% (2%) | -1.0% (3%) | -1.3% (3%) | 36 | 36 | 36 | 36 | open | open | open | open |
| B7 one-year | 24 | -1.4% (1%) | -2.8% (3%) | -4.1% (4%) | -5.5% (6%) | 21 | 21 | 21 | 21 | open | open | open | open |
| B7 fitted, unscreened | 450 | -3.9% (4%) | -5.1% (6%) | -7.2% (8%) | -9.2% (11%) | 144 | 119 | 117 | 116 | 2024-05-29 | 2023-03-13 | 2023-02-02 | 2023-01-26 |
| B7 one-year, unscreened | 217 | -3.3% (4%) | -5.8% (6%) | -8.3% (9%) | -11.0% (11%) | 85 | 72 | 71 | 71 | open | 2026-03-10 | 2026-01-22 | 2026-01-14 |
| B6 distance | 328 | -1.1% (2%) | -2.2% (5%) | -3.4% (7%) | -4.5% (9%) | 84 | 84 | 84 | 84 | open | open | open | open |
| B6 cointegration | 86 | -1.9% (2%) | -3.8% (4%) | -5.7% (6%) | -7.5% (8%) | 38 | 38 | 38 | 38 | open | open | open | open |
| B6 copula | 870 | -2.9% (3%) | -5.7% (6%) | -7.4% (8%) | -9.7% (11%) | 102 | 102 | 89 | 89 | open | 2026-10-22 | 2025-10-10 | 2025-08-20 |
| C10a monthly residual | 71 | -1.1% (1%) | -2.2% (3%) | -3.3% (4%) | -4.4% (5%) | 71 | 71 | 71 | 71 | open | open | open | open |
| C10b monthly plain | 71 | -0.9% (1%) | -1.8% (3%) | -2.7% (4%) | -3.6% (6%) | 71 | 71 | 71 | 71 | open | open | open | open |
| C10c weekly residual | 417 | -3.8% (4%) | -5.5% (6%) | -6.6% (8%) | -8.7% (11%) | 147 | 110 | 63 | 63 | 2021-10-28 | 2021-02-12 | 2020-03-19 | 2020-03-19 |
| C10d weekly plain | 417 | -4.5% (5%) | -5.9% (6%) | -7.8% (8%) | -9.0% (10%) | 165 | 144 | 128 | 63 | 2022-03-01 | 2021-10-06 | 2021-06-17 | 2020-03-19 |
| C10e Nasdaq / S&P 500 | 80 | -2.8% (3%) | -5.6% (6%) | -7.7% (8%) | -8.4% (10%) | 80 | 79 | 76 | 69 | open | 2026-12-17 | 2026-10-15 | 2026-06-03 |
| C10f five indices | 403 | +6.7% (2%) | +13.7% (4%) | +21.0% (5%) | +26.5% (7%) | 402 | 402 | 402 | 401 | open | open | open | open |
| C10f Nasdaq (found here) | 210 | +7.4% (1%) | +15.3% (2%) | +23.7% (3%) | +32.7% (4%) | 210 | 210 | 210 | 210 | open | open | open | open |

#### The same without account limits

Only the risk per setup counts. This shows what the limits hide.

| Rule | A: result (largest fall) | B: result (largest fall) | C: result (largest fall) | D: result (largest fall) | Mean R net | Mean R before costs | Won | Profit factor | Worst setup, R | Setups worse than -1 R | Most losses in a row |
|---|---|---|---|---|---|---|---|---|---|---|---|
| A1 12 months | -2.7% (5%) | -5.5% (9%) | -8.4% (13%) | -11.3% (18%) | -0.020 | +0.014 | 49% | 0.90 | -1.2 | 1.1% | 10 |
| A1 6 months | -4.6% (8%) | -9.1% (15%) | -13.5% (21%) | -17.8% (27%) | -0.032 | +0.003 | 48% | 0.85 | -1.1 | 0.9% | 11 |
| A1 3 months | -3.2% (5%) | -6.5% (10%) | -9.8% (15%) | -13.1% (19%) | -0.021 | +0.011 | 49% | 0.89 | -1.1 | 0.5% | 10 |
| A1 1 month | -4.8% (7%) | -9.5% (13%) | -14.1% (19%) | -18.6% (24%) | -0.032 | +0.001 | 48% | 0.84 | -1.1 | 0.5% | 12 |
| A2 SMA 20/100 | -3.2% (12%) | -6.7% (22%) | -10.6% (31%) | -14.8% (38%) | -0.073 | +0.136 | 24% | 0.88 | -1.6 | 22.4% | 13 |
| A2 SMA 50/200 | -7.7% (11%) | -15.1% (21%) | -22.0% (30%) | -28.6% (38%) | -0.417 | -0.085 | 11% | 0.56 | -2.5 | 25.0% | 23 |
| A2 Donchian 20/10 | -14.8% (19%) | -27.9% (35%) | -39.5% (48%) | -49.6% (59%) | -0.136 | -0.031 | 32% | 0.74 | -1.4 | 10.3% | 14 |
| A2 Donchian 55/20 | -9.2% (13%) | -18.1% (25%) | -26.5% (35%) | -34.4% (45%) | -0.157 | +0.002 | 28% | 0.75 | -1.3 | 13.3% | 15 |
| A3 1 month | -4.2% (5%) | -8.2% (9%) | -12.1% (13%) | -15.9% (17%) | -0.166 | -0.075 | 34% | 0.35 | -1.1 | 1.0% | 14 |
| A3 3 months | -2.9% (3%) | -5.8% (7%) | -8.6% (10%) | -11.3% (13%) | -0.114 | -0.034 | 41% | 0.53 | -1.4 | 1.0% | 11 |
| A3 6 months | -2.4% (3%) | -4.8% (6%) | -7.1% (9%) | -9.4% (11%) | -0.096 | -0.018 | 42% | 0.58 | -1.0 | 0.0% | 8 |
| A3 9 months | -1.8% (2%) | -3.5% (4%) | -5.2% (6%) | -6.9% (8%) | -0.072 | +0.002 | 45% | 0.62 | -1.0 | 0.0% | 7 |
| A3 12 months | -1.0% (2%) | -2.0% (4%) | -3.1% (5%) | -4.1% (7%) | -0.043 | +0.027 | 52% | 0.76 | -0.9 | 0.0% | 5 |
| B5 published | -1.0% (1%) | -2.0% (2%) | -3.1% (3%) | -4.1% (4%) | -0.171 | -0.042 | 50% | 0.37 | -1.2 | 8.3% | 4 |
| B5 unscreened | -9.1% (10%) | -17.4% (19%) | -25.0% (27%) | -32.0% (35%) | -0.155 | -0.043 | 47% | 0.48 | -1.6 | 7.4% | 10 |
| B7 fitted | -0.8% (1%) | -1.6% (2%) | -2.4% (3%) | -3.3% (4%) | -0.078 | -0.035 | 52% | 0.61 | -1.3 | 9.5% | 5 |
| B7 one-year | -1.4% (1%) | -2.9% (3%) | -4.3% (4%) | -5.7% (6%) | -0.240 | -0.111 | 42% | 0.27 | -1.3 | 8.3% | 4 |
| B7 fitted, unscreened | -8.6% (9%) | -16.5% (18%) | -23.9% (26%) | -30.6% (33%) | -0.080 | -0.037 | 51% | 0.53 | -2.0 | 4.7% | 9 |
| B7 one-year, unscreened | -9.0% (9%) | -17.2% (18%) | -24.8% (26%) | -31.8% (33%) | -0.172 | -0.056 | 44% | 0.46 | -1.5 | 11.5% | 18 |
| B6 distance | -6.9% (10%) | -13.6% (19%) | -19.9% (27%) | -26.0% (35%) | -0.086 | +0.086 | 52% | 0.63 | -3.4 | 4.9% | 18 |
| B6 cointegration | -3.7% (4%) | -7.4% (8%) | -10.9% (12%) | -14.3% (16%) | -0.176 | -0.032 | 50% | 0.40 | -4.1 | 5.8% | 7 |
| B6 copula | -28.5% (29%) | -49.3% (50%) | -64.4% (65%) | -75.2% (76%) | -0.152 | +0.034 | 53% | 0.41 | -4.2 | 5.4% | 14 |
| C10a monthly residual | -1.1% (1%) | -2.2% (3%) | -3.3% (4%) | -4.4% (5%) | -0.063 | +0.050 | 39% | 0.65 | -1.0 | 0.0% | 10 |
| C10b monthly plain | -0.9% (1%) | -1.8% (3%) | -2.7% (4%) | -3.6% (6%) | -0.051 | +0.045 | 42% | 0.72 | -0.7 | 0.0% | 9 |
| C10c weekly residual | -10.2% (10%) | -19.4% (20%) | -27.8% (28%) | -35.3% (36%) | -0.103 | +0.001 | 40% | 0.54 | -4.0 | 2.4% | 12 |
| C10d weekly plain | -7.4% (8%) | -14.3% (15%) | -20.8% (21%) | -26.8% (28%) | -0.074 | +0.015 | 44% | 0.64 | -3.5 | 1.2% | 9 |
| C10e Nasdaq / S&P 500 | -2.8% (3%) | -5.6% (6%) | -8.3% (9%) | -11.0% (12%) | -0.144 | -0.068 | 40% | 0.51 | -1.8 | 1.2% | 6 |
| C10f five indices | +6.6% (2%) | +13.4% (4%) | +20.6% (5%) | +28.1% (7%) | +0.064 | +0.079 | 57% | 1.36 | -3.7 | 3.0% | 8 |
| C10f Nasdaq (found here) | +7.4% (1%) | +15.3% (2%) | +23.7% (3%) | +32.7% (4%) | +0.137 | +0.147 | 58% | 1.86 | -2.1 | 3.3% | 5 |

### 3. standard: setups opened by starting size

Broker's volumes as measured. Setups opened with 10 / 20 / 30 / 40 / 50 USD, out of the signals.

| Rule | Signals | A | B | C | D |
|---|---|---|---|---|---|
| A1 12 months | 548 | 0 / 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 / 0 |
| A1 6 months | 584 | 0 / 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 / 0 |
| A1 3 months | 602 | 0 / 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 / 0 |
| A1 1 month | 606 | 0 / 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 / 0 |
| A2 SMA 20/100 | 161 | 0 / 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 / 0 |
| A2 SMA 50/200 | 76 | 0 / 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 / 0 |
| A2 Donchian 20/10 | 457 | 0 / 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 / 0 |
| A2 Donchian 55/20 | 240 | 0 / 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 / 0 |
| A3 1 month | 106 | 0 / 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 / 0 |
| A3 3 months | 104 | 0 / 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 / 0 |
| A3 6 months | 101 | 0 / 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 / 0 |
| A3 9 months | 98 | 0 / 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 / 0 |
| A3 12 months | 95 | 0 / 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 / 0 |
| B5 published | 24 | 0 / 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 / 0 |
| B5 unscreened | 244 | 0 / 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 / 0 |
| B7 fitted | 42 | 0 / 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 / 0 |
| B7 one-year | 24 | 0 / 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 / 0 |
| B7 fitted, unscreened | 450 | 0 / 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 / 0 |
| B7 one-year, unscreened | 217 | 0 / 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 / 0 |
| B6 distance | 328 | 0 / 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 / 0 |
| B6 cointegration | 86 | 0 / 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 / 0 |
| B6 copula | 870 | 0 / 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 / 0 |
| C10a monthly residual | 71 | 0 / 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 / 0 |
| C10b monthly plain | 71 | 0 / 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 / 0 |
| C10c weekly residual | 417 | 0 / 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 / 0 |
| C10d weekly plain | 417 | 0 / 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 / 0 |
| C10e Nasdaq / S&P 500 | 80 | 0 / 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 / 0 |
| C10f five indices | 403 | 0 / 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 / 0 |
| C10f Nasdaq (found here) | 210 | 0 / 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 / 0 |

#### standard: end equity in USD

From 10 / 20 / 30 / 40 / 50 USD. No change means no trade.

| Rule | A | B | C | D |
|---|---|---|---|---|
| none of the rules could trade |  |  |  |  |

### 4. cent (scenario): setups opened by starting size

**Scenario:** one hundredth of the standard volumes for every instrument; not verified for this broker. Setups opened with 10 / 20 / 30 / 40 / 50 USD, out of the signals.

| Rule | Signals | A | B | C | D |
|---|---|---|---|---|---|
| A1 12 months | 548 | 0 / 0 / 0 / 5 / 6 | 0 / 5 / 7 / 33 / 60 | 0 / 7 / 45 / 91 / 150 | 5 / 33 / 91 / 159 / 191 |
| A1 6 months | 584 | 0 / 0 / 0 / 10 / 12 | 0 / 10 / 13 / 39 / 66 | 0 / 13 / 51 / 96 / 152 | 10 / 39 / 96 / 173 / 203 |
| A1 3 months | 602 | 0 / 0 / 0 / 12 / 15 | 0 / 12 / 16 / 42 / 69 | 0 / 16 / 54 / 99 / 155 | 12 / 42 / 101 / 165 / 156 |
| A1 1 month | 606 | 0 / 0 / 0 / 11 / 15 | 0 / 11 / 16 / 42 / 67 | 0 / 16 / 53 / 98 / 146 | 11 / 42 / 98 / 84 / 100 |
| A2 SMA 20/100 | 161 | 1 / 5 / 14 / 42 / 55 | 5 / 46 / 15 / 20 / 21 | 18 / 14 / 20 / 21 / 20 | 11 / 18 / 19 / 25 / 20 |
| A2 SMA 50/200 | 76 | 0 / 2 / 4 / 15 / 21 | 2 / 11 / 19 / 25 / 26 | 4 / 19 / 30 / 27 / 22 | 11 / 25 / 29 / 22 / 20 |
| A2 Donchian 20/10 | 457 | 4 / 22 / 50 / 90 / 56 | 20 / 89 / 26 / 30 / 29 | 25 / 23 / 36 / 28 / 34 | 90 / 29 / 28 / 31 / 30 |
| A2 Donchian 55/20 | 240 | 2 / 10 / 26 / 58 / 76 | 10 / 42 / 21 / 28 / 33 | 26 / 18 / 27 / 20 / 26 | 50 / 23 / 18 / 22 / 20 |
| A3 1 month | 106 | 0 / 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 / 0 |
| A3 3 months | 104 | 0 / 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 / 0 |
| A3 6 months | 101 | 0 / 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 / 0 |
| A3 9 months | 98 | 0 / 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 / 0 |
| A3 12 months | 95 | 0 / 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 / 0 |
| B5 published | 24 | 0 / 0 / 0 / 0 / 0 | 0 / 0 / 2 / 1 / 1 | 0 / 2 / 1 / 2 / 1 | 0 / 1 / 2 / 1 / 4 |
| B5 unscreened | 244 | 0 / 0 / 0 / 1 / 11 | 0 / 1 / 11 / 15 / 22 | 0 / 9 / 19 / 18 / 23 | 1 / 15 / 18 / 27 / 37 |
| B7 fitted | 42 | 0 / 0 / 0 / 1 / 1 | 0 / 1 / 1 / 4 / 4 | 0 / 1 / 3 / 3 / 8 | 1 / 4 / 3 / 5 / 8 |
| B7 one-year | 24 | 0 / 0 / 0 / 1 / 0 | 0 / 1 / 1 / 1 / 2 | 0 / 1 / 0 / 1 / 0 | 1 / 1 / 1 / 1 / 5 |
| B7 fitted, unscreened | 450 | 0 / 0 / 1 / 4 / 7 | 0 / 4 / 15 / 31 / 35 | 1 / 14 / 44 / 42 / 51 | 4 / 29 / 41 / 53 / 72 |
| B7 one-year, unscreened | 217 | 0 / 0 / 0 / 4 / 5 | 0 / 4 / 7 / 16 / 20 | 0 / 7 / 17 / 19 / 20 | 4 / 15 / 20 / 20 / 31 |
| B6 distance | 328 | 0 / 0 / 0 / 0 / 1 | 0 / 0 / 0 / 1 / 8 | 0 / 0 / 7 / 9 / 18 | 0 / 1 / 9 / 21 / 33 |
| B6 cointegration | 86 | 0 / 0 / 1 / 0 / 2 | 0 / 0 / 1 / 2 / 4 | 1 / 1 / 3 / 5 / 7 | 0 / 2 / 5 / 6 / 8 |
| B6 copula | 870 | 0 / 0 / 0 / 0 / 7 | 0 / 0 / 11 / 3 / 29 | 0 / 11 / 16 / 24 / 30 | 0 / 3 / 26 / 35 / 65 |
| C10a monthly residual | 71 | 0 / 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 / 0 |
| C10b monthly plain | 71 | 0 / 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 / 0 |
| C10c weekly residual | 417 | 0 / 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 / 1 | 0 / 0 / 0 / 4 / 18 |
| C10d weekly plain | 417 | 0 / 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 / 4 |
| C10e Nasdaq / S&P 500 | 80 | 0 / 21 / 21 / 29 / 31 | 21 / 28 / 30 / 44 / 57 | 21 / 29 / 40 / 62 / 64 | 27 / 47 / 59 / 72 / 76 |
| C10f five indices | 403 | 121 / 145 / 173 / 183 / 205 | 146 / 183 / 204 / 206 / 234 | 172 / 204 / 225 / 234 / 246 | 184 / 209 / 237 / 253 / 277 |
| C10f Nasdaq (found here) | 210 | 29 / 111 / 175 / 210 / 210 | 115 / 210 / 210 / 210 / 210 | 201 / 210 / 210 / 210 / 210 | 210 / 210 / 210 / 210 / 210 |

#### cent (scenario): end equity in USD

From 10 / 20 / 30 / 40 / 50 USD. No change means no trade.

| Rule | A | B | C | D |
|---|---|---|---|---|
| A1 12 months | 10.00 / 20.00 / 30.00 / 40.03 / 49.91 | 10.00 / 20.03 / 30.02 / 40.35 / 49.96 | 10.00 / 20.02 / 30.18 / 40.65 / 49.10 | 10.03 / 20.35 / 30.66 / 39.05 / 50.05 |
| A1 6 months | 10.00 / 20.00 / 30.00 / 39.94 / 49.83 | 10.00 / 19.94 / 29.94 / 40.19 / 50.10 | 10.00 / 19.94 / 30.05 / 39.77 / 49.37 | 9.94 / 20.19 / 29.77 / 39.93 / 49.10 |
| A1 3 months | 10.00 / 20.00 / 30.00 / 40.10 / 49.91 | 10.00 / 20.10 / 30.02 / 40.22 / 50.21 | 10.00 / 20.02 / 30.00 / 40.58 / 48.89 | 10.10 / 20.22 / 30.39 / 38.63 / 45.44 |
| A1 1 month | 10.00 / 20.00 / 30.00 / 39.92 / 49.92 | 10.00 / 19.92 / 29.80 / 39.57 / 49.30 | 10.00 / 19.80 / 29.23 / 38.81 / 47.22 | 9.92 / 19.57 / 28.81 / 36.20 / 45.27 |
| A2 SMA 20/100 | 10.02 / 20.19 / 30.58 / 42.45 / 51.44 | 10.19 / 22.00 / 28.60 / 37.97 / 47.11 | 10.74 / 18.69 / 27.71 / 36.79 / 45.90 | 9.18 / 18.05 / 27.11 / 35.97 / 44.69 |
| A2 SMA 50/200 | 10.00 / 20.66 / 30.85 / 40.73 / 50.29 | 10.66 / 20.58 / 29.63 / 40.91 / 51.10 | 10.52 / 19.63 / 30.47 / 39.74 / 50.33 | 10.58 / 20.63 / 29.55 / 39.82 / 50.79 |
| A2 Donchian 20/10 | 9.93 / 19.90 / 30.44 / 40.06 / 47.96 | 9.91 / 20.20 / 29.06 / 38.29 / 48.63 | 10.18 / 19.20 / 28.25 / 38.41 / 47.44 | 10.52 / 18.76 / 28.44 / 37.98 / 46.73 |
| A2 Donchian 55/20 | 9.98 / 20.03 / 30.36 / 39.16 / 48.01 | 10.03 / 18.97 / 28.39 / 38.22 / 47.83 | 10.36 / 18.60 / 29.18 / 38.80 / 47.37 | 9.10 / 18.33 / 29.19 / 37.20 / 47.27 |
| B5 published | 10.00 / 20.00 / 30.00 / 40.00 / 50.00 | 10.00 / 20.00 / 29.82 / 39.84 / 49.93 | 10.00 / 19.82 / 29.73 / 39.64 / 49.57 | 10.00 / 19.84 / 29.64 / 39.53 / 48.78 |
| B5 unscreened | 10.00 / 20.00 / 30.00 / 40.04 / 49.97 | 10.00 / 20.04 / 29.71 / 38.80 / 50.20 | 10.00 / 19.86 / 29.68 / 39.51 / 47.20 | 10.04 / 18.46 / 29.09 / 37.36 / 46.26 |
| B7 fitted | 10.00 / 20.00 / 30.00 / 39.98 / 49.96 | 10.00 / 19.98 / 29.96 / 39.99 / 49.65 | 10.00 / 19.96 / 29.97 / 39.90 / 49.84 | 9.98 / 19.99 / 29.90 / 40.22 / 48.98 |
| B7 one-year | 10.00 / 20.00 / 30.00 / 39.88 / 50.00 | 10.00 / 19.88 / 29.98 / 39.84 / 49.54 | 10.00 / 19.98 / 30.00 / 39.96 / 50.00 | 9.88 / 19.84 / 29.96 / 39.48 / 48.04 |
| B7 fitted, unscreened | 10.00 / 20.00 / 29.93 / 40.00 / 49.92 | 10.00 / 20.00 / 29.76 / 39.29 / 49.42 | 9.93 / 19.75 / 29.13 / 38.86 / 48.00 | 10.00 / 19.25 / 29.18 / 37.94 / 49.22 |
| B7 one-year, unscreened | 10.00 / 20.00 / 30.00 / 39.81 / 50.14 | 10.00 / 19.81 / 30.18 / 38.85 / 49.27 | 10.00 / 20.18 / 29.55 / 39.07 / 46.62 | 9.81 / 18.88 / 29.08 / 38.13 / 47.28 |
| B6 distance | 10.00 / 20.00 / 30.00 / 40.00 / 49.82 | 10.00 / 20.00 / 30.00 / 39.82 / 49.42 | 10.00 / 20.00 / 29.41 / 38.95 / 48.16 | 10.00 / 19.82 / 28.95 / 38.45 / 47.62 |
| B6 cointegration | 10.00 / 20.00 / 29.76 / 40.00 / 49.45 | 10.00 / 20.00 / 29.92 / 39.58 / 48.78 | 9.76 / 19.92 / 28.61 / 38.06 / 47.71 | 10.00 / 19.58 / 28.06 / 37.45 / 48.89 |
| B6 copula | 10.00 / 20.00 / 30.00 / 40.00 / 49.84 | 10.00 / 20.00 / 29.56 / 39.44 / 48.74 | 10.00 / 19.56 / 29.38 / 38.46 / 48.24 | 10.00 / 19.44 / 28.57 / 36.68 / 48.75 |
| C10c weekly residual | 10.00 / 20.00 / 30.00 / 40.00 / 50.00 | 10.00 / 20.00 / 30.00 / 40.00 / 50.00 | 10.00 / 20.00 / 30.00 / 40.00 / 50.17 | 10.00 / 20.00 / 30.00 / 40.01 / 48.81 |
| C10d weekly plain | 10.00 / 20.00 / 30.00 / 40.00 / 50.00 | 10.00 / 20.00 / 30.00 / 40.00 / 50.00 | 10.00 / 20.00 / 30.00 / 40.00 / 50.00 | 10.00 / 20.00 / 30.00 / 40.00 / 49.55 |
| C10e Nasdaq / S&P 500 | 10.00 / 19.90 / 29.84 / 39.31 / 49.78 | 9.90 / 19.39 / 29.39 / 38.59 / 48.28 | 9.78 / 19.41 / 29.21 / 38.21 / 46.71 | 9.41 / 18.31 / 28.65 / 36.84 / 45.31 |
| C10f five indices | 10.09 / 20.27 / 30.62 / 40.78 / 50.19 | 10.28 / 20.75 / 30.80 / 42.14 / 51.71 | 10.56 / 20.81 / 33.10 / 42.07 / 55.77 | 10.67 / 21.74 / 31.80 / 46.24 / 53.98 |
| C10f Nasdaq (found here) | 10.04 / 20.49 / 31.26 / 42.19 / 53.03 | 10.72 / 22.26 / 33.90 / 45.26 / 56.73 | 11.92 / 24.21 / 36.44 / 48.66 / 61.16 | 12.59 / 26.15 / 39.17 / 52.64 / 65.47 |

### 5. Money needed

Starting equity from which 95 % of a rule's setups pass the volume and ratio rules. Standard account, then the cent scenario in brackets.

| Rule | Profile A | Profile B | Profile C | Profile D | Smallest budget of any setup, USD |
|---|---|---|---|---|---|
| A1 12 months | 95,026 (950) | 47,513 (475) | 31,675 (317) | 23,756 (238) | 7.58 (0.0758) |
| A1 6 months | 91,722 (917) | 45,861 (459) | 30,574 (306) | 22,931 (229) | 7.58 (0.0758) |
| A1 3 months | 89,173 (892) | 44,586 (446) | 29,724 (297) | 22,293 (223) | 7.58 (0.0758) |
| A1 1 month | 89,164 (892) | 44,582 (446) | 29,721 (297) | 22,291 (223) | 7.58 (0.0758) |
| A2 SMA 20/100 | 18,572 (186) | 9,286 (93) | 6,191 (62) | 4,643 (46) | 2.15 (0.0215) |
| A2 SMA 50/200 | 20,721 (207) | 10,360 (104) | 6,907 (69) | 5,180 (52) | 4.64 (0.0464) |
| A2 Donchian 20/10 | 25,257 (253) | 12,628 (126) | 8,419 (84) | 6,314 (63) | 2.25 (0.0225) |
| A2 Donchian 55/20 | 22,693 (227) | 11,347 (113) | 7,564 (76) | 5,673 (57) | 1.86 (0.0186) |
| A3 1 month | 280,687 (2,807) | 140,344 (1,403) | 93,562 (936) | 70,172 (702) | 103.38 (1.0338) |
| A3 3 months | 238,679 (2,387) | 119,339 (1,193) | 79,560 (796) | 59,670 (597) | 89.46 (0.8946) |
| A3 6 months | 232,626 (2,326) | 116,313 (1,163) | 77,542 (775) | 58,156 (582) | 77.26 (0.7726) |
| A3 9 months | 271,425 (2,714) | 135,712 (1,357) | 90,475 (905) | 67,856 (679) | 100.85 (1.0085) |
| A3 12 months | 256,510 (2,565) | 128,255 (1,283) | 85,503 (855) | 64,127 (641) | 106.57 (1.0657) |
| B5 published | 214,990 (2,150) | 107,495 (1,075) | 71,663 (717) | 53,748 (537) | 14.38 (0.1438) |
| B5 unscreened | 206,053 (2,061) | 103,027 (1,030) | 68,684 (687) | 51,513 (515) | 9.35 (0.0935) |
| B7 fitted | 213,766 (2,138) | 106,883 (1,069) | 71,255 (713) | 53,441 (534) | 8.04 (0.0804) |
| B7 one-year | 214,983 (2,150) | 107,492 (1,075) | 71,661 (717) | 53,746 (537) | 8.24 (0.0824) |
| B7 fitted, unscreened | 232,979 (2,330) | 116,489 (1,165) | 77,660 (777) | 58,245 (582) | 7.17 (0.0717) |
| B7 one-year, unscreened | 235,110 (2,351) | 117,555 (1,176) | 78,370 (784) | 58,777 (588) | 5.20 (0.0520) |
| B6 distance | 631,227 (6,312) | 315,613 (3,156) | 210,409 (2,104) | 157,807 (1,578) | 10.65 (0.1065) |
| B6 cointegration | 3,287,943 (32,879) | 1,643,971 (16,440) | 1,095,981 (10,960) | 821,986 (8,220) | 6.30 (0.0630) |
| B6 copula | 532,139 (5,321) | 266,070 (2,661) | 177,380 (1,774) | 133,035 (1,330) | 10.41 (0.1041) |
| C10a monthly residual | 353,307 (3,533) | 176,654 (1,767) | 117,769 (1,178) | 88,327 (883) | 82.20 (0.8220) |
| C10b monthly plain | 276,524 (2,765) | 138,262 (1,383) | 92,175 (922) | 69,131 (691) | 107.75 (1.0775) |
| C10c weekly residual | 164,295 (1,643) | 82,147 (821) | 54,765 (548) | 41,074 (411) | 33.10 (0.3310) |
| C10d weekly plain | 161,896 (1,619) | 80,948 (809) | 53,965 (540) | 40,474 (405) | 42.50 (0.4250) |
| C10e Nasdaq / S&P 500 | 3,679 (37) | 1,839 (18) | 1,226 (12) | 920 (9) | 1.60 (0.0160) |
| C10f five indices | 24,347 (243) | 12,173 (122) | 8,116 (81) | 6,087 (61) | 0.60 (0.0060) |
| C10f Nasdaq (found here) | 3,439 (34) | 1,719 (17) | 1,146 (11) | 860 (9) | 2.12 (0.0212) |

Single markets, profile B, standard account:

| Rule | Market | Half of the setups from | 95 % from |
|---|---|---|---|
| A1 12 months | EURUSD.Z | 9,183 | 13,330 |
| A1 12 months | GBPUSD.Z | 12,282 | 20,505 |
| A1 12 months | USA100 | 4,389 | 8,222 |
| A1 12 months | USDCAD.Z | 7,439 | 11,582 |
| A1 12 months | USDJPY.Z | 10,753 | 16,143 |
| A1 12 months | XAUUSD | 38,493 | 154,449 |
| A2 Donchian 20/10 | EURUSD.Z | 2,769 | 4,462 |
| A2 Donchian 20/10 | GBPUSD.Z | 3,819 | 5,585 |
| A2 Donchian 20/10 | USA100 | 1,157 | 2,470 |
| A2 Donchian 20/10 | USDCAD.Z | 2,318 | 3,455 |
| A2 Donchian 20/10 | USDJPY.Z | 2,450 | 4,827 |
| A2 Donchian 20/10 | XAUUSD | 10,278 | 36,636 |
| B5 unscreened | AUDUSD.Z/NZDUSD.Z | 23,231 | 49,297 |
| B5 unscreened | EURUSD.Z/AUDUSD.Z | 40,299 | 104,052 |
| B5 unscreened | EURUSD.Z/GBPUSD.Z | 43,996 | 80,410 |
| B5 unscreened | EURUSD.Z/NZDUSD.Z | 44,944 | 69,503 |
| B5 unscreened | FRA40/UK100 | 3,918 | 5,745 |
| B5 unscreened | GBPUSD.Z/AUDUSD.Z | 47,710 | 63,893 |
| B5 unscreened | GBPUSD.Z/NZDUSD.Z | 48,920 | 68,368 |
| B5 unscreened | GER40/FRA40 | 5,040 | 7,088 |
| B5 unscreened | GER40/UK100 | 6,508 | 12,089 |
| B5 unscreened | UKOIL.S/USOIL.S | 108,515 | 163,154 |
| B5 unscreened | USA100/USA30 | 9,856 | 27,464 |
| B5 unscreened | USA100/USA500 | 3,014 | 8,586 |
| B5 unscreened | USA500/USA30 | 4,788 | 7,229 |
| B5 unscreened | XAUUSD/XAGUSD | 30,568 | 67,412 |
| C10f five indices | FRA40 | 337 | 426 |
| C10f five indices | GER40 | 894 | 1,314 |
| C10f five indices | UK100 | 280 | 570 |
| C10f five indices | USA30 | 1,478 | 2,901 |
| C10f five indices | USA500 | 210 | 369 |

### 6. Limits and exposure, whole rules, no volume limits

Highest values over the whole time. Open risk above the profile's value can appear when the equity falls while a position is open; new risk is never allowed above it.

| Rule | Profile | Mean planned risk | Highest open risk | Gross position / equity | Largest single market | Margin | Days over the daily limit | Weeks over the weekly limit | Largest fall reached | Worst setup, R | Worse than -1 R |
|---|---|---|---|---|---|---|---|---|---|---|---|
| A1 12 months | A | 0.25% | 0.50% | 0.2 | 0.1 | 0.0% | 0 | 0 | 0 | -1.0 | 0% |
| A1 12 months | B | 0.50% | 1.00% | 0.3 | 0.2 | 0.1% | 0 | 0 | 1 | -1.0 | 0% |
| A1 12 months | C | 0.75% | 1.50% | 0.5 | 0.3 | 0.1% | 0 | 0 | 1 | -1.0 | 0% |
| A1 12 months | D | 1.00% | 2.00% | 0.6 | 0.4 | 0.2% | 0 | 0 | 1 | -1.0 | 0% |
| A1 6 months | A | 0.25% | 0.50% | 0.2 | 0.1 | 0.0% | 0 | 0 | 1 | -1.0 | 0% |
| A1 6 months | B | 0.50% | 1.00% | 0.3 | 0.2 | 0.1% | 0 | 0 | 1 | -1.0 | 0% |
| A1 6 months | C | 0.75% | 1.50% | 0.5 | 0.3 | 0.1% | 0 | 0 | 1 | -1.0 | 0% |
| A1 6 months | D | 1.00% | 2.00% | 0.6 | 0.4 | 0.2% | 0 | 0 | 1 | -1.0 | 0% |
| A1 3 months | A | 0.25% | 0.50% | 0.2 | 0.1 | 0.0% | 0 | 0 | 0 | -1.0 | 0% |
| A1 3 months | B | 0.50% | 1.00% | 0.3 | 0.2 | 0.1% | 0 | 0 | 1 | -1.0 | 0% |
| A1 3 months | C | 0.75% | 1.50% | 0.5 | 0.3 | 0.1% | 0 | 0 | 1 | -1.0 | 0% |
| A1 3 months | D | 1.00% | 2.00% | 0.6 | 0.4 | 0.1% | 0 | 0 | 1 | -1.0 | 0% |
| A1 1 month | A | 0.25% | 0.50% | 0.2 | 0.1 | 0.0% | 0 | 0 | 0 | -1.0 | 0% |
| A1 1 month | B | 0.50% | 1.00% | 0.3 | 0.2 | 0.1% | 0 | 0 | 0 | -1.0 | 0% |
| A1 1 month | C | 0.75% | 1.50% | 0.5 | 0.3 | 0.1% | 0 | 0 | 0 | -1.0 | 0% |
| A1 1 month | D | 1.00% | 2.00% | 0.6 | 0.4 | 0.2% | 0 | 0 | 0 | -1.0 | 0% |
| A2 SMA 20/100 | A | 0.25% | 0.50% | 0.5 | 0.3 | 0.1% | 0 | 0 | 1 | -1.3 | 21% |
| A2 SMA 20/100 | B | 0.50% | 1.00% | 1.0 | 0.6 | 0.3% | 0 | 0 | 1 | -1.3 | 25% |
| A2 SMA 20/100 | C | 0.75% | 1.50% | 1.6 | 0.8 | 0.4% | 0 | 0 | 1 | -1.3 | 27% |
| A2 SMA 20/100 | D | 1.00% | 2.00% | 2.1 | 1.1 | 0.5% | 0 | 0 | 1 | -1.3 | 31% |
| A2 SMA 50/200 | A | 0.25% | 0.50% | 0.5 | 0.3 | 0.1% | 1 | 0 | 1 | -1.8 | 25% |
| A2 SMA 50/200 | B | 0.50% | 1.00% | 1.1 | 0.6 | 0.3% | 1 | 0 | 1 | -1.8 | 25% |
| A2 SMA 50/200 | C | 0.75% | 1.50% | 1.6 | 0.9 | 0.4% | 0 | 0 | 1 | -1.3 | 29% |
| A2 SMA 50/200 | D | 1.00% | 2.00% | 2.2 | 1.2 | 0.5% | 0 | 0 | 1 | -1.3 | 29% |
| A2 Donchian 20/10 | A | 0.25% | 0.50% | 0.4 | 0.2 | 0.1% | 0 | 0 | 1 | -1.1 | 4% |
| A2 Donchian 20/10 | B | 0.50% | 1.00% | 0.8 | 0.5 | 0.2% | 0 | 0 | 1 | -1.1 | 4% |
| A2 Donchian 20/10 | C | 0.75% | 1.50% | 1.3 | 0.7 | 0.3% | 0 | 0 | 1 | -1.1 | 5% |
| A2 Donchian 20/10 | D | 1.00% | 2.00% | 1.7 | 0.9 | 0.4% | 0 | 0 | 1 | -1.1 | 5% |
| A2 Donchian 55/20 | A | 0.25% | 0.50% | 0.5 | 0.3 | 0.1% | 0 | 0 | 1 | -1.2 | 12% |
| A2 Donchian 55/20 | B | 0.50% | 1.00% | 1.0 | 0.6 | 0.3% | 0 | 0 | 1 | -1.1 | 5% |
| A2 Donchian 55/20 | C | 0.75% | 1.50% | 1.4 | 0.8 | 0.4% | 0 | 0 | 1 | -1.1 | 7% |
| A2 Donchian 55/20 | D | 1.00% | 2.00% | 1.8 | 1.0 | 0.5% | 0 | 0 | 1 | -1.0 | 0% |
| A3 1 month | A | 0.25% | 0.50% | 0.2 | 0.0 | 0.0% | 0 | 0 | 1 | -1.1 | 1% |
| A3 1 month | B | 0.50% | 0.50% | 0.3 | 0.1 | 0.1% | 0 | 0 | 1 | -1.1 | 2% |
| A3 1 month | C | 0.75% | 0.75% | 0.5 | 0.1 | 0.1% | 0 | 0 | 1 | -1.1 | 2% |
| A3 1 month | D | 1.00% | 1.00% | 0.7 | 0.1 | 0.2% | 0 | 0 | 1 | -1.1 | 2% |
| A3 3 months | A | 0.25% | 0.50% | 0.2 | 0.0 | 0.0% | 0 | 0 | 0 | -1.4 | 1% |
| A3 3 months | B | 0.50% | 1.00% | 0.3 | 0.1 | 0.1% | 0 | 0 | 1 | -1.4 | 1% |
| A3 3 months | C | 0.75% | 0.75% | 0.5 | 0.1 | 0.1% | 0 | 0 | 1 | -1.4 | 2% |
| A3 3 months | D | 1.00% | 1.00% | 0.7 | 0.1 | 0.2% | 0 | 0 | 1 | -1.4 | 2% |
| A3 6 months | A | 0.25% | 0.50% | 0.2 | 0.0 | 0.1% | 0 | 0 | 0 | -1.0 | 0% |
| A3 6 months | B | 0.50% | 1.00% | 0.4 | 0.1 | 0.1% | 0 | 0 | 0 | -1.0 | 0% |
| A3 6 months | C | 0.75% | 1.50% | 0.7 | 0.1 | 0.2% | 0 | 0 | 1 | -1.0 | 0% |
| A3 6 months | D | 1.00% | 2.00% | 0.9 | 0.1 | 0.2% | 0 | 0 | 1 | -1.0 | 0% |
| A3 9 months | A | 0.25% | 0.50% | 0.2 | 0.0 | 0.0% | 0 | 0 | 0 | -1.0 | 0% |
| A3 9 months | B | 0.50% | 1.00% | 0.3 | 0.1 | 0.1% | 0 | 0 | 0 | -1.0 | 0% |
| A3 9 months | C | 0.75% | 1.50% | 0.5 | 0.1 | 0.1% | 0 | 0 | 0 | -1.0 | 0% |
| A3 9 months | D | 1.00% | 2.00% | 0.7 | 0.1 | 0.2% | 0 | 0 | 0 | -1.0 | 0% |
| A3 12 months | A | 0.25% | 0.50% | 0.2 | 0.0 | 0.0% | 0 | 0 | 0 | -0.9 | 0% |
| A3 12 months | B | 0.50% | 1.00% | 0.3 | 0.1 | 0.1% | 0 | 0 | 0 | -0.9 | 0% |
| A3 12 months | C | 0.75% | 1.50% | 0.5 | 0.1 | 0.1% | 0 | 0 | 0 | -0.9 | 0% |
| A3 12 months | D | 1.00% | 2.00% | 0.6 | 0.1 | 0.2% | 0 | 0 | 0 | -0.9 | 0% |
| B5 published | A | 0.25% | 0.50% | 0.1 | 0.1 | 0.2% | 0 | 0 | 0 | -1.2 | 10% |
| B5 published | B | 0.50% | 1.00% | 0.3 | 0.2 | 0.3% | 0 | 0 | 0 | -1.2 | 10% |
| B5 published | C | 0.75% | 1.50% | 0.4 | 0.3 | 0.5% | 0 | 0 | 0 | -1.2 | 10% |
| B5 published | D | 1.00% | 2.00% | 0.6 | 0.4 | 0.6% | 0 | 0 | 0 | -1.2 | 10% |
| B5 unscreened | A | 0.25% | 0.50% | 0.1 | 0.1 | 0.2% | 1 | 0 | 1 | -1.6 | 10% |
| B5 unscreened | B | 0.50% | 1.00% | 0.3 | 0.2 | 0.3% | 1 | 0 | 1 | -1.6 | 9% |
| B5 unscreened | C | 0.75% | 1.50% | 0.4 | 0.3 | 0.5% | 1 | 0 | 1 | -1.5 | 8% |
| B5 unscreened | D | 1.00% | 2.00% | 0.6 | 0.5 | 0.6% | 1 | 0 | 1 | -1.5 | 8% |
| B7 fitted | A | 0.25% | 0.50% | 0.1 | 0.1 | 0.1% | 0 | 0 | 0 | -1.3 | 8% |
| B7 fitted | B | 0.50% | 1.00% | 0.3 | 0.3 | 0.3% | 0 | 0 | 0 | -1.3 | 8% |
| B7 fitted | C | 0.75% | 1.50% | 0.4 | 0.4 | 0.4% | 0 | 0 | 0 | -1.3 | 8% |
| B7 fitted | D | 1.00% | 2.00% | 0.6 | 0.5 | 0.6% | 0 | 0 | 0 | -1.3 | 8% |
| B7 one-year | A | 0.25% | 0.50% | 0.1 | 0.1 | 0.2% | 0 | 0 | 0 | -1.3 | 10% |
| B7 one-year | B | 0.50% | 1.00% | 0.3 | 0.2 | 0.3% | 0 | 0 | 0 | -1.3 | 10% |
| B7 one-year | C | 0.75% | 1.50% | 0.4 | 0.3 | 0.5% | 0 | 0 | 0 | -1.3 | 10% |
| B7 one-year | D | 1.00% | 2.00% | 0.6 | 0.5 | 0.6% | 0 | 0 | 0 | -1.3 | 10% |
| B7 fitted, unscreened | A | 0.25% | 0.50% | 0.1 | 0.1 | 0.2% | 0 | 0 | 1 | -1.5 | 4% |
| B7 fitted, unscreened | B | 0.50% | 1.00% | 0.3 | 0.2 | 0.3% | 0 | 0 | 1 | -1.5 | 4% |
| B7 fitted, unscreened | C | 0.75% | 1.50% | 0.4 | 0.3 | 0.5% | 0 | 0 | 1 | -1.5 | 4% |
| B7 fitted, unscreened | D | 1.00% | 2.00% | 0.6 | 0.5 | 0.6% | 0 | 0 | 1 | -1.5 | 4% |
| B7 one-year, unscreened | A | 0.25% | 0.50% | 0.1 | 0.1 | 0.2% | 0 | 0 | 0 | -1.5 | 11% |
| B7 one-year, unscreened | B | 0.50% | 1.00% | 0.3 | 0.2 | 0.3% | 0 | 0 | 1 | -1.5 | 11% |
| B7 one-year, unscreened | C | 0.75% | 1.50% | 0.4 | 0.3 | 0.5% | 0 | 0 | 1 | -1.5 | 11% |
| B7 one-year, unscreened | D | 1.00% | 2.00% | 0.6 | 0.4 | 0.6% | 0 | 0 | 1 | -1.5 | 11% |
| B6 distance | A | 0.18% | 0.50% | 0.2 | 0.1 | 0.3% | 0 | 0 | 0 | -2.0 | 5% |
| B6 distance | B | 0.36% | 1.00% | 0.4 | 0.2 | 0.6% | 0 | 0 | 0 | -2.0 | 5% |
| B6 distance | C | 0.54% | 1.50% | 0.5 | 0.3 | 0.9% | 0 | 0 | 0 | -2.0 | 5% |
| B6 distance | D | 0.71% | 2.00% | 0.7 | 0.4 | 1.2% | 0 | 0 | 0 | -2.0 | 5% |
| B6 cointegration | A | 0.22% | 0.50% | 0.2 | 0.1 | 0.3% | 0 | 0 | 0 | -4.1 | 5% |
| B6 cointegration | B | 0.43% | 1.00% | 0.3 | 0.2 | 0.5% | 0 | 0 | 0 | -4.1 | 5% |
| B6 cointegration | C | 0.65% | 1.50% | 0.5 | 0.3 | 0.8% | 0 | 0 | 0 | -4.1 | 5% |
| B6 cointegration | D | 0.86% | 2.00% | 0.7 | 0.4 | 1.0% | 0 | 0 | 0 | -4.1 | 5% |
| B6 copula | A | 0.16% | 0.50% | 0.2 | 0.1 | 0.3% | 0 | 0 | 0 | -3.1 | 7% |
| B6 copula | B | 0.31% | 1.00% | 0.4 | 0.2 | 0.5% | 0 | 0 | 1 | -3.1 | 7% |
| B6 copula | C | 0.46% | 1.50% | 0.6 | 0.2 | 0.7% | 0 | 0 | 1 | -3.1 | 8% |
| B6 copula | D | 0.61% | 2.00% | 0.8 | 0.3 | 1.0% | 0 | 0 | 1 | -3.1 | 8% |
| C10a monthly residual | A | 0.25% | 0.50% | 0.2 | 0.0 | 0.1% | 0 | 0 | 0 | -1.0 | 0% |
| C10a monthly residual | B | 0.50% | 1.00% | 0.4 | 0.1 | 0.1% | 0 | 0 | 0 | -1.0 | 0% |
| C10a monthly residual | C | 0.75% | 1.50% | 0.6 | 0.1 | 0.2% | 0 | 0 | 0 | -1.0 | 0% |
| C10a monthly residual | D | 1.00% | 2.00% | 0.8 | 0.1 | 0.2% | 0 | 0 | 0 | -1.0 | 0% |
| C10b monthly plain | A | 0.25% | 0.50% | 0.2 | 0.0 | 0.0% | 0 | 0 | 0 | -0.7 | 0% |
| C10b monthly plain | B | 0.50% | 1.00% | 0.3 | 0.1 | 0.1% | 0 | 0 | 0 | -0.7 | 0% |
| C10b monthly plain | C | 0.75% | 1.50% | 0.5 | 0.1 | 0.1% | 0 | 0 | 0 | -0.7 | 0% |
| C10b monthly plain | D | 1.00% | 2.00% | 0.7 | 0.1 | 0.2% | 0 | 0 | 0 | -0.7 | 0% |
| C10c weekly residual | A | 0.25% | 0.25% | 0.5 | 0.1 | 0.1% | 0 | 0 | 1 | -4.0 | 3% |
| C10c weekly residual | B | 0.50% | 0.50% | 0.9 | 0.2 | 0.2% | 0 | 0 | 1 | -4.0 | 5% |
| C10c weekly residual | C | 0.75% | 0.75% | 1.4 | 0.2 | 0.3% | 0 | 0 | 1 | -4.0 | 6% |
| C10c weekly residual | D | 1.00% | 1.00% | 1.8 | 0.3 | 0.5% | 0 | 0 | 1 | -4.0 | 6% |
| C10d weekly plain | A | 0.25% | 0.25% | 0.4 | 0.1 | 0.1% | 0 | 0 | 1 | -3.5 | 2% |
| C10d weekly plain | B | 0.50% | 0.50% | 0.7 | 0.1 | 0.2% | 0 | 0 | 1 | -3.4 | 1% |
| C10d weekly plain | C | 0.75% | 0.75% | 1.1 | 0.2 | 0.3% | 0 | 0 | 1 | -3.4 | 2% |
| C10d weekly plain | D | 1.00% | 1.00% | 1.4 | 0.2 | 0.4% | 0 | 0 | 1 | -3.4 | 3% |
| C10e Nasdaq / S&P 500 | A | 0.25% | 0.25% | 0.3 | 0.2 | 0.1% | 0 | 0 | 0 | -1.8 | 1% |
| C10e Nasdaq / S&P 500 | B | 0.50% | 0.50% | 0.7 | 0.4 | 0.2% | 0 | 0 | 1 | -1.8 | 1% |
| C10e Nasdaq / S&P 500 | C | 0.75% | 0.75% | 1.0 | 0.6 | 0.3% | 0 | 0 | 1 | -1.8 | 1% |
| C10e Nasdaq / S&P 500 | D | 1.00% | 1.00% | 1.4 | 0.8 | 0.3% | 0 | 0 | 1 | -1.8 | 1% |
| C10f five indices | A | 0.25% | 0.50% | 0.7 | 0.3 | 0.2% | 2 | 0 | 0 | -3.7 | 3% |
| C10f five indices | B | 0.50% | 1.00% | 1.3 | 0.6 | 0.3% | 2 | 0 | 0 | -3.7 | 3% |
| C10f five indices | C | 0.75% | 1.50% | 2.0 | 0.8 | 0.5% | 2 | 0 | 0 | -3.7 | 3% |
| C10f five indices | D | 1.00% | 2.00% | 2.7 | 1.1 | 0.7% | 2 | 1 | 0 | -3.7 | 3% |
| C10f Nasdaq (found here) | A | 0.25% | 0.25% | 0.1 | 0.1 | 0.0% | 0 | 0 | 0 | -2.1 | 3% |
| C10f Nasdaq (found here) | B | 0.50% | 0.50% | 0.2 | 0.2 | 0.1% | 0 | 0 | 0 | -2.1 | 3% |
| C10f Nasdaq (found here) | C | 0.75% | 0.75% | 0.3 | 0.3 | 0.1% | 0 | 0 | 0 | -2.1 | 3% |
| C10f Nasdaq (found here) | D | 1.00% | 1.00% | 0.4 | 0.4 | 0.1% | 0 | 0 | 0 | -2.1 | 3% |

### 7. Higher costs, profile B, no volume limits

Result over the whole time.

| Rule | Base | spread x1.5 | spread x2, slippage 0.5 | spread x3, slippage 1 | swap x1.5 | commission 7 USD |
|---|---|---|---|---|---|---|
| A1 12 months | -3.7% | -3.9% | -4.0% | -4.4% | -4.3% | -3.8% |
| A1 6 months | -3.6% | -3.8% | -3.6% | -4.1% | -3.9% | -3.8% |
| A1 3 months | -4.4% | -4.6% | -4.3% | -4.7% | -4.7% | -4.5% |
| A1 1 month | +0.1% | -0.2% | -0.6% | -1.2% | -1.0% | -0.1% |
| A2 SMA 20/100 | -6.2% | -6.2% | -6.3% | -6.4% | -6.4% | -6.2% |
| A2 SMA 50/200 | -0.9% | -1.0% | -1.1% | -1.2% | -2.5% | -1.0% |
| A2 Donchian 20/10 | -3.4% | -3.4% | -3.5% | -3.6% | -3.6% | -3.4% |
| A2 Donchian 55/20 | -2.7% | -2.8% | -2.8% | -2.5% | -2.8% | -2.8% |
| A3 1 month | -5.8% | -5.5% | -5.9% | -6.0% | -5.8% | -5.8% |
| A3 3 months | -5.9% | -5.5% | -5.8% | -5.9% | -6.0% | -6.0% |
| A3 6 months | -4.8% | -5.5% | -5.5% | -5.6% | -5.5% | -4.9% |
| A3 9 months | -3.5% | -3.9% | -4.3% | -5.0% | -4.8% | -3.6% |
| A3 12 months | -2.0% | -2.4% | -2.7% | -3.3% | -3.3% | -2.2% |
| B5 published | -2.0% | -2.0% | -2.1% | -2.2% | -2.7% | -2.0% |
| B5 unscreened | -6.8% | -7.0% | -5.9% | -6.2% | -5.9% | -6.9% |
| B7 fitted | -0.6% | -0.7% | -0.8% | -1.0% | -0.9% | -0.7% |
| B7 one-year | -2.8% | -2.8% | -2.9% | -3.0% | -3.4% | -2.8% |
| B7 fitted, unscreened | -5.1% | -5.4% | -5.5% | -5.8% | -5.5% | -5.2% |
| B7 one-year, unscreened | -5.8% | -6.0% | -6.2% | -6.3% | -6.2% | -5.9% |
| B6 distance | -2.2% | -2.4% | -2.6% | -3.0% | -5.9% | -2.3% |
| B6 cointegration | -3.8% | -3.9% | -4.0% | -4.2% | -4.9% | -3.8% |
| B6 copula | -5.7% | -5.2% | -5.6% | -5.7% | -5.8% | -5.8% |
| C10a monthly residual | -2.2% | -2.9% | -3.6% | -4.9% | -3.5% | -2.4% |
| C10b monthly plain | -1.8% | -2.4% | -2.9% | -4.0% | -2.9% | -1.9% |
| C10c weekly residual | -5.5% | -5.6% | -6.1% | -5.7% | -5.7% | -5.4% |
| C10d weekly plain | -5.9% | -5.9% | -6.5% | -6.8% | -6.0% | -5.9% |
| C10e Nasdaq / S&P 500 | -5.6% | -5.7% | -5.6% | -5.7% | -5.4% | -5.6% |
| C10f five indices | +13.7% | +12.6% | +11.5% | +9.4% | +13.0% | +13.7% |
| C10f Nasdaq (found here) | +15.3% | +15.1% | +14.9% | +14.4% | +15.0% | +15.3% |

### 8. Ways to reduce risk after losses, no volume limits

Each alone, compared with the plain profile. Result (largest fall).

**Profile A**

| Rule | Plain | no account limits | half risk after 3 losses | risk falls with the drawdown | pause after 3 losses | assumed review after 3 months |
|---|---|---|---|---|---|---|
| A1 12 months | -1.9% (4%) | -2.7% (5%) | -1.9% (3%) | -2.3% (3%) | -2.1% (4%) | -1.9% (4%) |
| A1 6 months | -2.9% (4%) | -4.6% (8%) | -2.8% (4%) | -2.6% (4%) | -2.7% (4%) | -2.2% (4%) |
| A1 3 months | -1.5% (3%) | -3.2% (5%) | -1.5% (3%) | -2.7% (4%) | -0.9% (3%) | -1.5% (3%) |
| A1 1 month | +0.1% (1%) | -4.8% (7%) | -0.5% (2%) | -0.3% (1%) | +0.1% (1%) | +0.1% (1%) |
| A2 SMA 20/100 | -3.9% (4%) | -3.2% (12%) | -3.3% (4%) | -1.3% (4%) | -2.7% (4%) | -0.3% (4%) |
| A2 SMA 50/200 | -0.4% (4%) | -7.7% (11%) | +0.4% (4%) | -3.8% (5%) | +0.0% (4%) | -5.6% (4%) |
| A2 Donchian 20/10 | -2.7% (4%) | -14.8% (19%) | -2.5% (4%) | -2.6% (4%) | -2.5% (4%) | -10.4% (4%) |
| A2 Donchian 55/20 | -2.2% (4%) | -9.2% (13%) | -2.6% (4%) | -2.3% (4%) | -2.2% (4%) | -3.3% (4%) |
| A3 1 month | -3.9% (4%) | -4.2% (5%) | -3.4% (4%) | -2.9% (3%) | -3.8% (4%) | -4.3% (4%) |
| A3 3 months | -2.9% (3%) | -2.9% (3%) | -2.6% (3%) | -2.3% (3%) | -2.8% (3%) | -2.9% (3%) |
| A3 6 months | -2.4% (3%) | -2.4% (3%) | -2.0% (3%) | -1.9% (2%) | -1.7% (2%) | -2.4% (3%) |
| A3 9 months | -1.8% (2%) | -1.8% (2%) | -1.4% (2%) | -1.6% (2%) | -1.5% (2%) | -1.8% (2%) |
| A3 12 months | -1.0% (2%) | -1.0% (2%) | -1.0% (2%) | -0.9% (2%) | -1.0% (2%) | -1.0% (2%) |
| B5 published | -1.0% (1%) | -1.0% (1%) | -1.0% (1%) | -1.0% (1%) | -1.0% (1%) | -1.0% (1%) |
| B5 unscreened | -3.5% (4%) | -9.1% (10%) | -3.9% (4%) | -3.3% (4%) | -3.1% (4%) | -3.5% (4%) |
| B7 fitted | -0.3% (1%) | -0.8% (1%) | -0.6% (1%) | -0.3% (1%) | -0.3% (1%) | -0.3% (1%) |
| B7 one-year | -1.4% (1%) | -1.4% (1%) | -1.5% (2%) | -1.3% (1%) | -1.4% (1%) | -1.4% (1%) |
| B7 fitted, unscreened | -3.9% (4%) | -8.6% (9%) | -3.8% (4%) | -3.5% (4%) | -3.6% (4%) | -4.0% (4%) |
| B7 one-year, unscreened | -3.3% (4%) | -9.0% (9%) | -2.7% (3%) | -2.6% (3%) | -3.2% (3%) | -3.3% (4%) |
| B6 distance | -1.1% (2%) | -6.9% (10%) | -1.4% (2%) | -0.8% (2%) | -1.0% (2%) | -1.1% (2%) |
| B6 cointegration | -1.9% (2%) | -3.7% (4%) | -2.0% (2%) | -1.8% (2%) | -1.9% (2%) | -1.9% (2%) |
| B6 copula | -2.9% (3%) | -28.5% (29%) | -2.9% (3%) | -3.2% (3%) | -2.7% (3%) | -2.9% (3%) |
| C10a monthly residual | -1.1% (1%) | -1.1% (1%) | -0.9% (1%) | -1.0% (1%) | -0.8% (1%) | -1.1% (1%) |
| C10b monthly plain | -0.9% (1%) | -0.9% (1%) | -0.6% (1%) | -0.8% (1%) | -0.9% (1%) | -0.9% (1%) |
| C10c weekly residual | -3.8% (4%) | -10.2% (10%) | -3.8% (4%) | -3.8% (4%) | -3.7% (4%) | -9.4% (4%) |
| C10d weekly plain | -4.5% (5%) | -7.4% (8%) | -4.5% (5%) | -3.9% (4%) | -4.4% (4%) | -7.9% (5%) |
| C10e Nasdaq / S&P 500 | -2.8% (3%) | -2.8% (3%) | -2.3% (2%) | -2.2% (2%) | -3.0% (3%) | -2.8% (3%) |
| C10f five indices | +6.7% (2%) | +6.6% (2%) | +6.8% (2%) | +5.6% (2%) | +6.1% (2%) | +6.7% (2%) |
| C10f Nasdaq (found here) | +7.4% (1%) | +7.4% (1%) | +6.8% (1%) | +6.9% (1%) | +6.9% (1%) | +7.4% (1%) |

**Profile B**

| Rule | Plain | no account limits | half risk after 3 losses | risk falls with the drawdown | pause after 3 losses | assumed review after 3 months |
|---|---|---|---|---|---|---|
| A1 12 months | -3.7% (6%) | -5.5% (9%) | -4.6% (6%) | -3.9% (6%) | -4.5% (6%) | -3.8% (6%) |
| A1 6 months | -3.6% (6%) | -9.1% (15%) | -4.2% (6%) | -4.7% (6%) | -3.9% (7%) | -3.6% (6%) |
| A1 3 months | -4.4% (6%) | -6.5% (10%) | -4.7% (6%) | -4.4% (6%) | -1.9% (6%) | -4.3% (6%) |
| A1 1 month | +0.1% (3%) | -9.5% (13%) | -1.0% (4%) | -1.2% (3%) | +0.1% (3%) | +0.1% (3%) |
| A2 SMA 20/100 | -6.2% (7%) | -6.7% (22%) | -6.4% (7%) | -5.9% (6%) | -6.6% (7%) | +1.4% (7%) |
| A2 SMA 50/200 | -0.9% (8%) | -15.1% (21%) | +0.7% (8%) | -6.4% (8%) | -0.0% (8%) | -2.3% (8%) |
| A2 Donchian 20/10 | -3.4% (6%) | -27.9% (35%) | -3.2% (6%) | -3.0% (6%) | -3.5% (7%) | -13.8% (6%) |
| A2 Donchian 55/20 | -2.7% (6%) | -18.1% (25%) | -2.6% (6%) | -2.8% (6%) | -2.7% (6%) | -7.3% (6%) |
| A3 1 month | -5.8% (6%) | -8.2% (9%) | -5.8% (6%) | -5.1% (6%) | -6.0% (6%) | -8.1% (6%) |
| A3 3 months | -5.9% (6%) | -5.8% (7%) | -5.8% (6%) | -4.2% (5%) | -5.9% (6%) | -5.5% (6%) |
| A3 6 months | -4.8% (6%) | -4.8% (6%) | -4.0% (5%) | -3.5% (4%) | -3.5% (5%) | -4.8% (6%) |
| A3 9 months | -3.5% (4%) | -3.5% (4%) | -2.9% (3%) | -3.0% (3%) | -3.0% (4%) | -3.5% (4%) |
| A3 12 months | -2.0% (4%) | -2.0% (4%) | -2.1% (4%) | -1.6% (3%) | -2.0% (4%) | -2.0% (4%) |
| B5 published | -2.0% (2%) | -2.0% (2%) | -2.1% (2%) | -1.9% (2%) | -2.0% (2%) | -2.0% (2%) |
| B5 unscreened | -6.8% (7%) | -17.4% (19%) | -5.9% (6%) | -5.8% (6%) | -6.2% (6%) | -7.6% (7%) |
| B7 fitted | -0.6% (2%) | -1.6% (2%) | -1.2% (1%) | -0.9% (2%) | -0.6% (2%) | -0.6% (2%) |
| B7 one-year | -2.8% (3%) | -2.9% (3%) | -2.9% (3%) | -2.5% (3%) | -2.8% (3%) | -2.8% (3%) |
| B7 fitted, unscreened | -5.1% (6%) | -16.5% (18%) | -5.1% (6%) | -5.1% (6%) | -5.0% (6%) | -7.3% (6%) |
| B7 one-year, unscreened | -5.8% (6%) | -17.2% (18%) | -5.3% (6%) | -5.3% (6%) | -6.1% (6%) | -5.6% (6%) |
| B6 distance | -2.2% (5%) | -13.6% (19%) | -2.9% (5%) | -2.0% (5%) | -2.1% (4%) | -2.2% (5%) |
| B6 cointegration | -3.8% (4%) | -7.4% (8%) | -3.9% (4%) | -3.4% (4%) | -3.8% (4%) | -3.8% (4%) |
| B6 copula | -5.7% (6%) | -49.3% (50%) | -5.0% (6%) | -5.8% (7%) | -5.4% (6%) | -5.7% (6%) |
| C10a monthly residual | -2.2% (3%) | -2.2% (3%) | -1.8% (2%) | -2.0% (2%) | -1.6% (2%) | -2.2% (3%) |
| C10b monthly plain | -1.8% (3%) | -1.8% (3%) | -1.3% (2%) | -1.5% (2%) | -1.7% (3%) | -1.8% (3%) |
| C10c weekly residual | -5.5% (6%) | -19.4% (20%) | -5.1% (6%) | -5.6% (6%) | -5.7% (6%) | -17.0% (6%) |
| C10d weekly plain | -5.9% (6%) | -14.3% (15%) | -5.9% (6%) | -5.8% (6%) | -5.9% (6%) | -14.6% (6%) |
| C10e Nasdaq / S&P 500 | -5.6% (6%) | -5.6% (6%) | -4.6% (5%) | -4.1% (4%) | -5.6% (6%) | -5.6% (6%) |
| C10f five indices | +13.7% (4%) | +13.4% (4%) | +14.0% (3%) | +10.8% (3%) | +12.4% (4%) | +13.7% (4%) |
| C10f Nasdaq (found here) | +15.3% (2%) | +15.3% (2%) | +14.1% (2%) | +13.9% (2%) | +14.3% (2%) | +15.3% (2%) |

**Profile C**

| Rule | Plain | no account limits | half risk after 3 losses | risk falls with the drawdown | pause after 3 losses | assumed review after 3 months |
|---|---|---|---|---|---|---|
| A1 12 months | -5.5% (9%) | -8.4% (13%) | -5.6% (8%) | -5.6% (8%) | -5.5% (9%) | -5.7% (9%) |
| A1 6 months | -4.9% (8%) | -13.5% (21%) | -4.9% (8%) | -6.3% (8%) | -4.7% (8%) | -5.9% (8%) |
| A1 3 months | -5.9% (8%) | -9.8% (15%) | -5.6% (8%) | -6.1% (8%) | -5.8% (8%) | -4.9% (8%) |
| A1 1 month | +0.0% (4%) | -14.1% (19%) | -1.5% (5%) | -2.0% (5%) | +0.1% (4%) | +0.0% (4%) |
| A2 SMA 20/100 | -8.5% (9%) | -10.6% (31%) | -9.2% (9%) | -8.4% (9%) | -9.1% (9%) | +3.9% (9%) |
| A2 SMA 50/200 | -4.9% (8%) | -22.0% (30%) | +0.9% (11%) | -8.0% (10%) | -0.2% (11%) | -25.3% (10%) |
| A2 Donchian 20/10 | -2.6% (8%) | -39.5% (48%) | -4.0% (9%) | -3.5% (8%) | -3.8% (8%) | -25.0% (9%) |
| A2 Donchian 55/20 | -3.4% (9%) | -26.5% (35%) | -2.8% (8%) | -2.3% (8%) | -3.4% (9%) | -15.2% (9%) |
| A3 1 month | -7.7% (8%) | -12.1% (13%) | -7.6% (8%) | -7.2% (8%) | -7.6% (8%) | -12.2% (8%) |
| A3 3 months | -7.8% (8%) | -8.6% (10%) | -7.8% (8%) | -6.0% (7%) | -7.9% (8%) | -8.9% (8%) |
| A3 6 months | -7.2% (8%) | -7.1% (9%) | -6.0% (8%) | -5.1% (6%) | -5.2% (7%) | -7.1% (8%) |
| A3 9 months | -5.2% (6%) | -5.2% (6%) | -4.3% (5%) | -4.4% (5%) | -4.4% (5%) | -5.2% (6%) |
| A3 12 months | -3.1% (5%) | -3.1% (5%) | -3.1% (5%) | -2.3% (4%) | -3.0% (6%) | -3.1% (5%) |
| B5 published | -3.0% (3%) | -3.1% (3%) | -3.1% (4%) | -2.9% (3%) | -3.0% (3%) | -3.0% (3%) |
| B5 unscreened | -8.3% (9%) | -25.0% (27%) | -7.9% (8%) | -7.9% (8%) | -8.4% (9%) | -10.1% (9%) |
| B7 fitted | -1.0% (3%) | -2.4% (3%) | -1.8% (2%) | -1.4% (2%) | -1.0% (3%) | -1.0% (3%) |
| B7 one-year | -4.1% (4%) | -4.3% (4%) | -4.4% (4%) | -3.7% (4%) | -4.1% (4%) | -4.1% (4%) |
| B7 fitted, unscreened | -7.2% (8%) | -23.9% (26%) | -6.9% (8%) | -7.0% (8%) | -7.0% (8%) | -11.3% (8%) |
| B7 one-year, unscreened | -8.3% (9%) | -24.8% (26%) | -7.6% (8%) | -7.7% (8%) | -8.2% (9%) | -9.0% (9%) |
| B6 distance | -3.4% (7%) | -19.9% (27%) | -4.3% (7%) | -2.9% (7%) | -3.1% (6%) | -3.4% (7%) |
| B6 cointegration | -5.7% (6%) | -10.9% (12%) | -5.8% (6%) | -5.2% (6%) | -5.7% (6%) | -5.7% (6%) |
| B6 copula | -7.4% (8%) | -64.4% (65%) | -7.3% (9%) | -7.6% (8%) | -8.0% (9%) | -8.5% (8%) |
| C10a monthly residual | -3.3% (4%) | -3.3% (4%) | -2.7% (3%) | -2.9% (3%) | -2.5% (3%) | -3.3% (4%) |
| C10b monthly plain | -2.7% (4%) | -2.7% (4%) | -1.9% (3%) | -2.2% (4%) | -2.5% (4%) | -2.7% (4%) |
| C10c weekly residual | -6.6% (8%) | -27.8% (28%) | -7.1% (8%) | -7.2% (8%) | -6.6% (8%) | -28.3% (10%) |
| C10d weekly plain | -7.8% (8%) | -20.8% (21%) | -8.1% (8%) | -7.8% (8%) | -7.9% (8%) | -18.8% (8%) |
| C10e Nasdaq / S&P 500 | -7.7% (8%) | -8.3% (9%) | -6.8% (7%) | -5.8% (6%) | -6.7% (8%) | -7.7% (8%) |
| C10f five indices | +21.0% (5%) | +20.6% (5%) | +21.5% (5%) | +16.0% (5%) | +19.0% (6%) | +21.0% (5%) |
| C10f Nasdaq (found here) | +23.7% (3%) | +23.7% (3%) | +21.8% (3%) | +21.3% (3%) | +22.0% (3%) | +23.7% (3%) |

**Profile D**

| Rule | Plain | no account limits | half risk after 3 losses | risk falls with the drawdown | pause after 3 losses | assumed review after 3 months |
|---|---|---|---|---|---|---|
| A1 12 months | -6.0% (10%) | -11.3% (18%) | -7.4% (11%) | -6.9% (10%) | -7.3% (11%) | -7.1% (10%) |
| A1 6 months | -6.5% (11%) | -17.8% (27%) | -6.6% (11%) | -7.9% (10%) | -5.3% (10%) | -7.9% (11%) |
| A1 3 months | -6.8% (10%) | -13.1% (19%) | -7.5% (11%) | -7.8% (11%) | -6.7% (10%) | -6.8% (10%) |
| A1 1 month | -0.0% (6%) | -18.6% (24%) | -2.1% (7%) | -2.6% (6%) | +0.0% (6%) | -0.0% (6%) |
| A2 SMA 20/100 | -9.9% (11%) | -14.8% (38%) | -11.6% (12%) | -10.9% (12%) | -10.6% (11%) | -10.5% (11%) |
| A2 SMA 50/200 | -6.5% (11%) | -28.6% (38%) | +1.2% (15%) | -8.5% (10%) | -0.4% (15%) | -33.0% (14%) |
| A2 Donchian 20/10 | -3.3% (10%) | -49.6% (59%) | -4.4% (10%) | -4.3% (10%) | -5.1% (11%) | -31.6% (11%) |
| A2 Donchian 55/20 | -2.5% (10%) | -34.4% (45%) | -2.8% (10%) | -4.3% (10%) | -2.5% (10%) | -13.9% (11%) |
| A3 1 month | -9.4% (10%) | -15.9% (17%) | -9.8% (10%) | -9.2% (10%) | -9.3% (10%) | -14.9% (10%) |
| A3 3 months | -9.9% (10%) | -11.3% (13%) | -9.6% (10%) | -7.8% (9%) | -9.9% (10%) | -11.2% (10%) |
| A3 6 months | -9.2% (10%) | -9.4% (11%) | -8.0% (10%) | -6.6% (8%) | -6.9% (9%) | -9.0% (10%) |
| A3 9 months | -6.9% (8%) | -6.9% (8%) | -5.7% (7%) | -5.7% (6%) | -5.9% (7%) | -6.9% (8%) |
| A3 12 months | -4.1% (7%) | -4.1% (7%) | -4.2% (7%) | -3.1% (6%) | -4.0% (7%) | -4.1% (7%) |
| B5 published | -3.9% (5%) | -4.1% (4%) | -4.2% (5%) | -3.9% (4%) | -3.9% (5%) | -3.9% (5%) |
| B5 unscreened | -9.7% (10%) | -32.0% (35%) | -9.5% (10%) | -10.1% (10%) | -11.1% (11%) | -13.8% (10%) |
| B7 fitted | -1.3% (3%) | -3.3% (4%) | -2.3% (3%) | -1.9% (3%) | -1.3% (3%) | -1.3% (3%) |
| B7 one-year | -5.5% (6%) | -5.7% (6%) | -5.8% (6%) | -4.9% (5%) | -5.5% (6%) | -5.5% (6%) |
| B7 fitted, unscreened | -9.2% (11%) | -30.6% (33%) | -9.1% (11%) | -8.7% (10%) | -9.3% (11%) | -14.5% (11%) |
| B7 one-year, unscreened | -11.0% (11%) | -31.8% (33%) | -10.1% (11%) | -10.1% (10%) | -10.4% (11%) | -11.9% (11%) |
| B6 distance | -4.5% (9%) | -26.0% (35%) | -5.7% (9%) | -5.3% (10%) | -4.2% (9%) | -4.5% (9%) |
| B6 cointegration | -7.5% (8%) | -14.3% (16%) | -7.7% (8%) | -6.8% (7%) | -7.5% (8%) | -7.5% (8%) |
| B6 copula | -9.7% (11%) | -75.2% (76%) | -9.8% (12%) | -10.2% (11%) | -9.4% (10%) | -10.8% (11%) |
| C10a monthly residual | -4.4% (5%) | -4.4% (5%) | -3.6% (4%) | -3.8% (4%) | -3.3% (4%) | -4.4% (5%) |
| C10b monthly plain | -3.6% (6%) | -3.6% (6%) | -2.6% (4%) | -2.8% (5%) | -3.4% (5%) | -3.6% (6%) |
| C10c weekly residual | -8.7% (11%) | -35.3% (36%) | -9.5% (11%) | -9.1% (10%) | -8.8% (11%) | -32.7% (12%) |
| C10d weekly plain | -9.0% (10%) | -26.8% (28%) | -10.2% (10%) | -10.0% (10%) | -9.9% (10%) | -31.7% (12%) |
| C10e Nasdaq / S&P 500 | -8.4% (10%) | -11.0% (12%) | -9.0% (9%) | -7.5% (8%) | -9.1% (10%) | -10.7% (10%) |
| C10f five indices | +26.5% (7%) | +28.1% (7%) | +29.3% (7%) | +21.2% (6%) | +25.9% (7%) | +26.5% (7%) |
| C10f Nasdaq (found here) | +32.7% (4%) | +32.7% (4%) | +29.9% (4%) | +29.0% (4%) | +30.3% (4%) | +32.7% (4%) |

### 9. Other exits, mean R per setup after costs

One change at a time, same entries, no account limits. \*: the difference to the original exit passes the corrected test over all 247. **Bold**: mean above zero with p below 0.025.

| Rule | Original | target 1 R | target 1.5 R | target 2 R | target 3 R | a quarter closed at +1 R | half closed at +1 R | break-even after +1 R | trailing 1 R | loss limit at -1 R |
|---|---|---|---|---|---|---|---|---|---|---|
| A1 12 months | -0.020 | -0.012 | -0.014 | -0.016 | -0.017 | -0.018 | -0.016 | -0.020 | -0.017 | has a stop |
| A1 6 months | -0.032 | -0.021 | -0.030 | -0.030 | -0.029 | -0.029 | -0.026 | -0.030 | -0.026 | has a stop |
| A1 3 months | -0.021 | -0.004 | -0.016 | -0.018 | -0.019 | -0.017 | -0.012 | -0.019 | -0.016 | has a stop |
| A1 1 month | -0.032 | -0.018 | -0.025 | -0.029 | -0.030 | -0.028 | -0.025 | -0.032 | -0.028 | has a stop |
| A2 SMA 20/100 | -0.073 | -0.003 | -0.021 | -0.048 | -0.076 | -0.056 | -0.038 | -0.121 | -0.100 | has a stop |
| A2 SMA 50/200 | -0.417 | -0.067 | -0.152 | -0.228 | -0.355 | -0.330 | -0.242 | -0.224 | -0.097 | has a stop |
| A2 Donchian 20/10 | -0.136 | +0.007 | -0.006 | -0.024 | -0.055 | -0.100 | -0.065 | -0.101 | +0.002 | has a stop |
| A2 Donchian 55/20 | -0.157 | -0.039 | -0.063 | -0.031 | -0.023 | -0.127 | -0.098 | -0.126 | -0.012 | has a stop |
| A3 1 month | -0.166 | -0.146 | -0.158 | -0.168 | -0.166 | -0.161 | -0.156 | -0.164 | -0.170 | -0.166 |
| A3 3 months | -0.113 | -0.110 | -0.114 | -0.107 | -0.113 | -0.112 | -0.111 | -0.113 | -0.124 | -0.114 |
| A3 6 months | -0.095 | -0.089 | -0.083 | -0.094 | -0.095 | -0.093 | -0.092 | -0.094 | -0.095 | -0.099 |
| A3 9 months | -0.070 | -0.067 | -0.055 | -0.066 | -0.070 | -0.069 | -0.069 | -0.069 | -0.070 | -0.076 |
| A3 12 months | -0.042 | -0.042 | -0.048 | -0.041 | -0.042 | -0.042 | -0.042 | -0.043 | -0.042 | -0.042 |
| B5 published | -0.171 | -0.171 | -0.171 | -0.171 | -0.171 | -0.171 | -0.171 | -0.171 | -0.218 | has a stop |
| B5 unscreened | -0.155 | -0.137 | -0.153 | -0.155 | -0.155 | -0.150 | -0.146 | -0.157 | -0.145 | has a stop |
| B7 fitted | -0.078 | -0.078 | -0.078 | -0.078 | -0.078 | -0.078 | -0.078 | -0.078 | -0.074 | has a stop |
| B7 one-year | -0.240 | -0.240 | -0.240 | -0.240 | -0.240 | -0.240 | -0.240 | -0.240 | -0.235 | has a stop |
| B7 fitted, unscreened | -0.080 | -0.072 | -0.074 | -0.080 | -0.080 | -0.078 | -0.076 | -0.080 | -0.076 | has a stop |
| B7 one-year, unscreened | -0.172 | -0.157 | -0.171 | -0.172 | -0.172 | -0.168 | -0.165 | -0.174 | -0.152 | has a stop |
| B6 distance | -0.086 | -0.088 | -0.089 | -0.073 | -0.073 | -0.087 | -0.087 | -0.094 | -0.147 | -0.142 |
| B6 cointegration | -0.176 | -0.176 | -0.176 | -0.176 | -0.176 | -0.176 | -0.176 | -0.176 | -0.167 | -0.154 |
| B6 copula | -0.152 | -0.135 | -0.137 | -0.126 | -0.130 | -0.148 | -0.143 | -0.148 | -0.163 | -0.165 |
| C10a monthly residual | -0.063 | -0.063 | -0.063 | -0.063 | -0.063 | -0.063 | -0.063 | -0.063 | -0.094 | -0.084 |
| C10b monthly plain | -0.050 | -0.050 | -0.050 | -0.050 | -0.050 | -0.050 | -0.050 | -0.050 | -0.085 | -0.085 |
| C10c weekly residual | -0.102 | -0.098 | -0.098 | -0.102 | -0.102 | -0.101 | -0.100 | -0.102 | -0.084 | -0.084 |
| C10d weekly plain | -0.072 | -0.075 | -0.070 | -0.070 | -0.072 | -0.073 | -0.074 | -0.073 | -0.051 | -0.051 |
| C10e Nasdaq / S&P 500 | -0.144 | -0.110 | -0.119 | -0.144 | -0.144 | -0.135 | -0.127 | -0.135 | -0.142 | -0.159 |
| C10f five indices | **+0.064** | **+0.052** | **+0.059** | **+0.064** | **+0.061** | **+0.061** | **+0.058** | **+0.065** | +0.043 | **+0.058** |
| C10f Nasdaq (found here) | **+0.137** | **+0.110** | **+0.119** | **+0.129** | **+0.133** | **+0.130** | **+0.123** | **+0.137** | **+0.124** | **+0.125** |

**Tests:** 247. Better than the original after correction: 0; worse: 0. p below 0.05: 26 (12 expected by chance). Mean above zero with p below 0.025: C10f five indices / original (p = 0.006), C10f five indices / target 1 R (p = 0.015), C10f five indices / target 1.5 R (p = 0.007), C10f five indices / target 2 R (p = 0.006), C10f five indices / target 3 R (p = 0.006), C10f five indices / a quarter closed at +1 R (p = 0.006), C10f five indices / half closed at +1 R (p = 0.008), C10f five indices / break-even after +1 R (p = 0.005), C10f five indices / loss limit at -1 R (p = 0.008), C10f Nasdaq (found here) / original (p = 0.005), C10f Nasdaq (found here) / target 1 R (p = 0.005), C10f Nasdaq (found here) / target 1.5 R (p = 0.003), C10f Nasdaq (found here) / target 2 R (p = 0.005), C10f Nasdaq (found here) / target 3 R (p = 0.006), C10f Nasdaq (found here) / a quarter closed at +1 R (p = 0.005), C10f Nasdaq (found here) / half closed at +1 R (p = 0.005), C10f Nasdaq (found here) / break-even after +1 R (p = 0.005), C10f Nasdaq (found here) / trailing 1 R (p = 0.008), C10f Nasdaq (found here) / loss limit at -1 R (p = 0.007).


### 10. One account for eight strategies

Each strategy may use at most one eighth of the combined open risk; unused risk is not lent. No volume limits.

| Profile | Result | Result a year | Largest fall | Closed | Setups | Won | Profit factor | Mean R | Highest open risk | Gross position / equity | Largest single market | Days over the daily limit | Weeks | Spread | Swap |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| A | -0.9% | -0.1% | 2.8% | open | 838 | 50% | 0.92 | -0.018 | 0.50% | 0.3 | 0.1 | 0 | 0 | -0.8% | -1.7% |
| B | -1.8% | -0.2% | 5.5% | open | 838 | 50% | 0.92 | -0.018 | 1.00% | 0.6 | 0.2 | 0 | 0 | -1.5% | -3.4% |
| C | -6.0% | -0.7% | 8.1% | 2025-04-09 | 657 | 49% | 0.79 | -0.051 | 1.32% | 0.9 | 0.3 | 0 | 0 | -1.7% | -3.5% |
| D | -8.6% | -1.0% | 10.4% | 2025-04-07 | 654 | 49% | 0.77 | -0.055 | 1.77% | 1.2 | 0.4 | 0 | 0 | -2.2% | -4.6% |

Share of the result by strategy (percent of the starting capital; setups opened):

| Profile | A1 | A2 | A3 | B5 | B6 | B7 | C10 | C10f |
|---|---|---|---|---|---|---|---|---|
| A | -0.2% (94) | -0.5% (67) | -1.1% (102) | -0.3% (13) | -0.1% (75) | +0.0% (24) | -0.3% (70) | +1.5% (398) |
| B | -0.4% (94) | -1.1% (67) | -2.1% (102) | -0.5% (13) | -0.1% (75) | +0.0% (24) | -0.5% (70) | +2.9% (398) |
| C | -0.8% (75) | -3.3% (55) | -2.9% (82) | -0.6% (10) | -0.2% (62) | +0.2% (19) | -0.2% (50) | +1.7% (307) |
| D | -1.1% (75) | -4.1% (54) | -3.8% (82) | -0.8% (10) | -0.3% (62) | +0.3% (19) | -0.2% (50) | +1.5% (305) |

With the broker's volumes and 10 / 20 / 30 / 40 / 50 USD: setups opened, end equity.

| Account | Profile | Setups opened | End equity, USD |
|---|---|---|---|
| standard | A | 0 / 0 / 0 / 0 / 0 | 10.00 / 20.00 / 30.00 / 40.00 / 50.00 |
| standard | B | 0 / 0 / 0 / 0 / 0 | 10.00 / 20.00 / 30.00 / 40.00 / 50.00 |
| standard | C | 0 / 0 / 0 / 0 / 0 | 10.00 / 20.00 / 30.00 / 40.00 / 50.00 |
| standard | D | 0 / 0 / 0 / 0 / 0 | 10.00 / 20.00 / 30.00 / 40.00 / 50.00 |
| cent (scenario) | A | 1 / 24 / 103 / 123 / 133 | 10.00 / 20.04 / 30.07 / 40.09 / 50.12 |
| cent (scenario) | B | 24 / 123 / 152 / 168 / 195 | 10.04 / 20.09 / 30.18 / 40.62 / 50.24 |
| cent (scenario) | C | 103 / 152 / 171 / 212 / 226 | 10.07 / 20.18 / 30.96 / 40.73 / 51.23 |
| cent (scenario) | D | 123 / 167 / 212 / 238 / 270 | 10.09 / 20.59 / 30.74 / 41.35 / 49.90 |

*Source: `docs/results/RISK_PROFILES_TABLES.md`*
