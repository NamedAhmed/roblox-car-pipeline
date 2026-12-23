"""python tools/set_sky.py   point the open place and world/build.luau at the newest sky faces; Roblox shows left and right the other way round"""
import json,re,os
from studio import Studio
H=os.path.dirname(os.path.abspath(__file__)); I=json.load(open(H+'/images.json')); p=H+'/../world/build.luau'; t=open(p,encoding='utf8').read(); q=''
for f in 'Ft Bk Lf Rt Up Dn'.split(): i=I['env_'+{'Lf':'Rt','Rt':'Lf'}.get(f,f)]['id']; t=re.sub(r'(sky\.Skybox'+f+r' = "rbxassetid://)\d+',r'\g<1>'+i,t); q+=f'k.Skybox{f}="rbxassetid://{i}" '
open(p,'w',encoding='utf8',newline='\n').write(t); s=Studio(); print(s.lua('local k=game.Lighting.EnvSky '+q+'return "sky set"')); s.close()
