"""python tools/drive.py CARKEY=Id ... [styles=A,B]   In Play: drives each car in each style with real key presses and prints what it did.
e.g. python tools/drive.py One=Skyline Four=Hatch styles=Fury,Simcade,Arcade"""
import sys,time; from studio import Studio; from play import keys
s=Studio(); s.limit=100
styles=['Fury','Simcade','Arcade','Sim','Cinematic']; cars=[]
for a in sys.argv[1:]:
    k,v=a.split('=')
    if k=='styles': styles=v.split(',')
    else: cars.append((k,v))
WATCH='''local r=workspace.Cars["%s"].Root local S=3.57 local e=os.clock()+%f local t0,top,slide,up,h,yaw,resim=os.clock(),0,0,1,nil,0,0 local h100
local RS=game:GetService("RunService") local n,worst=0,0 local p0=r.Position local miss,back=0,0 local c1=RS.Misprediction:Connect(function() miss+=1 end) local c2=RS.Rollback:Connect(function() back+=1 end) workspace:SetAttribute("Drive","")
task.spawn(function() while os.clock()<e do local dt=RS.RenderStepped:Wait() n+=1 worst=math.max(worst,dt) local v=r.AssemblyLinearVelocity local sp=v.Magnitude/S*3.6 top=math.max(top,sp) if not h100 and sp>=100 then h100=os.clock()-t0 end up=math.min(up,r.CFrame.UpVector.Y)
 if sp>25 then local lv=r.CFrame:VectorToObjectSpace(v) slide=math.max(slide,math.deg(math.abs(math.atan2(lv.X,-lv.Z)))) end end c1:Disconnect() c2:Disconnect()
 workspace:SetAttribute("Drive",("top %%.0f km/h, 100 after %%s s, slide %%.0f deg, lowest up %%.2f, went %%.0f m, ends %%.0f km/h, %%d mispredictions, %%d rollbacks, %%.0f fps worst %%.0f ms"):format(top,h100 and ("%%.2f"):format(h100) or "-",slide,up,(r.Position-p0).Magnitude/S,r.AssemblyLinearVelocity.Magnitude/S*3.6,miss,back,n/%f,worst*1000)) end) return "ok"'''
def do(car,name,seq,sec):
    s.lua(WATCH%(car,sec,sec),'Client'); keys(s,seq); t=time.time()
    while time.time()-t<sec+3:
        r=s.lua('return workspace:GetAttribute("Drive")','Client').strip()
        if r: break
        time.sleep(.4)
    print('  %-9s %s'%(name,r),flush=True)
PUT='local r=workspace.Cars["%s"].Root r.CFrame=CFrame.new(0,r.Position.Y+.3,390) r.AssemblyLinearVelocity=Vector3.zero r.AssemblyAngularVelocity=Vector3.zero return "ok"'
AWAY='for i,c in workspace.Cars:GetChildren() do if c.Name~="%s" and math.abs(c.Root.Position.X)<14 then c.Root.CFrame+=Vector3.new(20*i+20,1,0) end end return "ok"'
still=open(__file__.replace('drive.py','still.luau')).read()
for k,car in cars:
    keys(s,k+':80'); time.sleep(1.5); s.lua(AWAY%car,'Server')
    for st in styles:
        for _ in range(6):
            now=s.lua('return (workspace.Cars["%s"].Root:GetAttribute("Style") or "Simcade")'%car,'Client').strip()
            if now==st: break
            keys(s,'N:80'); time.sleep(.6)
        s.lua(PUT%car,'Server'); keys(s,'Space:1200'); time.sleep(.3); print(car,now,'' if now==st else 'WRONG STYLE, wanted '+st); 
        do(car,'launch','+W wait:4500 -W +S wait:1800 -S',7)
        s.lua(PUT%car,'Server'); keys(s,'Space:1200')
        do(car,'handbrake','+W wait:2600 +A wait:200 +Space wait:500 -Space wait:500 -A wait:900 -W +S wait:1500 -S',7)
        s.lua(PUT%car,'Server'); keys(s,'Space:1500'); time.sleep(2); print('  still    ',s.lua(still,'Client').strip().split(' | camera')[0],flush=True)
s.close()
