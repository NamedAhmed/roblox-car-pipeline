"""python tools/enter.py [rounds] [keep]   Gets into every car on foot with F and then with its number key, presses W, gets out. Prints every try that did not work.
Starts its own Play unless you say keep."""
import sys,time; from studio import Studio; from play import keys
R=int(sys.argv[1]) if len(sys.argv)>1 else 1
s=Studio(); s.limit=60
if 'keep' not in sys.argv: s.call('start_stop_play',is_start=False); time.sleep(4); s.call('start_stop_play',is_start=True); time.sleep(16)
CARS=[('Basalt','One'),('Glasswing','Two'),('Mirage','Three'),('Cinder','Four'),('Vigil','Five'),('Sandskip','Six'),('Farside','Seven'),('Brasswick','Eight'),('Fathom','Nine'),('Pudding','Zero')]
SV='''local p=game.Players:GetPlayers()[1] local h=p.Character and p.Character:FindFirstChildOfClass("Humanoid") local q=h and h.SeatPart return (q and q.Parent.Name.."/"..q.Name or "foot").." "..tostring(h and h.Health)'''
CL='''local r=game.ReplicatedStorage.Probe:Invoke() local h=game.Players.LocalPlayer.Character:FindFirstChildOfClass("Humanoid") return r:sub(1,60).." || seat "..(h.SeatPart and h.SeatPart.Parent.Name or "none").." cam "..workspace.CurrentCamera.CameraType.Name'''
PLACE='''local p=game.Players:GetPlayers()[1] local c=workspace.Cars["%s"] local r=c.Root local Kit=game.ReplicatedStorage.CarKit local q=c:FindFirstChild("DriverSeat") local at=r.CFrame:PointToObjectSpace(q.Position)
local side=at.X>0 and 1 or -1 p.Character:PivotTo(CFrame.new((r.CFrame*CFrame.new(side*%f,0,at.Z)).Position.X,4,(r.CFrame*CFrame.new(side*%f,0,at.Z)).Position.Z)) return "ok"'''
bad=n=0
def check(how,car,key):
    global bad,n
    n+=1; t=time.time()
    while time.time()-t<1.6:
        sv=s.lua(SV,'Server').strip()
        if sv.startswith(car+'/Driver'): break
    lag=time.time()-t
    while True:
        cl=s.lua(CL,'Client').strip()
        if cl.startswith(car) or time.time()-t>4: break
    lag2=time.time()-t
    p='return workspace.Cars["%s"].Root.Position'%car
    a=s.lua('local r=workspace.Cars["%s"].Root local a=r.Position workspace:SetAttribute("P0",a) return "ok"'%car,'Server'); keys(s,'+W wait:900 -W')
    d=float(s.lua('return (workspace.Cars["%s"].Root.Position-workspace:GetAttribute("P0")).Magnitude'%car,'Server'))
    ok=sv.startswith(car+'/Driver') and cl.startswith(car) and d>3
    if not ok: bad+=1
    print('ok ' if ok else 'BAD',how,car,'server %.1fs client %.1fs'%(lag,lag2),'moved %.0f'%d,'' if ok else sv+' | '+cl,flush=True)
    s.lua('local c=workspace.Cars["%s"].Root c.AssemblyLinearVelocity=Vector3.zero return 1'%car,'Server')
    if sv!='foot 100': keys(s,'F:80'); time.sleep(.9)
    out=s.lua(SV,'Server').strip()
    if not out.startswith('foot'): print('BAD get out',car,out); bad+=1
for r in range(R):
    for car,key in CARS:
        s.lua(PLACE%(car,6+r,6+r),'Server'); time.sleep(.7); keys(s,'F:%d'%(80-25*r)); check('F  ',car,key)
        keys(s,key+':80'); check('key',car,key)
print(n,'tries,',bad,'bad'); s.close()
