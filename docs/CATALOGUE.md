# Research catalogue: 12 strategies

Generated from `catalogue/strategies.toml` by `tools/render_catalogue.py`. Do not edit here.

Published results belong to the authors' data and period. They are not expectations for this project. Our own results are in the last column.

| Id | Strategy | Source read | Data status | Our backtest |
|---|---|---|---|---|
| A1 | Time-Series Momentum (TSMOM) | FULL | AVAILABLE - hourly bars of six markets from 2018; daily bars of the four pairs from 1971 or 1993 | 0 of 24 tests pass; portfolio Sharpe -0.22 after costs up to 2025, -0.44 in 2026. Paper's form on four pairs without costs: +0.51 to 2009, -0.03 from 2010. Phase 3B: no regime strength, no useful combination, see docs/results/PHASE3B_REPORT.md. See docs/results/A1_REPORT.md |
| A2 | Dual Moving Average / Channel Trend Following | ABSTRACT | AVAILABLE - hourly bars from 2018, checked | 0 of 24 tests pass; mean -0.15R after costs up to 2025, -0.17R in 2026; about zero before costs. Phase 3B: no regime strength, no useful combination, see docs/results/PHASE3B_REPORT.md. See docs/results/A2_REPORT.md |
| A3 | Cross-Sectional Momentum | FULL | AVAILABLE - 19 currencies, hourly from 2018 (THB 2021); daily from 1971 to 2021 depending on the currency | MOM 1/1: -9.8 % a year after costs up to 2025 (-4.8 % before), -7.5 % in 2026. Phase 3B: no regime strength, no useful combination, see docs/results/PHASE3B_REPORT.md. See docs/results/A3-C10_REPORT.md |
| A4 | Commodity Momentum and Term Structure | INDEX | BLOCKED - no futures curve data | none yet |
| B5 | Cointegration Pairs Trading | FULL | AVAILABLE - 14 of 17 pairs of related markets, hourly from 2018 (German and French index from 2021) | -0.29 % a year after costs up to 2025, -0.37 % in 2026; 17 and 7 trades. Phase 3B: no regime strength, no useful combination, see docs/results/PHASE3B_REPORT.md. See docs/results/PAIRS_REPORT.md |
| B6 | Distance vs Cointegration vs Copula Pairs | FULL | AVAILABLE - 14 of 17 pairs of related markets, hourly from 2018 (German and French index from 2021) | Distance / cointegration / copula after costs: -1.12 / -0.39 / -4.64 % a year up to 2025; +3.08 (p = 0.085) / -2.45 / -4.87 % in 2026. Phase 3B: no regime strength, no useful combination, see docs/results/PHASE3B_REPORT.md. See docs/results/PAIRS_REPORT.md |
| B7 | Kalman Filter Dynamic Pairs | INDEX | AVAILABLE - 14 of 17 pairs of related markets, hourly from 2018 (German and French index from 2021) | -0.13 % a year after costs up to 2025, -0.56 % in 2026; not better than B5 (p = 0.28 and 0.65). Phase 3B: no regime strength, no useful combination, see docs/results/PHASE3B_REPORT.md. See docs/results/PAIRS_REPORT.md |
| C8 | FX Carry | ABSTRACT | BLOCKED FOR TRADING - see notes; rates need an external source | none yet |
| C9 | Commodity Calendar-Spread Mean Reversion | ABSTRACT | BLOCKED - no expiry-level data | none yet |
| C10 | Short-Term Residual Reversal | FULL | AVAILABLE - 19 currencies and six stock indices | Monthly residual on currencies: -1.9 % a year after costs up to 2025, -8.7 % in 2026. Volatility-jump rule on five new indices: p = 0.049 up to 2025 (not passed), p = 0.001 in 2026 (passed). Phase 3B: no regime strength, no useful combination, see docs/results/PHASE3B_REPORT.md. See docs/results/A3-C10_REPORT.md |
| C11 | FX Value | ABSTRACT | MISSING - macro data public, but revisions and publication delay must be handled | none yet |
| D12 | Combined Momentum and Reversal | ABSTRACT | BLOCKED for the published method | none yet |

