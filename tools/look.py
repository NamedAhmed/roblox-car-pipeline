"""python tools/look.py out.jpg "x,y,z>x,y,z" ...   In Play: up to four pictures from given places, on one sheet, then the console without the texture noise"""
import sys,time,os; from studio import Studio; from PIL import Image
s=Studio(); s.lua('workspace:SetAttribute("FreeCam",true) game.Players.LocalPlayer:SetAttribute("FreeCam",true)','Client'); time.sleep(1); L=[]
for i,a in enumerate(sys.argv[2:]):
    c,l=[tuple(map(float,q.split(','))) for q in a.split('>')]; f=f'shots/_l{i}.png'
    for _ in range(3):
        r=s.shot(f,c,l,dm='Client')
        if os.path.exists(f): break
        print('no picture:',str(r)[:200]); time.sleep(3)
    if os.path.exists(f): L.append(Image.open(f).convert('RGB').resize((800,490))); os.remove(f)
if not L: s.close(); sys.exit('no pictures')
o=Image.new('RGB',(1600 if len(L)>1 else 800,490*((len(L)+1)//2)))
for i,m in enumerate(L): o.paste(m,(i%2*800,i//2*490))
o.save(sys.argv[1]); r=s.call('get_console_output').splitlines()
print('texture misses',sum('No asset content' in x for x in r)); print('\n'.join(sorted({x[:220] for x in r if 'No asset content' not in x and x.strip()})[:20])); s.close()
