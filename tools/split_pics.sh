# bash tools/split_pics.sh PREFIX Skyline [open]   inside a turn, in Play: the same six photos of a car, shut or with everything open -> shots/PREFIX.jpg
p=$1; c=$2; L=(); 
if [ "$3" = open ]; then python tools/play.py "server=for _,m in workspace:GetDescendants() do if m:IsA('Model') and m:GetAttribute('Look')=='$c' then for _,p in {'DoorFL','DoorFR','DoorRL','DoorRR','Bonnet','Boot','WindowFL','WindowFR'} do m:SetAttribute('Open_'..p,1) end end end" sleep=4 >/dev/null; fi
i=0; while read v; do python tools/look.py $p$i $c $v >/dev/null; L+=(shots/$p$i.jpg); i=$((i+1)); done <<V
-9 2.6 -9 0 0 -.5 42
9 3.2 9.5 0 0 .8 42
-9.5 1.2 -.8 0 .5 -.8 30
0 5.5 -11 0 .4 -3 40
0 5.5 11 0 .6 4 36
-6 3 1.5 1 .6 -.8 48
V
python - $p "${L[@]}" <<'P'
import sys,os
from PIL import Image
a=[Image.open(f) for f in sys.argv[2:]]; w,h=a[0].size; o=Image.new('RGB',(w*2,h*3))
for i,x in enumerate(a): o.paste(x.resize((w,h)),(i%2*w,i//2*h))
o.thumbnail((1900,1900)); o.save(f'shots/{sys.argv[1]}.jpg',quality=88); [os.remove(f) for f in sys.argv[2:]]
P