## A1 Time-Series Momentum (TSMOM)

| | |
|---|---|
| Category | A - Trend and momentum |
| Reference | Moskowitz, Ooi, Pedersen (2012), Time series momentum, Journal of Financial Economics 104(2), 228-250 |
| How far the source was read | FULL |
| Published study and findings | 58 futures: 24 commodities, 12 cross-currency pairs, 9 equity indices, 13 government bonds. Data January 1965 to December 2009, strategy results from January 1985. Look-back and holding 1 to 12 months and longer; main case 12-month look-back, 1-month holding. Positions scaled to 40 % yearly volatility per instrument with an exponentially weighted estimate. Continuation for about a year, weaker reversal over the next four years. Per-instrument Sharpe ratios are labelled gross. |
| Hypothesis | An instrument's own past return predicts the sign of its next return over months. |
| Mathematics | sign(r[t-L,t]) scaled by target volatility / EWMA volatility. |
| Trading logic | At each month end: long if the past L-month excess return is positive, short if negative; hold one month. Adaptation adds a protective stop and broker swap. |
| Data needed | Daily bars with 12 months of warm-up; financing rates. |
| Instruments | Adaptation on XAUUSD, USA100 and four USD pairs. No bonds available. |
| Our version is | adaptation |
| Data status | AVAILABLE - hourly bars of six markets from 2018; daily bars of the four pairs from 1971 or 1993 |
| Implementation status | done; same engine as A2, signals not compared with MT5 separately |
| Backtest status | done: 2018-2025 and 2026 once, traded form; 1971-2025 and 2026 in the paper's form |
| Our metrics | 0 of 24 tests pass; portfolio Sharpe -0.22 after costs up to 2025, -0.44 in 2026. Paper's form on four pairs without costs: +0.51 to 2009, -0.03 from 2010. Phase 3B: no regime strength, no useful combination, see docs/results/PHASE3B_REPORT.md. See docs/results/A1_REPORT.md |
| Strengths | Simple, few parameters, spread hardly matters. |
| Weaknesses | No edge visible here; swap takes more than the small gain before costs. The published result comes from diversification over 58 markets. |
| Works when | Published: strongest in extreme markets. Ours: no regime confirmed. Buying gained and selling lost up to 2025, the reverse in 2026. |
| Struggles when | Weakest in reversal-prone markets (p = 0.026, does not pass after correction). |
| Limitations | Says nothing about intraday momentum. A few years cannot confirm a monthly effect. |
| Possible complements | Moves slightly against B6 and C10 (-0.12 to -0.15), but both sides lose. To a large part the same bet as A2 (+0.54). |
| Notes | Second implementation, reuses the A2 pipeline. |

## A2 Dual Moving Average / Channel Trend Following

