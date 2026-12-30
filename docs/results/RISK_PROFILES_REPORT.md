# Four risk profiles on small accounts: report

30 December 2026. Rules fixed beforehand: [RISK_PROFILE_PROTOCOL](../RISK_PROFILE_PROTOCOL.md). All tables: [RISK_PROFILES_TABLES](RISK_PROFILES_TABLES.md). Virtual accounts on data from 2018 to 30 December 2026, modelled costs, **no orders, no demo test, no connection to MT5**.

## Short answer
1. **With the broker's normal volumes none of these strategies can be traded on 10 to 50 USD.** Every one of the 13,272 signals was rejected in all four profiles. The smallest volume always risks more than the budget. The largest budget (1 % of 50 USD) is 0.50 USD; the smallest trade in the whole test needs 0.60 USD, for most rules a typical one needs 50 to 250 USD.
2. **On a cent account** (one hundredth of the volumes) part of the trades fit: 5 % of the signals with 10 USD in profile A, 33 % with 50 USD in profile D. This is a **scenario**: the cent contracts of this broker were not verified.
3. **No profile turns a losing strategy into a winning one.** They only change how fast it loses and when it is stopped. Without volume limits 26 of the 29 rules lose in every profile. Two of the three others are the volatility-jump rule; the third (A1, 1 month) ends at zero by chance, see below.
4. **The profiles differ less than their names suggest.** The higher the risk, the larger the loss and the sooner the account is closed.

| Rules as a whole, no volume limits | A | B | C | D |
|---|---|---|---|---|
| Median result over the whole time | -1.9 % | -3.6 % | -5.2 % | -6.5 % |
| Rules whose account was closed at the largest allowed fall | 10 of 29 | 16 | 17 | 17 |
| Losing setups in a row, each -1 R, until that fall (about) | 16 | 12 | 11 | 10 |

## What each profile does
- **Risk grows in step with the result.** A rule that loses 2 % in A loses about 4, 6 and 8 % in B, C and D, until the account is closed.
- **Profile A has the most patience,** because its largest fall is 16 times the risk of one setup, against 10 times in D. The trend rules (A2) alone have up to 23 losses in a row; in D they were closed between December 2018 and August 2021.
- **The daily and weekly limits almost never act.** The combined open risk is twice the risk of a setup, the daily limit three times. Only a price jump or an estimate that was too low can reach it: 1 to 4 rejected setups per profile in the whole theory test. If you want these limits to matter, they must be closer to the open-risk limit. That is your decision; the values were used exactly as given.
- **The combined open risk decides much more.** It allows two full setups at a time. A1 and A2 trade six markets, so when all signal together only the first two in the fixed list are opened. That is why A1 with 1 month ends at +0.1 % in profile A and at -4.8 % when all its trades are allowed: the limit happened to keep EURUSD and GBPUSD. **That is chance, not an improvement.**
- **Limits hide losses.** The rule *Donchian 20/10* loses 3.3 % in profile D with limits and 49.6 % without. It is not a better strategy with limits, it was switched off in December 2018 after 19 of 457 trades.

**Which profile behaves most evenly?** A: smallest falls, fewest closed accounts. That is arithmetic, not skill. For a strategy without an edge the best size is none. No profile is recommended.

## How much money is needed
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

## Growth of the account
The budget of every new setup is the present equity times the profile's risk: 20 USD in B give 0.10 USD, 40 USD give 0.20 USD, and less again after losses. Tested by hand figures; without volume limits all five sizes give exactly the same percentages. With real volumes they do not: rounding down leaves part of the budget unused, and trades drop in and out near the smallest volume. **On a cent account the results therefore depend on which few trades happen to fit.** In profile D 131 of 394 such accounts end above zero; that says something about small numbers, not about an edge. Equity month by month: `results/rp_equity_shared.csv`.

## One account for eight strategies
Each strategy may use one eighth of the combined open risk, unused risk is not lent.

| | A | B | C | D |
|---|---|---|---|---|
| Result 2018 to 2026 | -0.9 % | -1.8 % | -6.0 % | -8.6 % |
| Largest fall | 2.8 % | 5.5 % | 8.1 % | 10.4 % |
| Closed | no | no | 9 April 2025 | 7 April 2025 |
| Highest open risk (limit) | 0.50 % (0.50) | 1.00 % (1.00) | 1.32 % (1.50) | 1.77 % (2.00) |

Costs decide again: in B spread takes 1.5 % and swap 3.4 %, more than the whole loss. In C and D the account was closed in the turbulent days of April 2025, just before the volatility-jump rule had some of its best weeks. **Only that rule earned money** (+2.9 % in B); six of the other seven lost.

## Does another exit help?
247 registered tests: targets at 1, 1.5, 2 and 3 R, closing a quarter or half at +1 R, break-even, trailing stop, and a loss limit for rules without one.

