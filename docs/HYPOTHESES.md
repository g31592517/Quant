# Market-behaviour track

Eight questions outside the 12 strategies. They are hypotheses. One is promoted to a strategy only if the effect survives correction for multiple testing, holds in each half of the development data, and is larger than 1.5 times the round-trip cost.

| Id | Question | Test | Null model | Data |
|---|---|---|---|---|
| H1 | What follows extreme moves? | returns after 1 h and 1 day moves beyond the 1 % and 99 % quantile of the past year; whole distribution, not only the mean | bootstrap that keeps volatility clusters | available |
| H2 | Does rising volatility lead to continuation or exhaustion? | signed return after a jump of realised volatility | same | available |
| H3 | Does compression predict expansion? | next-day range after the lowest decile of range, **compared with a HAR volatility model** | volatility mean reversion alone | available |
| H4 | Short-term mean reversion after volatility, market and session? | variance ratio, AR model, Ornstein-Uhlenbeck half-life on residuals | random walk with bid-ask bounce | available |
| H5 | Is momentum different per session? | session return on previous session return, by session | same slope in all sessions | available |
| H6 | Do return sequences carry information? | autocorrelation robust to changing variance; runs | martingale | available |
| H7 | Does one market lead another? | lagged cross-correlation, both directions, on common decision times | no lead after quote-staleness control | available for overlapping years |
| H8 | Do spread, quote rate and bid/ask changes predict? | next 1 to 15 minutes on quote imbalance | shuffled within the time of day | 2026 ticks only: **in the holdout year**, needs its own split |

Notes
- H3 can be true and still not tradable: it predicts size, not direction. It may serve as a risk or regime input.
- H4 and H6: prices recorded at the bid only create false reversal in the shortest intervals. Use mid prices.
- H8 describes one retail broker's quotes, not order flow. Older ticks must be requested from the broker before 2026 is touched.
- Every test counts in the experiment register.
