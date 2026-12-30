#!/bin/bash
# Runs on the server as root: hq.sh <up|down|sh "command"|bg "command"|shot|login|status>
# MT5 lives in a rootless container of the user hqte: own network, no published port, own files.
# Everything runs inside hqte.slice (2 of 4 cores, 3.5 GB, lowest priority), so other services keep their share.
U=$(id -u hqte); cd /home/hqte || exit 1
SL=/etc/systemd/system/hqte.slice
[ -f $SL ] || { printf '[Unit]\nDescription=HQTE research, limited\n[Slice]\nCPUQuota=200%%\nCPUWeight=20\nIOWeight=20\nMemoryMax=3500M\nMemorySwapMax=512M\nTasksMax=2000\n' > $SL; systemctl daemon-reload; }
run(){ systemd-run --quiet --collect --uid=hqte --gid=hqte --slice=hqte.slice -E XDG_RUNTIME_DIR=/run/user/$U -E HOME=/home/hqte --working-directory=/home/hqte "$@"; }
now(){ run --pipe --wait "$@"; }
T='/wine/drive_c/Program Files/MetaTrader 5'
EX=(podman exec -e DISPLAY=:9 -e "T=$T" hqte-mt5 bash -c)
case "$1" in
 up) systemctl is-active -q hqte-mt5 || run --unit=hqte-mt5 podman run --rm --replace --name hqte-mt5 --cgroups=disabled --network slirp4netns:allow_host_loopback=false \
       --cap-drop=all --security-opt=no-new-privileges --userns=keep-id:uid=1000,gid=1000 -v /home/hqte/mt5:/wine -v /home/hqte/share:/share \
       hqte-mt5 bash -c 'rm -f /tmp/.X9-lock; exec Xvfb :9 -screen 0 1280x900x24 -nolisten tcp' ;;
 down) now podman stop -t 20 hqte-mt5 ;;
 sh) shift; now "${EX[@]}" "$*" ;;
 bg) shift; run "${EX[@]}" "$*" ;;
 shot) now "${EX[@]}" 'import -window root /share/shot.png'; ls -la /home/hqte/share/shot.png ;;
 login) # reads three lines from stdin (login, password, server); never prints them; the file lives only until the terminal has started
    F=/home/hqte/mt5/hqte_login.ini; IFS= read -r L; IFS= read -r P; IFS= read -r S; umask 077
    printf '[Common]\r\nLogin=%s\r\nPassword=%s\r\nServer=%s\r\nKeepPrivate=1\r\nNewsEnable=0\r\n[Charts]\r\nMaxBars=2000000\r\n[Experts]\r\nAllowLiveTrading=0\r\n' "$L" "$P" "$S" > $F; unset P; chown hqte: $F
    run "${EX[@]}" 'cd "$T" && exec wine terminal64.exe /portable "/config:Z:\\wine\\hqte_login.ini"'
    for i in $(seq 1 45); do sleep 2; G=$(cat "/home/hqte/mt5/drive_c/Program Files/MetaTrader 5/logs/"*.log 2>/dev/null | tr -d '\000' | grep -a -E "authorized on|authorization on .*failed|no connection to" | tail -1); [ -n "$G" ] && break; done
    shred -u $F; echo "${G:-no answer from the terminal yet}" | sed -E "s/'[0-9]+'/'***'/g; s/[0-9]{6,}/***/g" ;;
 status) now podman ps --format '{{.Names}} {{.Status}}'; systemctl show hqte.slice -p MemoryCurrent -p MemoryMax -p CPUQuotaPerSecUSec | tr '\n' ' '; echo; systemd-cgls --no-pager -u hqte.slice | cut -c1-130 | head -25 ;;
 *) echo "up | down | sh | bg | shot | login | status"; exit 1 ;;
esac