| | |
|---|---|
| Category | A - Trend and momentum |
| Reference | Szakmary, Shen, Sharma (2010), Trend-following trading strategies in commodity futures: A re-examination, Journal of Banking & Finance 34(2), 409-426 |
| How far the source was read | ABSTRACT |
| Published study and findings | 28 commodity futures, monthly data over 48 years; dual moving-average crossover and channel rules. Net of transaction costs, positive mean excess returns in at least 22 of 28 markets. Exact dates, parameters and cost levels: not verified. |
| Hypothesis | Prices trend long enough that entering after a breakout or crossover pays for the false signals. |
| Mathematics | SMA(fast) vs SMA(slow); highest high / lowest low of N closed bars; ATR for risk. |
| Trading logic | Three separate variants, never pooled: (a) dual moving average, always tested alone; (b) Donchian channel, entry N, exit M; (c) Turtle-style, Donchian plus 2 x ATR(20) stop and its unit rules. The Turtle rules are practitioner rules, not from this paper. |
| Data needed | Daily OHLC; bid/ask or bars plus a spread series; swaps. |
| Instruments | XAUUSD, USA100, EURUSD.Z, GBPUSD.Z, USDJPY.Z, USDCAD.Z |
| Our version is | adaptation |
| Data status | AVAILABLE - hourly bars from 2018, checked |
| Implementation status | done, verified against the MT5 tester |
| Backtest status | done: 2018-2025 and 2026 once |
| Our metrics | 0 of 24 tests pass; mean -0.15R after costs up to 2025, -0.17R in 2026; about zero before costs. Phase 3B: no regime strength, no useful combination, see docs/results/PHASE3B_REPORT.md. See docs/results/A2_REPORT.md |
| Strengths | Simple and fully reproducible. No strength in performance was found. |
| Weaknesses | No edge before costs; swap of multi-week positions; long losing series. |
| Works when | Not confirmed. To 2025 better in ranging than in trending markets, against its name; reversed in 2026. |
| Struggles when | EURUSD, GBPUSD and USDCAD up to 2025; clearly worse when selling. Up to 18 losses in a row. |
| Limitations | The paper used monthly commodity futures data; daily CFDs are a different experiment. Swap is a real cost for multi-week positions. |
| Possible complements | Moves slightly against B5, B6, C10 (-0.12 to -0.26), but both sides lose. |
| Notes | Level 0. Not developed further in this form; stays as baseline for comparisons. |

## A3 Cross-Sectional Momentum

| | |
|---|---|
| Category | A - Trend and momentum |
| Reference | Menkhoff, Sarno, Schmeling, Schrimpf (2012), Currency momentum strategies, Journal of Financial Economics 106(3), 660-684 |
| How far the source was read | FULL |
| Published study and findings | Read as BIS Working Paper 366. Up to 48 currencies against USD, January 1976 to January 2010; formation and holding 1, 3, 6, 9, 12 months; six portfolios, long the top sixth, short the bottom sixth; strongest at 1-month holding. Spread up to 10 % a year; bid-ask spreads lower it significantly because winners and losers are often expensive currencies. |
| Hypothesis | Currencies that outperformed others keep outperforming them. |
| Mathematics | Cross-sectional rank of past excess returns; long-short portfolio. |
| Trading logic | Monthly: rank, buy the top group, sell the bottom group, equal risk. |
| Data needed | A broad currency cross-section with forward or interest-rate data. |
| Instruments | 19 currencies against USD (.Z pairs) that can be opened today |
| Our version is | adaptation |
| Data status | AVAILABLE - 19 currencies, hourly from 2018 (THB 2021); daily from 1971 to 2021 depending on the currency |
| Implementation status | done, basket backtester; not compared with MT5 |
| Backtest status | done: 2018-2025 and 2026 once; long history without costs |
| Our metrics | MOM 1/1: -9.8 % a year after costs up to 2025 (-4.8 % before), -7.5 % in 2026. Phase 3B: no regime strength, no useful combination, see docs/results/PHASE3B_REPORT.md. See docs/results/A3-C10_REPORT.md |
| Strengths | Neutral to the dollar's direction. No strength in performance was found. |
| Weaknesses | Loses before costs here; swap 3.4 % and spread 1.8 % a year on top. |
| Works when | Not found here. |
| Struggles when | Six of eight years up to 2025 were negative; worst while currencies trend (p = 0.045, does not pass). |
| Limitations | A ranking of four pairs that all contain USD is not this strategy. Gold and indices would leave the paper's currency context. |
| Possible complements | None found. C10 is nearly its mirror image (-0.65) and pays costs of its own. |
| Notes | Published as only weakly correlated with carry. |

## A4 Commodity Momentum and Term Structure

