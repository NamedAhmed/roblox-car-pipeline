"""python tools/kit_in.py facts|up|bring [car ...]   cars made with car_kit.py, after tools/kit_out.py has written art/<car>/
facts  src/kit/vehicles/<Id>.luau, src/kit/Parts<Id>.luau and the rows in src/kit/cars. One line per car in CARS below, everything else is measured
up     texture sheets to Roblox (needs: python -m http.server 8792 in art/skyline/up)      bring  the body into ReplicatedStorage.CarBodies. Both in Edit mode"""
import sys,json,os; H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H); os.chdir(H+'/..')
import car_set,car_out
from car_set import CARS
S=3.57
# key: kg, height of the centre of mass, share of weight in front, power to the front (0 rear, 1 front), top torque Nm, redline, final drive, grip, start style, engine sound, paint, closed (no cabin: the driver is not drawn), nm = note
N=dict(
 basalt=dict(kg=1900,cg=.44,front=.44,drive=.25,nm=780,red=7000,final=3.3,grip=1.32,style='Fury',paint=(30,31,34),closed=1),
 brasswick=dict(kg=1350,cg=.55,front=.46,drive=0,nm=640,red=4200,final=2.3,grip=1.02,style='Cinematic',sound='classic',paint=(110,24,20)),
 cinder=dict(kg=1720,cg=.50,front=.55,drive=0,nm=690,red=6000,final=3.2,grip=1.14,style='Arcade',paint=(96,34,26),closed=1,sim='\tstyles = { Sim = { tyres = { rear = 1.1 } } }, -- without help, this much power needs a stickier tail\n'),
 farside=dict(kg=3200,cg=.78,front=.46,drive=.5,nm=900,red=5200,final=4.6,grip=1.08,style='Cinematic',paint=(225,222,214),closed=1),
 fathom=dict(kg=2100,cg=.80,front=.50,drive=.5,nm=480,red=4800,final=4.4,grip=1.05,style='Cinematic',sound='classic',paint=(196,146,34)),
 glasswing=dict(eye=(.37,.322,1.018),kg=1380,cg=.40,front=.45,drive=.3,nm=620,red=8600,final=3.7,grip=1.42,style='Fury',sound='turboSix',paint=(33,147,118)),
 mirage=dict(kg=1320,cg=.43,front=.43,drive=0,nm=430,red=7600,final=3.6,grip=1.26,style='Simcade',paint=(176,74,16),closed=1),
 pudding=dict(kg=620,cg=.50,front=.50,drive=1,nm=95,red=6200,final=4.6,grip=1.12,style='Arcade',sound='classic',paint=(236,220,188),closed=1),
 sandskip=dict(kg=1950,cg=.74,front=.48,drive=.4,nm=720,red=6400,final=4.1,grip=1.10,style='Simcade',paint=(40,92,92)),
 vigil=dict(kg=1800,cg=.50,front=.50,drive=0,nm=740,red=5600,final=2.9,grip=1.12,style='Cinematic',paint=(16,14,26),closed=1))
ORDER=['basalt','glasswing','mirage','cinder','vigil','sandskip','farside','brasswick','fathom','pudding'] # keys 1 to 0
for n,c in N.items(): CARS[n]=dict(id=n.capitalize(),paint=c['paint'],eye=(0,0,0),hood=(0,0,0),seat=(0,0,0),mate=(0,0,0))
LIFT=dict(basalt=(3.2,.72)) # Roblox shows dark metal darker than Blender: brightness times, metalness times. Kept originals: art/<car>/bake/
def lift(n):
    import shutil,numpy as np; from PIL import Image
    if n not in LIFT: return
    g,k=LIFT[n]; os.makedirs(f'art/{n}/bake',exist_ok=True)
    for at in('body','wheel'):
        for m in 'CM':
            f=f'art/skyline/up/{n}_{at}_{m}.png'; o=f'art/{n}/bake/{at}_{m}.png'
            if not os.path.exists(o) or os.path.getmtime(f'art/{n}/parts.json')>os.path.getmtime(o): shutil.copy(f,o)
            a=np.asarray(Image.open(o).convert('RGB'),np.float32)/255
            if m=='C': x=a**2.2*g; a=(x/(1+x*(1-1/g)))**(1/2.2) # soft shoulder: lamps and bare edges do not burn out
            else: a=a*k
            Image.fromarray((np.clip(a,0,1)*255+.5).astype('uint8')).save(f)
