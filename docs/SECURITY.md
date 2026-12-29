# Security and deployment boundaries

| Topic | Rule |
|---|---|
| Credentials | Stay where the user keeps them. Not opened during Phase 1. Never printed, logged, copied into this folder or sent anywhere. MT5 restores its own saved session; scripts never pass a password |
| Repository | No secrets, market data, databases, account numbers or private logs. `.gitignore` blocks the usual names; staged files are also scanned before each commit |
| Visibility | The repository is meant to be private. While it is public, documents name no server, account, host or other project of the user |
| History | Small commits, no force-push |
| Remote servers | None. No existing server of the user is used for this project; a separate machine and new permission would be needed |
| Real accounts | Never. The later MT5 adapter accepts demo accounts only and has no setting to change that |
| Execution | The Python code has no order function. `mql5/HQTE_A2_Parity.mq5` trades only inside MT5's Strategy Tester and refuses to start on a chart; it exists to compare trades with Python. The later adapter is off by default, needs an explicit demo configuration, checks server and account type, refuses stale prices and repeated orders, reconciles after a restart, and obeys the emergency stop |
| MT5Tool | Read only. Its terminal is not touched while its batches run |
| Downloads | Python packages from PyPI only, versions pinned |
