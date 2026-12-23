"""python tools/drift.py name [hold=8] [cam=behind|side|top|none]   In Play, seated: puts your car on the pad, holds a powered slide with real keys, prints frame cost, then takes shots/name.jpg while sliding and shots/name_marks.jpg after."""
import sys,time,os
from studio import Studio
from play import keys
from PIL import Image
a=[x for x in sys.argv[1:] if '=' not in x]; o=dict(x.split('=') for x in sys.argv[1:] if '=' in x); name=a[0]; hold=float(o.get('hold',8)); cam=o.get('cam','none')
MEASURE='''local RS,St=game:GetService("RunService"),game:GetService("Stats") local t,g,c,mg={},0,0,0 local e=os.clock()+%s
while os.clock()<e do t[#t+1]=RS.RenderStepped:Wait() local q=St.RenderGPUFrameTime*1000 g+=q mg=math.max(mg,q) c+=St.RenderCPUFrameTime*1000 end table.sort(t) local s=0 for _,v in t do s+=v end
return ("%%.0f fps, slowest 1%%%% %%.1f ms, gpu %%.2f ms (worst %%.2f), cpu %%.2f ms, %%d draws | "):format(#t/s,t[math.ceil(#t*.99)]*1000,g/#t,mg,c/#t,St.SceneDrawcallCount)..game.ReplicatedStorage.Probe:Invoke()..(game.ReplicatedStorage:FindFirstChild("ProbeFeel") and "\\n          "..game.ReplicatedStorage.ProbeFeel:Invoke() or "")'''
CAMS={'behind':'m*Vector3.new(0,3,18),m*Vector3.new(0,1,0)','side':'m*Vector3.new(26,5,12),m*Vector3.new(0,1,6)','top':'m.Position+Vector3.new(30,45,30),m.Position'}
s=Studio(); s.limit=100
def shot(n):
    f=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+f'/shots/{n}.png'; r=s.shot(f,dm='Client')
    if r==f: im=Image.open(f).convert('RGB'); im.thumbnail((1400,1400)); im.save(f[:-3]+'jpg',quality=86); os.remove(f)
    print(n,r==f)
def look(expr): s.lua(f'''workspace:SetAttribute("FreeCam",true) local c=workspace.CurrentCamera local RS=game:GetService("RunService") pcall(function() RS:UnbindFromRenderStep("Look") end)
RS:BindToRenderStep("Look",3000,function() local m=workspace.CarVisuals.Skyline.Body.CFrame c.CFrame=CFrame.lookAt({expr}) c.FieldOfView=55 end)''','Client')
at=o.get('at','40,2,150')
s.lua(f'local r=workspace.Cars.Skyline.Root r.CFrame=CFrame.new({at}) r.AssemblyLinearVelocity=Vector3.zero r.AssemblyAngularVelocity=Vector3.zero','Server')
time.sleep(1.5); print('parked  ',s.lua(MEASURE%2,'Client')[:900])
keys(s,'+W:1500 +D:350 +Space:450 -Space:300')
time.sleep(max(0,hold-4)); print('sliding ',s.lua(MEASURE%4,'Client')[:900])
if o.get('chase'): shot(name+'_chase')
if cam!='none': look(CAMS[cam]); time.sleep(.5); print('outside ',s.lua(MEASURE%2,'Client')[:900]); shot(name)
keys(s,'-W:50 -D:50 +S:900 -S:50')
if cam!='none':
    look(CAMS['top']); time.sleep(float(o.get('wait',4))); shot(name+'_marks')
    s.lua('game:GetService("RunService"):UnbindFromRenderStep("Look") workspace:SetAttribute("FreeCam",nil)','Client')
s.close()
