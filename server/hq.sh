#!/bin/bash
# Runs on the server as root: hq.sh <up|down|sh "command"|bg "command"|shot|login|stop-mt5|compile|export|tester|status>
# MT5 lives in a rootless container of the user hqte: own network, no published port, own files.
# Everything runs in the user's own slice (2 of 4 cores, 3.5 GB, lowest priority; set with systemctl set-property).
U=$(id -u hqte); cd /home/hqte || exit 1
run(){ systemd-run --quiet --collect --uid=hqte --gid=hqte --slice=user-$U.slice -E XDG_RUNTIME_DIR=/run/user/$U -E HOME=/home/hqte --working-directory=/home/hqte "$@"; }
[ "$(id -u)" = "$U" ] && run(){ systemd-run --user --quiet --collect --working-directory=/home/hqte "$@"; }   # called by hqte itself: the daily record
locked(){ exec 9>>/home/hqte/.mt5.lock; flock -w "${WAIT:-1800}" 9 || { echo 'MT5 is busy'; exit 1; }; }   # one job at a time in the terminal
now(){ run --pipe --wait "$@"; }
T='/wine/drive_c/Program Files/MetaTrader 5'
who(){ local x; x=$(cat "/home/hqte/mt5/drive_c/Program Files/MetaTrader 5/logs/"*.log | tr -d '\000\r' | grep -a "authorized on" | grep -a -i demo | tail -1 | sed -E "s/^.*'([0-9]+)': authorized on ([A-Za-z0-9-]+).*$/\1 \2/"); [ -n "$x" ] && printf '[Common]\\r\\nLogin=%s\\r\\nServer=%s\\r\\nKeepPrivate=1\\r\\n' $x; }
EX=(podman exec -e DISPLAY=:9 -e WINEDLLOVERRIDES="mscoree,mshtml=" -e "T=$T" hqte-mt5 bash -c)
case "$1" in
 up) now podman ps -q -f name=^hqte-mt5\$ | grep -q . || run --unit=hqte-mt5 podman run --rm --replace --name hqte-mt5 --cgroups=disabled --network slirp4netns:allow_host_loopback=false \
       --cap-drop=all --security-opt=no-new-privileges --userns=keep-id:uid=1000,gid=1000 -v /home/hqte/mt5:/wine -v /home/hqte/share:/share \
       hqte-mt5 bash -c 'rm -f /tmp/.X9-lock; exec Xvfb :9 -screen 0 1280x900x24 -nolisten tcp' ;;
 down) now podman stop -t 20 hqte-mt5 ;;
 sh) shift; now "${EX[@]}" "$*" ;;
 bg) shift; run "${EX[@]}" "$*" ;;
 shot) now "${EX[@]}" 'import -window root /share/shot.png'; ls -la /home/hqte/share/shot.png ;;
 login) # reads three lines from stdin (login, password, server); never prints them; the file lives only until the terminal has started
    bash "$0" stop-mt5 < /dev/null > /dev/null   # a running terminal ignores a start file
    LOGS="/home/hqte/mt5/drive_c/Program Files/MetaTrader 5/logs"; OLD=$(cat "$LOGS"/*.log 2>/dev/null | tr -d '\000' | grep -a -c -E "authorized on|authorization on")
    F=/home/hqte/mt5/hqte_login.ini; IFS= read -r L; IFS= read -r P; IFS= read -r S; umask 077
    printf '[Common]\r\nLogin=%s\r\nPassword=%s\r\nServer=%s\r\nKeepPrivate=1\r\nNewsEnable=0\r\n[Charts]\r\nMaxBars=2000000\r\n[Experts]\r\nAllowLiveTrading=0\r\n' "$L" "$P" "$S" > $F; unset P; chown hqte: $F
    run "${EX[@]}" 'cd "$T" && exec wine terminal64.exe /portable "/config:Z:\\wine\\hqte_login.ini"'
    for i in $(seq 1 ${TRIES:-90}); do sleep 2; G=$(cat "$LOGS"/*.log 2>/dev/null | tr -d '\000' | grep -a -E "authorized on|authorization on" | tail -n +$((OLD+1)) | tail -1); [ -n "$G" ] && break; done
    shred -u $F; echo "${G:-no answer from the terminal yet}" | sed -E "s/'[0-9]+'/'***'/g; s/[0-9]{6,}/***/g" ;;
 stop-mt5) now "${EX[@]}" 'live(){ ps -eo stat,args | grep -v "^Z" | grep -qE "^[^ ]+ +C:.*terminal64[.]exe"; }; live || { echo closed; exit 0; }; wine taskkill /IM terminal64.exe >/dev/null 2>&1; for i in $(seq 1 20); do live || break; sleep 1; done; live && { wine taskkill /F /IM terminal64.exe >/dev/null 2>&1; sleep 2; }; live && echo "still running" || echo closed' ;;
 compile) # the two programs of this project from /share
    now "${EX[@]}" 'mkdir -p "$T/MQL5/Scripts/HQTE" "$T/MQL5/Experts/HQTE"; cp /share/HQTE_Export.mq5 "$T/MQL5/Scripts/HQTE/"; cp /share/HQTE_A2_Parity.mq5 "$T/MQL5/Experts/HQTE/"; cd "$T"
      for f in Scripts/HQTE/HQTE_Export Experts/HQTE/HQTE_A2_Parity; do rm -f "MQL5/$f.ex5"; w=$(echo "MQL5/$f.mq5" | tr / "\\"); timeout 60 wine MetaEditor64.exe /portable "/compile:$w" "/log:hqte_compile.log"; tr -d "\000" < hqte_compile.log | tail -1; ls -la "MQL5/$f.ex5"; done' ;;
 export) # bars through the read-only script; the terminal closes afterwards. export = hourly from 2018, export hourly <symbols> = others from 2018 (or SINCE=<unix seconds>; OUT=<folder in share>), export daily [symbols] = the four pairs, daily, all years (the first download takes long)
    locked; umask 077; who > /home/hqte/mt5/hqte_who.txt; chown hqte: /home/hqte/mt5/hqte_who.txt; [ -s /home/hqte/mt5/hqte_who.txt ] || { echo 'no successful demo login yet'; exit 1; }
    PAR=''; [ -n "$2" ] && PAR='ScriptParameters=hqte_export.set\r\n'; FROM=0; TF=16408; [ "$2" = hourly ] && { FROM=${SINCE:-1514764800}; TF=16385; }
    now "${EX[@]}" 'cd "$T"; rm -rf MQL5/Files/HQTE; mkdir -p MQL5/Presets; printf "InSymbols='"${3:-EURUSD.Z,GBPUSD.Z,USDJPY.Z,USDCAD.Z}"'\r\nInFrom='"$FROM"'\r\nInSeconds=600\r\nInPeriod='"$TF"'\r\n" > MQL5/Presets/hqte_export.set; printf "$(cat /wine/hqte_who.txt)[Charts]\r\nMaxBars=2000000\r\n[StartUp]\r\nScript=HQTE\\\\HQTE_Export\r\n'"$PAR"'Symbol=EURUSD\r\nPeriod=H1\r\nShutdownTerminal=1\r\n" > /wine/hqte_export.ini
      timeout '"${LIMIT:-900}"' wine terminal64.exe /portable "/config:Z:\\wine\\hqte_export.ini"; tail -1 MQL5/Files/HQTE/manifest.txt; rm -rf "/share/'"${OUT:-HQTE}"'"; cp -r MQL5/Files/HQTE "/share/'"${OUT:-HQTE}"'"' ;;
 tester) # one Strategy Tester pass: tester <symbol> <from yyyy.mm.dd> <to>
    locked; umask 077; printf "$(who)" > /home/hqte/mt5/hqte_tester.ini
    printf '[Tester]\r\nExpert=HQTE\\HQTE_A2_Parity\r\nSymbol=%s\r\nPeriod=H1\r\nModel=1\r\nExecutionMode=0\r\nForwardMode=0\r\nVisual=0\r\nOptimization=0\r\nFromDate=%s\r\nToDate=%s\r\nDeposit=100000\r\nCurrency=USD\r\nLeverage=400\r\nUseLocal=1\r\nUseRemote=0\r\nUseCloud=0\r\nShutdownTerminal=1\r\n' "$2" "$3" "$4" >> /home/hqte/mt5/hqte_tester.ini; chown hqte: /home/hqte/mt5/hqte_tester.ini
    now "${EX[@]}" 'cd "$T"; F=$(find /wine/drive_c/users -type d -path "*Terminal/Common" 2>/dev/null | head -1)/Files; rm -f "$F/HQTE_parity.csv"; timeout ${LIMIT:-900} wine terminal64.exe /portable "/config:Z:\\wine\\hqte_tester.ini"; F=$(find /wine/drive_c/users -name HQTE_parity.csv 2>/dev/null | head -1); [ -n "$F" ] && cp "$F" /share/ && wc -l /share/HQTE_parity.csv || echo "no result file"' ;;
 status) now podman ps --format '{{.Names}} {{.Status}}'; systemctl show user-$U.slice -p MemoryCurrent -p MemoryMax -p CPUQuotaPerSecUSec | tr '\n' ' '; echo; ps -u hqte -o pid,pcpu,rss,etimes,args --sort=-rss | cut -c1-130 | head -14 ;;
 *) echo "up | down | sh | bg | shot | login | stop-mt5 | compile | export | tester | status"; exit 1 ;;
esac
