"""python tools/enter_fast.py 28 [keep]   28 quick tries at getting into cars, about a minute. Prints only what went wrong. keep: use the running Play"""
import sys,time; sys.path.insert(0,'tools')
from studio import Studio; from play import keys
s=Studio(); s.limit=60
if 'keep' not in sys.argv: s.call('start_stop_play',is_start=False); time.sleep(4); s.call('start_stop_play',is_start=True); time.sleep(12)
D='''local p=game.Players:GetPlayers()[1] local ch=p.Character local h=ch:FindFirstChildOfClass("Humanoid") local r=h.RootPart local w for _,c in workspace.Cars:GetChildren() do for _,x in c:GetChildren() do if x:IsA("Seat") then local k=x:FindFirstChildWhichIsA("JointInstance") or x:FindFirstChild("SeatWeld") if k then w=c.Name.." "..k.ClassName.." act "..tostring(k.Active).." en "..tostring(k.Enabled).." gap "..math.floor((x.Position-r.Position).Magnitude) end end end end
return ("SeatPart %s sit %s y %.1f %s"):format(tostring(h.SeatPart),tostring(h.Sit),r.Position.Y,tostring(w))'''
PLACE='''local p=game.Players:GetPlayers()[1] local r=workspace.Cars["%s"].Root p.Character:PivotTo(CFrame.new(r.Position.X+8,4,r.Position.Z+%d)) return 1'''
FIX=['''local h=game.Players.LocalPlayer.Character:FindFirstChildOfClass("Humanoid") for _,c in workspace.Cars:GetChildren() do for _,x in c:GetChildren() do local k=x:FindFirstChild("SeatWeld") if k then k.Enabled=false k.Enabled=true end end end return 1''',
'''local r=game.Players.LocalPlayer.Character.HumanoidRootPart for _,c in workspace.Cars:GetChildren() do for _,x in c:GetChildren() do local k=x:FindFirstChild("SeatWeld") if k then k.Part1=nil k.Part1=r end end end return 1''',
'''local h=game.Players.LocalPlayer.Character:FindFirstChildOfClass("Humanoid") for _,c in workspace.Cars:GetChildren() do for _,x in c:GetChildren() do if x:IsA("Seat") and x.Occupant==h then x:Sit(h) end end end return 1''']
C=['Basalt','Glasswing','Mirage','Cinder','Vigil','Sandskip','Farside','Brasswick','Fathom','Pudding']
0 and s.lua('task.spawn(function() while true do task.wait(.15+math.random()*.3) local a=os.clock() while os.clock()-a<.05+math.random()*.25 do end end end) return 1','Client')
bad=n=slip=0
for i in range(int(sys.argv[1])):
    j=(i//2)%10; key=['One','Two','Three','Four','Five','Six','Seven','Eight','Nine','Zero'][j]
    if i%2: keys(s,key+':80')
    else: s.lua(PLACE%(C[j],1),'Server'); time.sleep(.4); keys(s,'F:80')
    time.sleep(.5); v=s.lua(D,'Server').strip()
    if 'SeatPart nil' in v: print(i,'not seated by server',v); continue
    c=s.lua(D,'Client').strip(); n+=1
    pr=s.lua('return game.ReplicatedStorage.Probe:Invoke():sub(1,30)','Client').strip(); slip+='SeatPart nil' in c
    if pr.startswith('on foot') or 'Driver' not in v: print('NOT DRIVING',i,pr,v)
    if 'gap 0' not in c and 'gap 1' not in c and 'gap 2' not in c:
        bad+=1; print(i,C[i%10],'\n C',c,'\n S',v,flush=True)
        for q,f in enumerate(FIX):
            print('  fix',q,s.lua(f,'Client').strip()[:80]); time.sleep(.4); c=s.lua(D,'Client').strip(); print('   ',c,flush=True)
            if 'SeatPart nil' not in c: break
    keys(s,'+W wait:350 -W'); s.lua('for _,c in workspace.Cars:GetChildren() do c.Root.AssemblyLinearVelocity=Vector3.zero end return 1','Server'); keys(s,'F:80'); time.sleep(.5)
print(n,'seated',bad,'bad, slips mended',slip); s.close()
