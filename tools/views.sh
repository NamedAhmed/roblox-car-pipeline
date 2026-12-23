# sh tools/views.sh   four outside photos, the cockpit and the chase view, in Play -> shots/all.jpg
sh tools/pics.sh >/dev/null; python tools/play.py "keys=One:80" sleep=2 "keys=C:80" sleep=1 "keys=C:80" sleep=2
P='import sys;sys.path.insert(0,"tools")
from studio import Studio
from PIL import Image
n=sys.argv[1]; s=Studio(); s.shot(f"shots/{n}.png",dm="Client"); s.close(); Image.open(f"shots/{n}.png").convert("RGB").save(f"shots/{n}.jpg")'
python -c "$P" cab; python tools/play.py "keys=C:80" sleep=2; python -c "$P" chase
python -c '
from PIL import Image
a=[Image.open(f"shots/{n}.jpg").convert("RGB") for n in("ysheet","cab","chase")]; W=1800; a=[i.resize((W,i.height*W//i.width)) for i in a]; o=Image.new("RGB",(W,sum(i.height for i in a))); y=0
for i in a: o.paste(i,(0,y)); y+=i.height
o.save("shots/all.jpg")'; rm -f shots/cab.png shots/chase.png shots/var.png
