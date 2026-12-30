# Hypotheses H1 to H7: verdict

30 December 2026. Tables with every test: [to 2025](H1-H7_seen.md), [2026](H1-H7_holdout.md). Rules fixed beforehand: [M2_PROTOCOL](../M2_PROTOCOL.md).

## Verdict: nothing confirmed. One candidate stays under observation
216 tests on six markets. After correction inside each hypothesis 14 pass on the data to 2025. One of them is also large enough to pay its costs. **In 2026 none of the 14 is confirmed**; 10 of 14 keep their direction, 7 would be expected by chance.

| | Question | Answer to 2025 | 2026 |
|---|---|---|---|
| H1 | What follows extreme moves? | Nothing visible: 0 of 24 tests below p = 0.05 | the same |
| H2 | Does rising volatility lead to continuation or exhaustion? | Mostly neither. **Nasdaq: reversal on the next day**, about 0.45 % a case against 0.02 % costs | same direction and size, 24 cases, p = 0.18 |
| H3 | Does compression predict expansion? | After a narrow day the next range is 60 to 86 % larger, but almost all of it is the normal return of volatility to its mean. Beyond that forecast: gold +12 %, GBPUSD +6 % | same direction for gold and GBPUSD, not confirmed. EURUSD and USDCAD came out below the forecast |
| H4 | Short-term mean reversion? | Real but tiny: 0.0001 to 0.0025 % a trade, costs are 4 to 140 times larger. USDJPY slightly continues instead | 7 of 10 keep their direction |
| H5 | Is momentum different per session? | No evidence: 0 of 24 | no |
| H6 | Do sequences carry information? | No evidence after correction: 0 of 24 | no |
| H7 | Does one market lead another? | Gold on the next day's GBPUSD, 0.028 % against 0.021 % costs: too small | direction reversed |

## The candidate: Nasdaq after a volatility jump
Rule as tested: if the day's variance over its 22-day mean lies in the top 10 % of the past year, take the opposite side of that day for one day. Days run from 16:00 to 16:00 New York.

| | To 2025 | 2026 |
|---|---|---|
| Cases | 186 | 24 |
| Mean / median result before costs | +0.47 % / +0.34 % | +0.64 % / +0.28 % |
| Won | 59 % | 50 % |
| After a fall (buy) | 118 cases, +0.47 %, 66 % won | 12 cases, +0.72 %, 58 % won |
| After a rise (sell) | 68 cases, +0.46 %, 46 % won | 12 cases, +0.57 %, 42 % won |
| Without the three best cases | +0.31 % | **-0.04 %** |

(These figures include the general rise of the Nasdaq; the test itself removes it.)

**For it:** same direction in both halves and in every year from 2019, not carried by a few days up to 2025, costs are small.
**Against it:** p = 0.0067 passes only inside its own family of 12 tests, **not** across all 216; no other market shows it (USDCAD comes closest, too small); 2020 gives 44 % of the total; the 2026 mean depends on three days; buying after falls in a rising market is the well-known part, and the median after rises is negative.

**Decision:** not confirmed, so it does not become a strategy now. It fits C10 (reversal) and can be tested there with this rule unchanged; new data from 2027 decide. 2026 is used up for H1 to H7.

## Reliability
- No figure changes when later data are cut off. Planted effects are found. Without any effect 4.8 % of 5,184 artificial tests fall below p = 0.05.
- An error in the half-life test was found by that calibration and corrected before market data were used.
- 31 of 216 results lie below p = 0.05, 11 would be expected. That is no proof of a general effect: the tests overlap strongly, for example eight views of the same USDJPY hours.
- The hours around the daily close are left out, prices are bid prices. Order book effects (H8) are not covered.
- Effects below about 0.05 in size (a correlation) cannot be seen in daily data of eight years.
