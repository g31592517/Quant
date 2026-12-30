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

Removal: `hq.sh down`, `loginctl disable-linger hqte`, `userdel -r hqte`, delete its settings in `/etc/systemd/system.control`, `apt-get purge` of the 13 packages.
