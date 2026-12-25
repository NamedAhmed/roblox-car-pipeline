"""python tools/phone.py out.jpg [device ...]   In Play: gets into a car by tapping the touch actions, drives, opens the customise panel, pictures of each. Puts Studio's own screen back afterwards"""
import sys,time,os; sys.path.insert(0,'tools'); from studio import Studio; from PIL import Image
s=Studio(); s.limit=40; C=lambda c:s.lua(c,'Client').strip(); S=lambda c:s.lua(c,'Server').strip(); L=[]
D='local v=game:GetService("StudioDeviceSimulatorService") '
was=C(D+'return tostring(v:GetDeviceAsync())'); q=C('return tostring(settings().Rendering.QualityLevel.Value)')
def snap(n):
    f=f'shots/_p{n}.png'; s.shot(f,None,None,dm='Client')
    if os.path.exists(f): L.append(Image.open(f).convert('RGB')); os.remove(f)
tap=lambda n,on:C(f'local p=game.Players.LocalPlayer for _,d in p:GetDescendants() do if d.Name=="{n}" and d:IsA("InputAction") then d:WaitForChild("Touch"):Fire({on}) return "ok" end end return "no action {n}"')
try:
    for n,dev in enumerate(sys.argv[2:] or ['iphone_16']):
        print(dev,C(D+f'v:SetDeviceAsync("{dev}") task.wait(1.5) return tostring(game:GetService("UserInputService").PreferredInput).." "..tostring(workspace.CurrentCamera.ViewportSize)'))
        S('local h=game.Players:GetPlayers()[1].Character.Humanoid h.Sit=false task.wait(.4) local c=workspace.Cars.Mirage local w=c.Root.Size.X/2+2.2 h.Parent:PivotTo(CFrame.new((c.Root.CFrame*CFrame.new(-w,0,1)).Position*Vector3.new(1,0,1)+Vector3.new(0,3.2,0))) return 1'); time.sleep(.8); snap(f'{n}a')
        print('door',tap('Door','true')); time.sleep(.1); tap('Door','false'); time.sleep(1.8)
        print('gas',tap('Throttle','1')); time.sleep(2.2); print(C('return game.ReplicatedStorage.Probe:Invoke()')[:70]); snap(f'{n}b'); tap('Throttle','0'); tap('Brake','1'); time.sleep(1.4); tap('Brake','0')
        tap('Mods','true'); time.sleep(.1); tap('Mods','false'); time.sleep(.7); snap(f'{n}c'); tap('Mods','true'); time.sleep(.1); tap('Mods','false')
finally:
    print('back to',was,C(D+f'if "{was}"=="default" then v:StopSimulationAsync() else v:SetDeviceAsync("{was}") end task.wait(.5) return tostring(v:GetDeviceAsync()).." quality "..tostring(settings().Rendering.QualityLevel.Value)'),'was',q); s.close()
h=430; L=[m.resize((int(m.width*h/m.height),h)) for m in L]; W=max(sum(m.width for m in L[i:i+3]) for i in range(0,len(L),3)); o=Image.new('RGB',(W,h*((len(L)+2)//3)))
for i in range(0,len(L),3):
    x=0
    for m in L[i:i+3]: o.paste(m,(x,i//3*h)); x+=m.width
o.save(sys.argv[1])