| | |
|---|---|
| Category | A - Trend and momentum |
| Reference | Miffre, Rallis (2007), Momentum strategies in commodity futures markets, Journal of Banking & Finance 31(6), 1863-1886 |
| How far the source was read | INDEX |
| Published study and findings | 56 momentum and contrarian strategies on commodity futures; 13 momentum strategies reported profitable, contrarian ones not; momentum buys backwardated and sells contangoed contracts. Sample period and returns: not verified. |
| Hypothesis | Commodity momentum exists and is related to backwardation and contango. |
| Mathematics | Cross-sectional rank of returns; roll yield from the first two contracts. |
| Trading logic | Two separate tests first: (a) momentum alone, (b) term structure alone; the combination only afterwards. |
| Data needed | Prices per contract and expiry for a broad set of commodities. |
| Instruments | Exchange-traded commodity futures |
| Our version is | reproduction only with futures data |
| Data status | BLOCKED - no futures curve data |
| Implementation status | blocked |
| Backtest status | none |
| Our metrics | none |
| Strengths | Economic rationale (hedging pressure, storage). |
| Weaknesses | Data cost, rolls. |
| Works when | Not verified. |
| Struggles when | Not verified. |
| Limitations | Cannot be built from spot CFD candles. |
| Possible complements | C9, D12 |
| Notes | CORRECTION to the brief: combining momentum with term-structure signals is the subject of a later paper: Fuertes, Miffre, Rallis (2010), Tactical allocation in commodity futures markets: Combining momentum and term structure signals, Journal of Banking & Finance 34(10), 2530-2548. Use it for (b) and the combination. |

## B5 Cointegration Pairs Trading

| | |
|---|---|
| Category | B - Relative pricing |
| Reference | Caldeira, Moura (2013), Selection of a portfolio of pairs based on cointegration: A statistical arbitrage strategy, Revista Brasileira de Financas 11(1), 49-80 |
| How far the source was read | FULL |
| Published study and findings | Most liquid Sao Paulo stocks, January 2005 to October 2012, daily closes; one-year estimation, four-month trading; open beyond z = 2.00 or -2.00, close a short at z < 0.75 and a long at z > -0.50; stop at 7 % loss; at most 50 days. Costs 0.5 % one way for both shares. 16.38 % excess return a year, Sharpe 1.34. |
| Hypothesis | Two prices share a long-run equilibrium; deviations revert. |
| Mathematics | Engle-Granger / Johansen test, hedge ratio by regression, standardised residual. |
| Trading logic | As published, with re-estimation on past data only and invalidation when the relation breaks. |
| Data needed | Synchronous bars of both legs, both spreads and swaps. |
| Instruments | 17 pairs fixed before testing: US indices, European indices, currencies against USD, gold/silver, Brent/WTI |
| Our version is | adaptation |
| Data status | AVAILABLE - 14 of 17 pairs of related markets, hourly from 2018 (German and French index from 2021) |
| Implementation status | done, two-leg backtester; not compared with MT5 |
| Backtest status | done: 2019-2025 and 2026 once |
| Our metrics | -0.29 % a year after costs up to 2025, -0.37 % in 2026; 17 and 7 trades. Phase 3B: no regime strength, no useful combination, see docs/results/PHASE3B_REPORT.md. See docs/results/PAIRS_REPORT.md |
| Strengths | Little market direction; candidate complement to trend. |
| Weaknesses | Two spreads and two swaps per trade; the pairs rarely pass the cointegration tests. |
| Works when | Not found: 17 trades in seven years allow no statement on regimes. |
| Struggles when | Relationship breaks. |
| Limitations | The paper selects from many stock pairs; with three candidates there is no selection effect to reproduce. |
| Possible complements | Hardly in the market, so its low correlation means little. With B6 +0.38. |
| Notes | Dedicated cointegration implementation; B6 reuses it. |

## B6 Distance vs Cointegration vs Copula Pairs

