"""python tools/test/features.py [trunk flip damage weather seats]   In Play: checks the per-car features with real keys. About a minute for all of them"""
import sys,time; sys.path.insert(0,'tools'); from studio import Studio; from play import keys
s=Studio(); s.limit=60; want=sys.argv[1:] or ['seats','trunk','flip','damage','weather']
S=lambda c:s.lua(c,'Server').strip(); C=lambda c:s.lua(c,'Client').strip()
ME='local p=game.Players:GetPlayers()[1] local ch=p.Character '
def stand(car,expr): return S(ME+f'local r=workspace.Cars["{car}"].Root ch:PivotTo(CFrame.new((r.CFrame*{expr})*Vector3.new(1,0,1)+Vector3.new(0,4,0))) return 1')
if 'seats' in want: print('seats:',S('local o={} for _,c in workspace.Cars:GetChildren() do local n,r=0,0 for _,x in c:GetChildren() do if x:IsA("Seat") then if x:GetAttribute("Kind")=="ride" then r+=1 else n+=1 end end end table.insert(o,("%s %d+%d"):format(c.Name,n,r)) end return table.concat(o,", ")'))
if 'trunk' in want:
    for car,z in (('Mirage',11),('Basalt',-13),('Vigil',14)):
        stand(car,f'Vector3.new(0,0,{z})'); time.sleep(.7); near=C('return game.Players.LocalPlayer.PlayerGui.CarHud:FindFirstChildWhichIsA("TextLabel",true).Text')
        keys(s,'F:80'); time.sleep(1.1)
        a=S(f'local c=workspace.Cars["{car}"] return tostring(c:GetAttribute("TrunkOpen")).." lid "..tostring(c:GetAttribute("Open_Boot") or c:GetAttribute("Open_Bonnet")).." slot1 "..tostring(c:GetAttribute("Trunk1"))')
        b=C('local g=game.Players.LocalPlayer.PlayerGui.TrunkPanel local n=0 for _,x in g:GetDescendants() do if x:IsA("TextButton") then n+=1 end end return tostring(g.Enabled).." "..n.." slots"')
        C(f'game.ReplicatedStorage.Trunk:FireServer(workspace.Cars["{car}"],"take",1) return 1'); time.sleep(.4)
        d=S(ME+'local t={} for _,x in p.Backpack:GetChildren() do table.insert(t,x.Name) end return table.concat(t,",")')
        S(ME+'local t=p.Backpack:FindFirstChildOfClass("Tool") if t then ch.Humanoid:EquipTool(t) end return 1'); time.sleep(.3); C(f'game.ReplicatedStorage.Trunk:FireServer(workspace.Cars["{car}"],"put",2) return 1'); time.sleep(.4)
        e=S(f'return tostring(workspace.Cars["{car}"]:GetAttribute("Trunk2"))'); keys(s,'F:80'); time.sleep(.5)
        print('trunk',car,'| hint:',near,'| open',a,'| panel',b,'| took:',d,'| put back in 2:',e,'| shut:',S(f'return tostring(workspace.Cars["{car}"]:GetAttribute("TrunkOpen"))'))
if 'flip' in want:
    for car,roll in (('Pudding',180),('Basalt',90),('Farside',180)):
        S(f'local r=workspace.Cars["{car}"].Root r.Anchored=false r:SetAttribute("quiet",0) r.CFrame=CFrame.new(({ {"Pudding":0,"Basalt":40,"Farside":-50}[car] }),8,200)*CFrame.Angles(0,0,math.rad({roll})) r.AssemblyLinearVelocity=Vector3.zero return 1'); time.sleep(2.2)
        up=S(f'return ("%.2f"):format(workspace.Cars["{car}"].Root.CFrame.UpVector.Y)')
        S(ME+f'local r=workspace.Cars["{car}"].Root ch:PivotTo(CFrame.new(r.Position.X+{10 if car=="Farside" else 7},4,r.Position.Z)) return 1'); time.sleep(.6); hint=C('return game.Players.LocalPlayer.PlayerGui.CarHud:FindFirstChildWhichIsA("TextLabel",true).Text')
        S(f'local r=workspace.Cars["{car}"].Root local a=os.clock() workspace:SetAttribute("FlipT",nil) task.spawn(function() while os.clock()-a<9 do task.wait() if r.CFrame.UpVector.Y>.95 then workspace:SetAttribute("FlipT",os.clock()-a) break end end end) return 1')
        keys(s,'F:7000'); time.sleep(.6)
        print('flip',car,'up was',up,'| hint:',hint,'| upright after',S('return tostring(workspace:GetAttribute("FlipT"))'),'s, now',S(f'return ("%.2f y %.1f"):format(workspace.Cars["{car}"].Root.CFrame.UpVector.Y,workspace.Cars["{car}"].Root.Position.Y)'))
if 'damage' in want:
    for kmh in (8,15,30,50):
        S(f'game.ReplicatedStorage.DamageCall:Invoke("repair",workspace.Cars.Mirage) local r=workspace.Cars.Mirage.Root r.Anchored=false local t=workspace.Cars.Cinder.Root t.Anchored=false t.CFrame=CFrame.new(0,3,150)*CFrame.Angles(0,math.rad(90),0) r.CFrame=CFrame.new(0,3,164) task.wait(.5) r.AssemblyLinearVelocity=r.CFrame.LookVector*{kmh/3.6*3.57*1.15} return 1')
        time.sleep(3.2 if kmh<20 else 2); print('damage',kmh,'km/h into Cinder:',S('local o={} for _,n in {"Mirage","Cinder"} do local t={} for k,v in workspace.Cars[n]:GetAttributes() do if k:find("^Harm_") or k=="Dents" then table.insert(t,k:gsub("Harm_","").."="..tostring(v)) end end table.sort(t) table.insert(o,n..": "..table.concat(t," ")) end return table.concat(o," | ")'))
if 'weather' in want:
    for w in ('snow','rain'):
        S(f'workspace:SetAttribute("Weather","{w}") for _,c in workspace.Cars:GetChildren() do c:SetAttribute("Mud",{.0 if w=="snow" else .8}) end return 1'); time.sleep(1); print(w,S('return tostring(workspace.Cars.Basalt:GetAttribute("Snow"))'))
print(s.call('get_console_output')[-600:]); s.close()
