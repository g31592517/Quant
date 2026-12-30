#!/bin/bash
# The daily record (docs/FORWARD_PROTOCOL.md), run by the timer hqte-record as the user hqte. Fetches bars, writes the record, closes MT5. No orders.
R=/home/hqte/record; H="bash /home/hqte/hq.sh"; cd $R || exit 1
exec 8>>$R/.lock; flock -n 8 || { echo "another run is active"; exit 0; }
S=USA100,USA500,USA30,GER40,FRA40,UK100,EURUSD.Z
mine=; [ -n "$(podman ps -q -f name=^hqte-mt5$)" ] || mine=1
for try in 1 2 3; do
  [ -n "$(podman ps -q -f name=^hqte-mt5$)" ] || { $H up; sleep 5; }
  rm -rf /home/hqte/share/record                                      # never read an old export as a new one
  OUT=record SINCE=1735689600 LIMIT=${LIMIT:-420} $H export hourly $S 2>&1 | grep -a -v ALSA | tail -1
  python3 -I recorder.py /home/hqte/share/record $R; code=$?          # 2 = prices of the last day are missing
  [ $code != 0 ] && [ $try -lt 3 ] || break
  sleep "${PAUSE:-240}"
done
[ -n "$mine" ] && $H down > /dev/null
[ $code = 2 ] && code=0                                               # a holiday looks the same; STATUS.md names the markets
exit $code