| | |
|---|---|
| Category | B - Relative pricing |
| Reference | Rad, Low, Faff (2016), The profitability of pairs trading strategies: distance, cointegration and copula methods, Quantitative Finance 16(10), 1541-1558 |
| How far the source was read | FULL |
| Published study and findings | All US stocks (CRSP), 1 July 1962 to 31 December 2014; 12-month formation, 6-month trading, opening at two standard deviations. Mean monthly excess return before costs 91 / 85 / 43 bps, after costs 38 / 33 / 5 bps (distance / cointegration / copula). Fewer opportunities for distance and cointegration from 2009. All did better in volatile periods. |
| Hypothesis | The three selection methods find different opportunities. |
| Mathematics | Sum of squared deviations; cointegration residual; copula conditional probabilities. |
| Trading logic | Same pairs, period and costs for all three; only the method differs. |
| Data needed | As B5; meaningful selection needs a large universe. |
| Instruments | As B5; stocks would be needed for a reproduction |
| Our version is | adaptation |
| Data status | AVAILABLE - 14 of 17 pairs of related markets, hourly from 2018 (German and French index from 2021) |
| Implementation status | done |
| Backtest status | done: 2019-2025 and 2026 once |
| Our metrics | Distance / cointegration / copula after costs: -1.12 / -0.39 / -4.64 % a year up to 2025; +3.08 (p = 0.085) / -2.45 / -4.87 % in 2026. Phase 3B: no regime strength, no useful combination, see docs/results/PHASE3B_REPORT.md. See docs/results/PAIRS_REPORT.md |
| Strengths | Direct method comparison. Distance is the only pairs method with a gain before costs in both periods worth noting. |
| Weaknesses | The copula method kept almost nothing after costs in the original and loses most here. |
| Works when | Published: volatile periods. Ours: no regime confirmed. |
| Struggles when | Published: fewer opportunities after 2009. |
| Limitations | Comparative study, not a second cointegration strategy. |
| Possible complements | Moves against A1 and A2 (-0.15, -0.26), but both sides lose. With B5 +0.38, with C10 +0.37. |
| Notes | No duplicated cointegration code. |

## B7 Kalman Filter Dynamic Pairs

| | |
|---|---|
| Category | B - Relative pricing |
| Reference | Elliott, van der Hoek, Malcolm (2005), Pairs trading, Quantitative Finance 5(3), 271-276 |
| How far the source was read | INDEX |
| Published study and findings | Models the spread as a mean-reverting process observed with noise (state-space model). Empirical trading results: not verified. |
| Hypothesis | A hedge ratio that adapts gives a more stationary spread than a fixed one. |
| Mathematics | State-space regression; the Kalman filter estimates intercept and slope, one step ahead. |
| Trading logic | Separately defined: entry when the standardised one-step forecast error exceeds a threshold, exit at zero, stop and time limit as in B5. |
| Data needed | As B5 |
| Instruments | As B5 |
| Our version is | adaptation |
| Data status | AVAILABLE - 14 of 17 pairs of related markets, hourly from 2018 (German and French index from 2021) |
| Implementation status | done; our own rule on the filter of Triantafyllopoulos and Montana (2011) |
| Backtest status | done: 2019-2025 and 2026 once |
| Our metrics | -0.13 % a year after costs up to 2025, -0.56 % in 2026; not better than B5 (p = 0.28 and 0.65). Phase 3B: no regime strength, no useful combination, see docs/results/PHASE3B_REPORT.md. See docs/results/PAIRS_REPORT.md |
| Strengths | Adapts to a changing relation. |
| Weaknesses | The fitted speed runs to the fastest value allowed, so the relation follows the price. |
| Works when | Not found here. |
| Struggles when | Rare large losses (skew -4.9); too few trades for a statement on regimes. |
| Limitations | An estimator, not a strategy. Must beat the static B5 baseline on the same trades and costs. |
| Possible complements | None found. In the market one day in ten. |
| Notes | Elliott et al. (2005) filters the spread itself and was not accessible in full. Triantafyllopoulos and Montana (2011, arXiv 0808.1710), read in full, gives the filter but no trading rule. |

## C8 FX Carry

