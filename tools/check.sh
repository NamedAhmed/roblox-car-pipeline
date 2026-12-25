# sh tools/check.sh   every offline check: number tables, old feel against new, Fury against the original, every car with every style
# baselines/place = the cars as they drove before Fury was merged in. A row "differs" when any number moved, even in the last digit.
L=tools/bin/lune.exe; T=${TEMP:-/tmp}/car_check.txt
$L run tools/same.luau
for x in "Coupe Simcade Simcade" "Skyline Simcade Skyline" "Hatch Simcade Hatch" "Muscle Simcade Muscle" "Truck Simcade Truck" "DriftCoupe Arcade Arcade" "TrackCar Sim Sim" "Saloon Cinematic Cinematic"; do set -- $x
 $L run tools/rig.luau $1 $2 > "$T" 2>&1; echo "$1 $2: $(tail -n +2 tools/baselines/place/$3.txt | diff - <(tail -n +2 "$T") | grep -c '^>') of $(wc -l < "$T") rows differ"; [ -n "$SHOW" ] && tail -n +2 tools/baselines/place/$3.txt | diff - <(tail -n +2 "$T"); done
$L run tools/replay.luau; [ -d ../Fury ] && python tools/fury_cmp.py; $L run tools/matrix.luau