- **None is better than the original exit after correction** (0 of 247; 26 have p below 0.05 where 12 would be chance).
- The clearest hint: for *Donchian 20/10* a target at 1 R or a trailing stop raises the mean from -0.14 R to about 0. The trades become shorter and pay less swap. **It still earns nothing.**
- For the volatility-jump rule every tested exit is about as good as the original or a little worse. It stays unchanged.
- An added loss limit at -1 R helped 3 of the 15 rules that have none, and hurt or did nothing for the others.
- On a small account partial exits are not possible: closing a quarter needs a position of at least four times the smallest volume.

## Does reducing risk after losses help?
| Change, 29 rules x 4 profiles = 116 comparisons | Better | Worse | Median change of the result |
|---|---|---|---|
| Half risk after 3 losses in a row | 58 | 58 | none |
| Pause of five days after 3 losses | 60 | 36 | +0.02 points |
| Risk falls as the largest fall comes near | 70 | 46 | +0.1 points, falls 0.3 points smaller |
| Assumed review and restart after 3 months | 12 | 45 | mostly worse: a losing rule loses again |

Smaller risk means smaller losses for losing rules, nothing more. Risk was never raised after a loss, and the code refuses to do so.

## R and what it does not promise
- For A1, A2, B5 and B7 one R is a stop or loss limit of the strategy. Even so, 10 to 25 % of the A2 trades end below -1 R, mostly a little, because swap and gaps come on top. The worst lost 2.5 R.
- For B6, A3 and C10 one R is **an estimate**. The worst setups lost 3 to 4 R. In profile D that is 4 % of the account in one setup that was planned with 1 %.

## An error found on the way
After the first of nine parts the planned and the real risk did not fit together: positions of up to 70 times the equity. When volatility could not be measured, the code had taken the risk as zero. It was corrected, a test added, the finished part thrown away and everything run again. Unknown risk now always means no trade. The old strategy results are not affected.

## Checks
- Every setup gives the old result again: means equal to the fifth decimal for trend, to the fourth for pairs and baskets. Without limits and rounding the accounts reproduce the old mean R.
- 36 whole accounts and one exit test recalculated with separately written code: equal in end equity, number of trades, rejections and closing day.
- All ledgers (about 350,000 rows) checked: planned risk never above the budget, open risk never raised above the profile's limit, no setup twice, every rejection with a reason, gross + swap + spread = net.
- 39 new automatic tests for this part: limits on the same day, week and fall together, restart, review only with a name, partial fills, failed second leg, opposite positions, cent accounts.

## Execution layer
Written and tested with a simulated broker only; switched off in the configuration; there is no live mode in the code.

| Asked for | State |
|---|---|
| Parent setups and child orders, one result per setup | done |
| Two legs: harder one first, second cut to the first, failed second closes the first, otherwise emergency stop | done, tested |
| No duplicate orders, comparison with the broker's book, state survives a restart, emergency switch | done, tested |
| Emergency exits marked apart from the strategy's exits | done |
| Fills, slippage and failures at the real broker | **unknown**: needs a demo test |
| Adapter to MT5 | **not written.** The interface is defined and names the MT5 functions it needs. No strategy has passed level 1, and a demo test needs your approval |

## Assumptions and open points
- **Cent account:** contract sizes not verified, for gold and indices not even published in what was found. Descriptions of cent accounts in general speak of one hundredth ([overview of one broker](https://fullertonmarkets.ladesk.com/725088-What-are-the-contract-specifications-for-Cent-Accounts), [report on this broker's cent account](https://directory.financemagnates.com/forex-brokers/hfm/hfm-launches-new-cent-account-with-cent-balance/)). Costs may differ there, too.
- **S&P 500 contract:** the broker's data contradict each other (1 or 10 USD per point). 1 was used.
- Real commission and slippage unknown; in the stress tests most accounts get worse.
- Margin of silver and oil assumed. Margin was never the reason for a rejection.
- Equity is looked at hourly. Moves inside an hour can touch a limit unseen.
- Limits per currency or market and a common limit for two strategies in the same market are measured but not set. Correlation between strategies is not used; their risks are added, which is the cautious side.
- 2026 is included and is a used year.

## Where the deliverables are (section 17)
| | |
|---|---|
| 1. Profiles | `config/risk_profiles.toml`, `hqte/risk/manager.py` |
| 2. Five account sizes | tables 1, 3, 4; `results/rp_accounts.csv` |
| 3. Position size and exposure per strategy | protocol, sections 2 to 4; `hqte/risk/sizing.py`; table 6 |
| 4. Parent setups and child orders | `hqte/execution/engine.py`; `results/rp_ledger_shared_B.csv` |
| 5. Central risk manager | [RISK](../RISK.md); table 10 |
| 6. Broker volumes and rejections | tables 1, 3, 5 |
| 7. Compliance | "Checks" above; `results/rp_compliance.json` |
| 8. Comparison of the profiles | tables 2, 6 |
| 9. Trade management | tables 8, 9; `results/rp_exits.csv` |
| 10. Equity and size over time | `results/rp_equity_shared.csv` |
| 11. Ledgers | `results/rp_ledger_shared_B.csv`; all others are made by `scripts/rp_accounts.py` (local, because of their size) |
| 12. Assumptions and gaps | above |