| | |
|---|---|
| Category | C - Carry, reversal, value |
| Reference | Lustig, Roussanov, Verdelhan (2011), Common risk factors in currency markets, Review of Financial Studies 24(11), 3731-3777 |
| How far the source was read | ABSTRACT |
| Published study and findings | Currencies sorted into portfolios by interest rate; a global slope factor explains most of the difference in returns between high- and low-rate currencies: carry is pay for global risk, mainly in bad times. Sample period and number of currencies: not verified. |
| Hypothesis | High-rate currencies earn a premium for crash risk. |
| Mathematics | Sort by forward discount; high minus low portfolio. |
| Trading logic | Monthly sort; long high, short low. |
| Data needed | Interest rates or forwards for many currencies; broker swaps with history. |
| Instruments | Broad currency set |
| Our version is | adaptation, research on paper only |
| Data status | BLOCKED FOR TRADING - see notes; rates need an external source |
| Implementation status | not started |
| Backtest status | none |
| Our metrics | none |
| Strengths | Clear economic explanation. |
| Weaknesses | Crash risk. |
| Works when | Calm markets (interpretation of the abstract). |
| Struggles when | Published: bad times for global investors. |
| Limitations | Retail swaps are not forward points. |
| Possible complements | A3, C11 |
| Notes | FINDING: on 25 December 2026 none of the four measured pairs paid a positive swap on either side: USDJPY.Z long 0 / short -24.16 points, EURUSD.Z -7.43 / 0, USDCAD.Z 0 / -9.46, GBPUSD.Z -4.43 / -2.90. The premium cannot be collected here; carry matters as a cost. |

## C9 Commodity Calendar-Spread Mean Reversion

| | |
|---|---|
| Category | C - Carry, reversal, value |
| Reference | Lubnau, Todorova (2015), Trading on mean-reversion in energy futures markets, Energy Economics 51, 312-319 |
| How far the source was read | ABSTRACT |
| Published study and findings | Crude oil, natural gas, gasoline and heating oil futures; 22 years of data (1992-2013 according to the index record); calendar spreads with dynamic hedge ratios, Bollinger-band signals, transaction costs included, bootstrap against random orders. Most front/second-month combinations significantly profitable; best risk-adjusted results for WTI and natural gas. |
| Hypothesis | The spread between two expiries reverts to its mean. |
| Mathematics | Dynamic hedge ratio; Bollinger bands on the spread. |
| Trading logic | Fade band breaches of the spread; exit towards the mean. |
| Data needed | At least two expiries per energy market, with volumes and expiry dates. |
| Instruments | Energy futures |
| Our version is | reproduction only with futures data |
| Data status | BLOCKED - no expiry-level data |
| Implementation status | blocked |
| Backtest status | none |
| Our metrics | none |
| Strengths | Narrow, well-defined relation. |
| Weaknesses | Execution of two legs, roll. |
| Works when | Not verified. |
| Struggles when | Not verified. |
| Limitations | Findings are for energy only. One CFD series is not a calendar spread. |
| Possible complements | A4 |
| Notes | The authors' data set is listed on Mendeley Data (59nt46nnb4). If its licence and content allow, this could become a true reproduction without buying data. |

## C10 Short-Term Residual Reversal

