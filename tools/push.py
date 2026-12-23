"""python tools/push.py   send src/ to the open Studio place (Edit mode)"""
import os,json
from studio import Studio
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/src/'
F=[] # path parts in the game, class, run context, file
for d,p in (('kit','ReplicatedStorage/CarKit'),('kit/styles','ReplicatedStorage/CarKit/styles'),('kit/vehicles','ReplicatedStorage/CarKit/vehicles')):
    F+=[(p+'/'+f[:-5],'ModuleScript','',R+d+'/'+f) for f in sorted(os.listdir(R+d)) if f.endswith('.luau')]
F.append(('ReplicatedStorage/Simulation','ModuleScript','',R+'sim/Simulation.luau'))
F+=[('ReplicatedStorage/Simulation/Client','Script','Client','require(script.Parent).Start()'),('ReplicatedStorage/Simulation/Server','Script','Server','require(script.Parent).Start()')]
F+=[('StarterPlayer/StarterPlayerScripts/Cars/'+f.split('.')[0],'LocalScript' if '.client.' in f else 'ModuleScript','',R+'client/'+f) for f in sorted(os.listdir(R+'client'))]
F+=[('ServerScriptService/'+f.split('.')[0],'Script','',R+'server/'+f) for f in sorted(os.listdir(R+'server'))]
s=Studio(); bad=[]
for p,k,ctx,f in F:
    src=open(f,encoding='utf8').read() if f.endswith('.luau') else f
    r=s.lua(f'''local at=game local P=("{p}"):split("/") for i=1,#P-1 do local n=at:FindFirstChild(P[i]) if not n then n=Instance.new("Folder") n.Name=P[i] n.Parent=at end at=n end
local m=at:FindFirstChild(P[#P]) if m and m.ClassName~="{k}" then m:Destroy() m=nil end m=m or Instance.new("{k}") m.Name=P[#P] {'m.RunContext="'+ctx+'"' if ctx else ''} m.Parent=at
local src=[====[{src}]====] game:GetService("ScriptEditorService"):UpdateSourceAsync(m,function() return src end) local ok,e=loadstring(src) return e or "ok"''').strip()
    if r!='ok': bad.append(p+': '+r[:200])
print(len(F),'files sent.',' | '.join(bad) or 'All compile.'); s.close()
