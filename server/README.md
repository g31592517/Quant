# MT5 on a separate machine

Decision of 30 December 2026 by the user: MT5 for this project does not run on the user's PC but on a Linux server. The server also carries another application, so MT5 is kept apart:

| Rule | How |
|---|---|
| Own user | `hqte`, no password, no login; cannot read the other application's files |
| Own container | rootless Podman, all capabilities dropped, image built from `Containerfile` (Ubuntu + WineHQ staging and Windows 11 mode, as in MetaQuotes' own Linux script + virtual screen) |
| Own network | user-mode network, no published port, the host's local services are not reachable. Needed as well because MT5's tester agents use ports from 3000 upwards |
| Limits | slice of the user `hqte`: 2 of 4 cores, 3.5 GB memory, lowest priority |
| Host changes | 13 new packages (Podman and helpers), nothing upgraded, no service restarted, no firewall rule, no 32-bit packages on the host |
| Check | a fingerprint of the other services (process ids, answers, ports, firewall) is compared before and after every step |

`hq.sh` controls the container. `connect_demo.ps1` is run by the user: it asks for the demo login and passes it through SSH; the password is not shown, logged or kept in a file after the terminal has started.

## Daily record
`record/` holds the forward record of the volatility-jump rule ([protocol](../docs/FORWARD_PROTOCOL.md)). It runs as the user `hqte`, needs no root rights, places no orders and needs only the Python of the system.

| File | Place on the server |
|---|---|
| `recorder.py`, `run.sh`, `settings.json` (cost settings of the test, frozen) | `/home/hqte/record` |
| `hqte-record.service`, `hqte-record.timer` | `/home/hqte/.config/systemd/user` |

- Every weekday at 16:10 New York; a run missed while the server was off follows at its next start. One run takes about three minutes, MT5 is closed afterwards.
- Look at it and check it from the PC: `record/fetch.ps1 <ssh host>`.
- Stop it: `systemctl --user -M hqte@ disable --now hqte-record.timer`. The record stays.
- `hq.sh export` and `tester` wait for each other, so that research and record never use the terminal at the same time.

Removal: `hq.sh down`, `loginctl disable-linger hqte`, `userdel -r hqte`, delete its settings in `/etc/systemd/system.control`, `apt-get purge` of the 13 packages.