| | |
|---|---|
| Category | C - Carry, reversal, value |
| Reference | Blitz, Huij, Lansdorp, Verbeek (2013), Short-term residual reversal, Journal of Financial Markets 16(3), 477-504 |
| How far the source was read | FULL |
| Published study and findings | Read as the 2012 working paper. US stocks, data January 1926 to December 2008, results from January 1929; residuals from the Fama-French factors over the previous 36 months; monthly deciles. Residual reversal 134 against 97 bps a month for plain reversal before costs; more than 8 % a year net, while plain reversal is indistinguishable from zero or negative net. |
| Hypothesis | Moves not explained by common factors reverse. |
| Mathematics | Rolling factor regression; standardised residual return. |
| Trading logic | Adaptation: residual of each pair against a dollar factor, of USA100 against USA500; fade extremes. |
| Data needed | A cross-section large enough to estimate a factor. |
| Instruments | 19 currencies; USA100 against USA500; volatility-jump rule on six stock indices |
| Our version is | adaptation, weak |
| Data status | AVAILABLE - 19 currencies and six stock indices |
| Implementation status | done; not compared with MT5 |
| Backtest status | done: up to 2025 and 2026 once |
| Our metrics | Monthly residual on currencies: -1.9 % a year after costs up to 2025, -8.7 % in 2026. Volatility-jump rule on five new indices: p = 0.049 up to 2025 (not passed), p = 0.001 in 2026 (passed). Phase 3B: no regime strength, no useful combination, see docs/results/PHASE3B_REPORT.md. See docs/results/A3-C10_REPORT.md |
| Strengths | Separates own moves from market moves. |
| Weaknesses | High turnover: weekly trading of currencies pays 7 to 8 % a year in spread. |
| Works when | Currencies: not found. Indices: the day after a sudden rise of volatility, not proven. |
| Struggles when | No regime confirmed. Currencies: spread and swap are several times the gain. |
| Limitations | An equity result; its transfer to FX, gold or indices is an open question. |
| Possible complements | Nearly the mirror of A3 (-0.65). The volatility-jump rule is unrelated to the others (-0.08 to +0.22), and every mix is worse than that rule alone. |
| Notes | The volatility-jump rule stays unchanged; a daily record without orders runs, counted from 1 January 2027, see docs/FORWARD_PROTOCOL.md. First examined as hypotheses H2 and H4 of the market-behaviour track. |

## C11 FX Value

| | |
|---|---|
| Category | C - Carry, reversal, value |
| Reference | Menkhoff, Sarno, Schmeling, Schrimpf (2017), Currency value, Review of Financial Studies 30(2), 416-441 |
| How far the source was read | ABSTRACT |
| Published study and findings | Real exchange rates predict currency excess returns across currencies; adjusting them for productivity, export quality, net foreign assets and output gaps predicts considerably better. Distinct from carry and momentum. Sample: not verified. |
| Hypothesis | Currencies return slowly towards fair value. |
| Mathematics | Real exchange rate from spot and price levels; deviation from its long-run level. |
| Trading logic | Rank by undervaluation; hold for months. |
| Data needed | Monthly price indices, spot rates over decades, macro data as first published. |
| Instruments | Broad currency set |
| Our version is | adaptation |
| Data status | MISSING - macro data public, but revisions and publication delay must be handled |
| Implementation status | not started |
| Backtest status | none |
| Our metrics | none |
| Strengths | Independent information. |
| Weaknesses | Very slow. |
| Works when | Not verified. |
| Struggles when | Not verified. |
| Limitations | A few years are far too short for any conclusion; not an intraday strategy. Swap on multi-month holding is decisive. |
| Possible complements | A3, C8 |
| Notes | This is the family's own verified reference, which the brief left open. |

## D12 Combined Momentum and Reversal

| | |
|---|---|
| Category | D - Combined |
| Reference | Bianchi, Drew, Fan (2015), Combining momentum with reversal in commodity futures, Journal of Banking & Finance 59, 423-444 |
| How far the source was read | ABSTRACT |
| Published study and findings | Commodity futures. Single-sort momentum 11.14 % a year; momentum profits reverse from 12 to 30 months after formation; double sort 20.24 % a year. Authors state it is not explained by standard risk factors, term structure or transaction costs. Universe, sample and exact horizons: not verified. |
| Hypothesis | Recent winners that were long-term losers do best. |
| Mathematics | Independent sorts on short and long past returns; intersection portfolio. |
| Trading logic | Momentum alone, reversal alone, then the double sort. |
| Data needed | Broad commodity futures cross-section with 3 or more years of warm-up. |
| Instruments | Commodity futures; exploratory time-series version on CFDs |
| Our version is | reproduction only with futures data |
| Data status | BLOCKED for the published method |
| Implementation status | after A1 and A3 |
| Backtest status | none |
| Our metrics | none |
| Strengths | Tests interaction directly. |
| Weaknesses | Double sorting needs many instruments. |
| Works when | Not verified. |
| Struggles when | Not verified. |
| Limitations | The reversal is long-term (months), not intraday. |
| Possible complements | Built from A3 and long-term reversal |
| Notes | Compare with both components on identical data. |
