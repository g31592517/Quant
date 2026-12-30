#!/bin/bash
# On the server, as root, detached: build the image, make a fresh Wine folder, install MT5. Log: /home/hqte/share/install.log
exec > /home/hqte/share/install.log 2>&1
cd /home/hqte; U=$(id -u hqte); hq(){ bash /home/hqte/hq.sh "$@"; }
hq down; sleep 2
systemd-run --quiet --collect --pipe --wait --uid=hqte --gid=hqte --slice=user-$U.slice -E XDG_RUNTIME_DIR=/run/user/$U -E HOME=/home/hqte --working-directory=/home/hqte/image podman build -t hqte-mt5 . > /home/hqte/image/build.log 2>&1 || { echo "FAILED build"; exit 1; }
if [ ! -e "/home/hqte/mt5/drive_c/Program Files/MetaTrader 5/terminal64.exe" ]; then rm -rf /home/hqte/mt5; install -d -o hqte -g hqte -m 700 /home/hqte/mt5; fi   # only a Wine folder without MT5 is replaced
hq up; sleep 5
hq sh 'wine --version; wineboot -i; winecfg -v=win11; wineserver -w; echo BOOT done; cd /share/dl; (timeout 420 wine mt5setup.exe /auto; echo "SETUP exit $?") & for i in $(seq 1 40); do sleep 10; [ -f "$T/terminal64.exe" ] && [ -f "$T/MetaEditor64.exe" ] && break; done; sleep 15; ls -la "$T" | head -20'
[ -f "/home/hqte/mt5/drive_c/Program Files/MetaTrader 5/terminal64.exe" ] && echo "ALL DONE" || echo "FAILED setup"
