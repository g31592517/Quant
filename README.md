# HQTE: Hybrid Quantitative Trading Engine

A research environment that tests 12 published quantitative strategies one by one, then in combination, then together with an existing ICT strategy family. It may conclude that a strategy does not work.

**Status: Phase 1 (foundation). No strategy has been implemented or backtested. Nothing here can send an order.**

Start with [docs/PHASE1_REPORT.md](docs/PHASE1_REPORT.md).

| Document | Content |
|---|---|
| [PHASE1_REPORT](docs/PHASE1_REPORT.md) | findings, limits, roadmap, first milestone |
| [ARCHITECTURE](docs/ARCHITECTURE.md) | structure, coexistence with the ICT project, open-source assessment |
| [CATALOGUE](docs/CATALOGUE.md) | the 12 strategies and their sources (generated) |
| [DATA](docs/DATA.md) | inventory, compatibility matrix, quality and time rules |
| [COSTS_AND_EXECUTION](docs/COSTS_AND_EXECUTION.md) | broker costs and the fill model |
| [VALIDATION](docs/VALIDATION.md) | reporting standard, statistics, protection of test data |
| [HYPOTHESES](docs/HYPOTHESES.md) | market-behaviour track, separate from the 12 |
| [RISK](docs/RISK.md) | central portfolio risk manager |
| [SECURITY](docs/SECURITY.md) | credentials, repository, VPS and execution boundaries |

Checks: `python -m unittest` (standard library only).
