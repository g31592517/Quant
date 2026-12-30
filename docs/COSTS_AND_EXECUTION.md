# Costs and execution model

## 1. Measured broker values (HFM demo account, 25 December 2026)
MT5 keeps no history of specifications: applying these values to earlier years is an **assumption**.

| | XAUUSD | USA100 | EURUSD.Z | USDJPY.Z | USDCAD.Z | GBPUSD.Z |
|---|---|---|---|---|---|---|
| Contract | 100 oz | 1 x index | 100,000 | 100,000 | 100,000 | 100,000 |
| Tick size | 0.01 | 0.01 | 0.00001 | 0.001 | 0.00001 | 0.00001 |
| Tick value per lot, USD | 1.00 | 0.01 | 1.00 | 0.617 | 0.697 | 1.00 |
| Lots min / step / max | 0.01/0.01/100 | 0.01/0.01/120 | 0.01/0.01/60 | same | same | same |
| Margin 0.01 lot, USD (1:400) | 18.17 | 0.70 | 2.68 | 2.50 | 2.50 | 3.20 |
| Median spread 2026, points | 35 | 210 | 17 | 23 | 22 | 22 |
| Swap long / short | -65.66 / 0 pt | -6.14 / 0 USD per lot | -7.43 / 0 pt | 0 / -24.16 pt | 0 / -9.46 pt | -4.43 / -2.90 pt |
| Triple swap | Wed | Fri | Wed | Wed | Wed | Wed |
| Stop distance minimum | 0 | 0 | 0 | 0 | 0 | 0 |

The MT5Tool notes describe the USA100 swap as -6.14 % a year. The terminal reports mode `SYMBOL_SWAP_MODE_CURRENCY_MARGIN`, which the MQL5 reference defines as money in the margin currency: 6.14 USD per lot and night, about 8.0 % a year at 27,996. MT5's tester applies the right mode by itself, so results there are not affected.

Calculated from these values (365 nights, prices of that day):

| | XAUUSD | USA100 | EURUSD.Z | USDJPY.Z | USDCAD.Z | GBPUSD.Z |
|---|---|---|---|---|---|---|
| Spread per round trip, basis points | 0.96 | 0.75 | 1.59 | 1.42 | 1.53 | 1.72 |
| Swap a year, long | **6.6 %** | **8.0 %** | 2.5 % | 0 | 0 | 1.3 % |
| Swap a year, short | 0 | 0 | 0 | **5.4 %** | 2.4 % | 0.8 % |

**Consequence:** for short holding the spread decides; for weeks and months the swap does. A trend system that is long gold pays about 6.6 % a year on the position's full value (USA100: 8.0 %), whatever the leverage. No side of the four pairs earns swap.

**Change of 30 December 2026, before any strategy was run.** Costs are applied as a constant share of the position's value, not as constant points: 65.66 points a night are 6.6 % a year at the gold price of the day they were measured, but about 17 % at the price of 2019. The smallest spread used is scaled the same way; a larger spread stored in the bar always wins. Real financing was probably cheaper in 2020 and 2021, when interest rates were near zero, so this is still cautious. The old way is kept as a sensitivity case.

## 2. Unknown
- **Contract of the S&P 500 index:** contract size, swap and spread fit 1 USD per point and lot like the other indices, but the reported tick value says 10 USD. 1 is used everywhere. If 10 were right, the swap of this index would be 0.8 % instead of 8 % a year; the tests that hold it overnight for one day or in a hedge would change little.
- **Cent account:** its contract sizes at this broker were not verified. Simulations with it are a scenario.
- Commission of the `.Z` group: the tester shows 0, but the group is described as zero-spread and normally carries one. **Base case: 0 as measured. Stress case: 7 USD per lot round turn (our assumption, not a broker figure).** The user can read the real value from the account's contract terms.
- Historical spreads before 2026: only as far as stored in the bars, to be checked at import. Slippage: no live fills exist.

## 3. Fill model
1. A decision is made at a bar's close and filled at the earliest on the next available quote.
2. Buy at ask, sell at bid, for entries and exits. MT5 bars are bid; ask = bid + the spread of that moment.
3. Long stops trigger on bid, short stops on ask. A gap through the stop fills at the first price after the gap, not at the stop.
4. If stop and target lie in the same bar, the stop counts first, unless finer data decides.
5. Limit orders fill only when the price trades **through** the level.
6. Swap is charged at each server midnight, three times on the triple day.
7. Volumes are rounded down to the step; a trade below the minimum lot is refused and counted.
8. Market closures and margin are respected.

## 4. Sensitivity, for every strategy
Spread x1, x1.5, x2 and x3; slippage 0, 0.5 and 1 spread per side; swap x1 and x1.5; commission 0 and stress. A strategy that is profitable only at spread x1 without slippage is called cost-fragile. Reports say "modelled costs", never "actual execution".