def facts(names):
    rows=[]
    for n in ORDER:
        if not os.path.exists(f'art/{n}/parts.json'): print('not built:',n); continue
        c=N[n]; J=car_out.rd(n); B=car_out.boxes(n); Id=n.capitalize(); P=J['parts'].values(); body=[v for v in P if v['role'][:3] not in('Whe','Mid')]
        up=lambda y0,y1:max([v['c'][2]+v['s'][2]/2 for v in body if v['c'][1]-v['s'][1]/2<y1 and v['c'][1]+v['s'][1]/2>y0] or [3])
        top=max(v['c'][2]+v['s'][2]/2 for v in body); nose=min(v['c'][1]-v['s'][1]/2 for v in body); w=B.get('Windscreen'); long=J['rear']-J['front']
        # the spot over the bonnet that the two inside cameras use on closed cars: just ahead of the glass, just above the metal
        y=(w[0][1] if w else -J['front']*.35); z=(w[0][2]+(w[1][2]-w[0][2])*.75 if w else top*.8)
        C=CARS[n]; m=lambda *p:tuple(q/S for q in p); half=.36*S*(1 if n not in('pudding','fathom','brasswick') else 0 if n=='brasswick' else .6)
        mid=(J['front']*-1+-J['rear'])/2; sy={'brasswick':1.9*S,'fathom':-.75*S,'pudding':.05*S,'farside':-J['front']-.9*S}.get(n,mid+.18*S); floor={'fathom':.55,'farside':.75,'sandskip':.55,'pudding':.28,'brasswick':.30}.get(n,.16)*S
        C['seat']=m(half,sy,floor); C['mate']=m(-half,sy,floor); C['hood']=m(0,y-.25*S,z+.12*S); C['eye']=C['hood'] if c.get('closed') else m(half,sy-.12*S,floor+.80*S)
        if 'eye' in c: e=c['eye']; C['eye']=e; C['seat']=(e[0],e[1]+.056,e[2]-.855); C['mate']=(-e[0],*C['seat'][1:]) # a car with its own cabin says where the driver's eyes are
        car_out.data(n); f=f'src/kit/Parts{Id}.luau'; s=open(f).read()
        if c.get('closed'): s=s.replace('return {','return {\n\tclosed = true,',1) # nobody is drawn inside: this body has no cabin
        open(f,'w',newline='\n').write(s)
        R=J['r']/S; q=c['nm']; e=c['red']; g=c['final']*R/.33
        open(f'src/kit/vehicles/{Id}.luau','w',newline='\n').write(f'''-- Written by tools/kit_in.py from its one line there. Axles, wheels and track are measured on the model.
return {{
	name = "{Id}", mass = {c['kg']}, cg = {c['cg']},
	wheels = {{ radius = {R:.3f}, base = {J['base']:.3f}, front = {c['front']}, track = {{ {J['track'][0]:.3f}, {J['track'][1]:.3f} }} }},
	engine = {{ redline = {e}, curve = {{ {{ 700, {q*.62:.0f} }}, {{ {e*.3:.0f}, {q*.9:.0f} }}, {{ {e*.55:.0f}, {q} }}, {{ {e*.8:.0f}, {q*.92:.0f} }}, {{ {e}, {q*.72:.0f} }} }} }},
	gears = {{ ratio = {{ 3.2, 2.1, 1.5, 1.14, .9 }}, final = {g:.2f} }},
	drive = {c['drive']},
	tyres = {{ grip = {c['grip']} }},
{c.get('sim','')}	camera = {{ distance = {max(5.6,1.38*(max(v['c'][1]+v['s'][1]/2 for v in body)-nose)/S):.1f}, height = {top/S+.75:.2f} }},
}}
'''); r,gg,b=c['paint']; snd=f'sound = "{c["sound"]}", ' if c.get('sound') else ''
        f=f'src/kit/cars/{Id}.luau' # written once. After that it is yours to edit
        if not os.path.exists(f): open(f,'w',newline='\n').write(f'''return {{
	order = {ORDER.index(n)+1},
	style = "{c['style']}",
	paint = Color3.fromRGB({r}, {gg}, {b}),
	seats = 2,
	trunk = {{ slots = 4 }},
	cabin = "sport",
}}
'''); rows.append(Id)
    print('new car files:',', '.join(rows) or 'none')
if __name__=='__main__':
    step,names=sys.argv[1],sys.argv[2:] or ORDER
    if step=='ground': # world/testground.luau into the open place
        from studio import Studio
        q=Studio(); print(q.lua(open('world/testground.luau',encoding='utf8').read())[:600]); q.close(); names=[]
    if step=='facts': facts(names)
    for n in names:
        if step=='up': lift(n); car_out.up(n)
        if step=='bring':
            car_out.bring(n)
            if N[n].get('closed'): # dark glass, because there is no cabin to see
                from studio import Studio
                q=Studio(); print(q.lua(f'local k=0 for _,p in game.ReplicatedStorage.CarBodies["{n}"]:GetChildren() do if p.Name=="Glass" then p.Transparency=.04 p.Color=Color3.fromRGB(9,11,13) p.Reflectance=.12 k+=1 end end return k.." dark windows"')); q.close()
