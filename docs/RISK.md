# Central portfolio risk manager

**State, 30 December 2026:** written as `hqte/risk/manager.py` and `hqte/risk/sizing.py`, with tests, and used in the account simulations ([report](results/RISK_PROFILES_REPORT.md)). It has never been connected to a broker. The user has set the limits: four profiles in `config/risk_profiles.toml`, rules in [RISK_PROFILE_PROTOCOL](RISK_PROFILE_PROTOCOL.md). The table below is the original design; the last section says what is still missing.

It stands between strategies and the backtester (later the MT5 adapter). Strategies never see the account.

`signals -> checks -> size -> approved / reduced / refused, with a reason -> order`

| Check | Rule |
|---|---|
| Identity | every signal, trade and refusal keeps strategy id and config hash |
| Budget per strategy | each has its own risk budget; an unused budget is **not** lent to another |
| Risk of one trade | loss at the stop including modelled costs; pairs: loss limit on gross value |
| Total open risk | sum over all strategies, open and waiting |
| Correlated positions | risk added through a correlation matrix from past data; correlations below zero count as zero, so hedges are not trusted |
| Currency concentration | each position split into its currencies; limit on the net amount per currency (EURUSD and GBPUSD long are both USD short) |
| Duplicates | same symbol, direction and overlapping time from two strategies: both keep their identity and share one symbol limit |
| Number of positions, margin | upper limits per account |
| Loss limits | day, week, drawdown from the peak; a reached limit stays reached until its reset, also when equity recovers |
| Emergency stop | one switch refuses all new risk |

Reduced only, never enlarged. When several signals compete for the last budget, the order is by time, then by a fixed list, never by recent profit.

**Limits were the user's decision and were set on 30 December 2026.** Research runs use 0.5 % risk per trade without account limits, so strategies are comparable; limits are tested separately. Lesson from the ICT project: a drawdown stop reached in January can make a losing strategy look good, so results with and without limits are always shown together.

Tests before use: limits reached on the same day in every order, recovery after a limit, partial fills, restart, opposite positions of two strategies. **All written and passed** (`tests/test_risk.py`, `tests/test_risk_accounts.py`).

## Design against program
| Part of the design | State |
|---|---|
| Identity, budget per strategy, open risk, loss limits, emergency stop, margin | done |
| Currency and market concentration | measured and reported; **no limit set**, that is the user's decision |
| Correlated positions | inside one setup through past covariance; **between strategies not yet**: their risks are simply added, which is the cautious side |
| Duplicates | the same setup is refused; two strategies in the same market keep separate identities, without a common market limit |
| Connection to MT5 | none
