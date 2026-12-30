# Data

## 1. Inventory
Source: broker HFM (demo), files of the installed MT5 terminal, listed 30 December 2026. **Bars: which year files exist and their size. First and last timestamps and gaps inside them are NOT verified yet**, because that needs the terminal, which is busy. Ticks of 2026 were measured day by day by the MT5Tool project.

| Symbol | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 | Ticks |
|---|---|---|---|---|---|---|---|
| XAUUSD | - | partial | yes | yes | **yes** | yes | 2 Jan - 24 Dec 2026 |
| USA100 | partial | yes | yes | yes | **yes** | yes | 2 Jan - 24 Dec 2026 |
| EURUSD.Z | partial | yes | yes | yes | **yes** | yes | 2 Jan - 24 Dec 2026 |
| GBPUSD.Z | - | - | - | yes | **yes** | yes | 2 Jan - 24 Dec 2026 |
| USDJPY.Z | - | - | - | yes | **yes** | yes | 2 Jan - 24 Dec 2026 |
| USDCAD.Z | - | - | - | yes | **yes** | yes | 2 Jan - 24 Dec 2026 |
| EURUSD, GBPUSD, USDJPY, USDCHF (plain) | - | - | yes | yes | yes | yes | - |
| USA500, USA30, US100.F, XAUUSDb | - | - | - | - | - | yes | - |

"partial" is judged from a clearly smaller file.

**The missing year is not missing: 2025 bars are on this computer for all six main markets.** The brief's 2023, 2024 and 2026 can therefore be used as one continuous series with 2025 instead of three islands. Results will still be reported per calendar year.

- 2023 is missing on disk for GBPUSD.Z, USDJPY.Z and USDCAD.Z. The server may have it. The plain symbols cover GBPUSD and USDJPY, but they cannot be traded on this account and may have other spreads, so they would be labelled as a substitute.
- The broker reports minute bars for gold and USA100 back to 21 September 2018. Worth fetching: a longer history helps more than any other step.
- 2026 ends on 24 December in the tick data; it is not a complete year.
- Recorded gap: 12 August 2026, 1.5 to 2.5 hours in every market (broker outage). Missing weekdays: 1 January, and 3 April for gold.
- On six days of 2026 for gold and a few for the Nasdaq and USDJPY, MT5 replaces the recorded ticks with generated ones.

**Update after the export of 30 December 2026** (see [DATA_QUALITY](DATA_QUALITY.md)): the server holds hourly bars of all six main markets without a missing year: gold and USA100 from 21 September 2018, the four .Z pairs from January 2018. The four pairs also have daily bars: EURUSD and USDJPY from January 1971, USDCAD and GBPUSD from spring 1993; usable from the months named in [A1_REPORT](results/A1_REPORT.md). Their daily closes equal the hourly export on all common days. The broker lists 318 symbols, among them 51 .Z pairs with 20 currencies, 12 spot indices, about 150 stocks and three bond CFDs.

## 2. What a sample of this length can show
Approximate yearly Sharpe ratio a strategy needs before it differs from zero at the 5 % level (1.96 / square root of years; independent returns, a single test, no selection):

| Years | 3 | 4 | 6 | 8.3 |
|---|---|---|---|---|
| Sharpe needed | 1.13 | 0.98 | 0.80 | 0.68 |

More trades per year do not remove this limit. Monthly strategies (A1, A3, C8, C11, D12) will therefore stay **exploratory or inconclusive** on this data, whatever the result.

## 3. Compatibility matrix
| Strategy | Horizon | Usable here | Missing | Meaningful replication possible? |
|---|---|---|---|---|
| A2 Trend | days-weeks | six markets | - | Adaptation: yes |
| A1 TSMOM | months | six markets | breadth, bonds, years | Adaptation: exploratory |
| B5 Cointegration | days-weeks | EURUSD.Z/GBPUSD.Z; index pairs after download | USA500, USA30 before 2026 | Adaptation: yes |
| B7 Kalman | as B5 | as B5 | as B5 | Adaptation, against B5 |
| B6 Three pair methods | as B5 | few pairs | stock universe | Comparison only |
| C10 Residual reversal | days-month | weak | cross-section | Exploratory |
| A3 Cross-sectional momentum | months | no | about 15 or more currencies | After a check of the .Z list |
| C8 Carry | months | no | rates; positive swaps | Paper research only |
| C11 Value | months-years | no | price levels, decades of spot | Paper research only |
| A4 Term structure | months | no | futures curve | **No** |
| C9 Calendar spread | days | no | two expiries | **No**, unless the authors' public data set is usable |
| D12 Double sort | months | no | commodity futures | **No** for the published method |

## 4. Types of market data
| We have | It is | It is not |
|---|---|---|
| `tick_volume` | number of quote updates of this broker | traded volume |
| Bid/ask ticks | one retail broker's quotes | exchange trades or order flow |
| XAUUSD, .Z pairs | retail CFD / margin FX | institutional spot or forwards |
| USA100 | index CFD | the NQ future |
| US100.F | CFD on one futures expiry | a futures curve |

Order-book depth and aggressor side: not verified for HFM, assumed absent. Such features are labelled *quote-derived*, never order flow.

**Added for the pairs (30 December 2026):** hourly bars of USA500, USA30, UK100, XAGUSD, UKOIL.S, USOIL.S from 21 September 2018, AUDUSD.Z and NZDUSD.Z from January 2018, GER40 from 19 November 2021, FRA40 hourly from 2021 (one bar a day before, not used). USA2000 starts in August 2026. All pass the checks below.

**Added for the ranking (30 December 2026):** hourly bars from January 2018 of CHF, SEK, NOK, DKK, PLN, HUF, CZK, MXN, ZAR, SGD, CNH, HKD against USD, THB from July 2021, TRY and RUB (closing only). Daily bars as far back as the broker has them, usable dates in [A3-C10_long_seen](results/A3-C10_long_seen.md).

## 5. Quality checks (an import that fails is rejected, never repaired silently)
1. Timestamps strictly increasing, no duplicates; bars aligned to their timeframe.
2. low <= open, close <= high; prices positive; bid <= ask; spread within a per-symbol range.
3. Prices are multiples of the tick size of the stored specification.
4. Missing bars counted against the symbol's trading sessions and holidays; gaps listed, **never filled**.
5. Jumps above 10 robust standard deviations listed for review, not deleted.
6. Symbol, server, broker suffix, export time, file hash and specification snapshot stored with each data set.
7. Specifications compared with the previous snapshot; changes reported.

## 6. Time
- Stored in **UTC**. The raw server time is kept in a second column.
- Server clock: winter UTC+2, summer UTC+3. **Known trap:** in spring 2026 it followed the US date, in autumn 2026 the European one (25 October), a week apart. The change is therefore derived per year from the weekly opening, not from a fixed rule; 2018-2025 must be checked.
- Bars are stamped with their opening time by MT5; HQTE adds `closed_at` and uses only that for decisions.
- Sessions are defined in local time with IANA zones: Asia 09:00-15:00 Asia/Tokyo, London 08:00-16:30 Europe/London, New York 08:00-17:00 America/New_York. They are our definition and fixed before testing.
- Instruments are joined on `closed_at <= decision time`. No interpolation, no backward fill, no resampling over an unfinished bar.
- Daily bars are built by HQTE from UTC data with the day ending 17:00 New York, so they do not change with the server clock.
