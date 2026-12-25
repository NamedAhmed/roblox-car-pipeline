"""python tools/push.py   send src/ to the open Studio place (Edit mode)"""
import os,json
from studio import Studio
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/src/'
F=[] # path parts in the game, class, run context, file
for d,p in (('kit','ReplicatedStorage/CarKit'),('kit/cars','ReplicatedStorage/CarKit/cars'),('kit/styles','ReplicatedStorage/CarKit/styles'),('kit/behaviours','ReplicatedStorage/CarKit/behaviours'),('kit/vehicles','ReplicatedStorage/CarKit/vehicles')):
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
import hashlib
DB=os.path.dirname(os.path.abspath(__file__))+'/../art/pushed.json'; old=json.load(open(DB)) if os.path.exists(DB) and '--all' not in __import__('sys').argv else {}
if old.get('place')!=s.sid: old={'place':s.sid}
todo=[]
for p,k,ctx,f in F: # only what changed since the last push, several files to a call. --all sends everything
    src=open(f,encoding='utf8').read() if f.endswith('.luau') else f; h=hashlib.md5(src.encode()).hexdigest()
    if old.get(p)!=h: todo.append((p,k,ctx,src,h))
def one(p,k,ctx,src): return f'''do local at=game local P=("{p}"):split("/") for i=1,#P-1 do local n=at:FindFirstChild(P[i]) if not n then n=Instance.new("Folder") n.Name=P[i] n.Parent=at end at=n end
local m=at:FindFirstChild(P[#P]) if m and m.ClassName~="{k}" then m:Destroy() m=nil end m=m or Instance.new("{k}") m.Name=P[#P] {'m.RunContext="'+ctx+'"' if ctx else ''} m.Parent=at
local src=[====[{src}]====] game:GetService("ScriptEditorService"):UpdateSourceAsync(m,function() return src end) local ok,e=loadstring(src) if e then table.insert(BAD,"{p}: "..e:sub(1,200)) end end\n'''
while todo:
    part=[]; n=0
    while todo and (not part or n+len(todo[0][3])<90000): part.append(todo.pop(0)); n+=len(part[-1][3])
    r=s.lua('local BAD={}\n'+''.join(one(*q[:4]) for q in part)+'return #BAD==0 and "ok" or table.concat(BAD," | ")').strip()
    if r=='ok': old.update({q[0]:q[4] for q in part})
    else: bad.append(r[:600])
json.dump(old,open(DB,'w'))
print(len(F),'files sent.',' | '.join(bad) or 'All compile.'); s.close()
