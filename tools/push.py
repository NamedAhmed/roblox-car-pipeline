"""python tools/push.py   send src/ to the open Studio place (Edit mode)"""
import os,json
from studio import Studio
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/src/'
F=[] # path parts in the game, class, run context, file
for d,p in (('kit','ReplicatedStorage/CarKit'),('kit/styles','ReplicatedStorage/CarKit/styles'),('kit/behaviours','ReplicatedStorage/CarKit/behaviours'),('kit/vehicles','ReplicatedStorage/CarKit/vehicles')):
    F+=[(p+'/'+f[:-5],'ModuleScript','',R+d+'/'+f) for f in sorted(os.listdir(R+d)) if f.endswith('.luau')]
F.append(('ReplicatedStorage/Simulation','ModuleScript','',R+'sim/Simulation.luau'))
F+=[('ReplicatedStorage/Simulation/Client','Script','Client','require(script.Parent).Start()'),('ReplicatedStorage/Simulation/Server','Script','Server','require(script.Parent).Start()')]
F+=[('StarterPlayer/StarterPlayerScripts/Cars/'+f.split('.')[0],'LocalScript' if '.client.' in f else 'ModuleScript','',R+'client/'+f) for f in sorted(os.listdir(R+'client')) if f.endswith('.luau')]
for side,p in(('client','StarterPlayer/StarterPlayerScripts/Cars/systems'),('server','ServerScriptService/CarSystems')): # one file per system, loaded by Main and Garage
    F+=[(p+'/'+f[:-5],'ModuleScript','',R+side+'/systems/'+f) for f in sorted(os.listdir(R+side+'/systems')) if f.endswith('.luau')]
F+=[('ServerScriptService/'+f.split('.')[0],'Script','',R+'server/'+f) for f in sorted(os.listdir(R+'server')) if f.endswith('.luau')]
s=Studio(); bad=[]
# modules that no longer exist in src/ must not linger in the place
s.lua('local keep={'+','.join('["'+p+'"]=true' for p,*_ in F)+'''} for _,r in {{"ReplicatedStorage/CarKit",game.ReplicatedStorage:FindFirstChild("CarKit")},{"StarterPlayer/StarterPlayerScripts/Cars",game.StarterPlayer.StarterPlayerScripts:FindFirstChild("Cars")},{"ServerScriptService/CarSystems",game.ServerScriptService:FindFirstChild("CarSystems")}} do if r[2] then for _,m in r[2]:GetDescendants() do if m:IsA("LuaSourceContainer") then local p=m.Name local a=m.Parent while a~=r[2] do p=a.Name.."/"..p a=a.Parent end if not keep[r[1].."/"..p] then m:Destroy() end end end end end''')
for p,k,ctx,f in F:
    src=open(f,encoding='utf8').read() if f.endswith('.luau') else f
    r=s.lua(f'''local at=game local P=("{p}"):split("/") for i=1,#P-1 do local n=at:FindFirstChild(P[i]) if not n then n=Instance.new("Folder") n.Name=P[i] n.Parent=at end at=n end
local m=at:FindFirstChild(P[#P]) if m and m.ClassName~="{k}" then m:Destroy() m=nil end m=m or Instance.new("{k}") m.Name=P[#P] {'m.RunContext="'+ctx+'"' if ctx else ''} m.Parent=at
local src=[====[{src}]====] game:GetService("ScriptEditorService"):UpdateSourceAsync(m,function() return src end) local ok,e=loadstring(src) return e or "ok"''').strip()
    if r!='ok': bad.append(p+': '+r[:200])
print(len(F),'files sent.',' | '.join(bad) or 'All compile.'); s.close()
