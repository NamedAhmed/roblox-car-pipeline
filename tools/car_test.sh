# sh tools/car_test.sh Muscle Three   inside a turn, in Play: sit, launch, slide, brake, open everything, then shots/car_<Name>.jpg (outside twice, open, cockpit)
n=$1; k=$2; P='import sys;sys.path.insert(0,"tools")
from studio import Studio
from PIL import Image
n=sys.argv[1]; s=Studio(); s.shot(f"shots/{n}.png",dm="Client"); s.close(); Image.open(f"shots/{n}.png").convert("RGB").save(f"shots/{n}.jpg")'
python tools/play.py "keys=$k:80" sleep=2.5 state "keys=C:80" sleep=.6 "keys=C:80" sleep=1.5; python -c "$P" ct4; python tools/play.py "keys=C:80" sleep=1
python tools/look.py ct1 $n -10 4 -14 0 .8 0 40 >/dev/null; python tools/look.py ct2 $n 10 5 14 0 .8 0 40 >/dev/null
python tools/play.py "server=local c=workspace.Cars['$n'] for _,p in {'DoorFL','DoorFR','DoorRL','DoorRR','Boot','Bonnet'} do c:SetAttribute('Open_'..p,1) end return 'open'" sleep=2; python tools/look.py ct3 $n -12 6 -12 0 1 0 42 >/dev/null
python tools/play.py "server=local c=workspace.Cars['$n'] for _,p in {'DoorFL','DoorFR','DoorRL','DoorRR','Boot','Bonnet'} do c:SetAttribute('Open_'..p,0) end" "keys=+W wait:3500" state "keys=+D +Space wait:350 -Space wait:900" state "keys=-D -W +S wait:2500 -S" state "keys=F:80" sleep=1
python tools/sheet.py car_$n ct1 ct2 ct3 ct4; rm -f shots/ct?.*
