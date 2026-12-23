"""python tools/look.py name car ex ey ez lx ly lz [fov]   In Play: photograph a car from a spot measured from the car itself (studs, front is -Z)."""
import sys
from studio import Studio
from PIL import Image
import os
a=sys.argv; n,car=a[1:3]; e=','.join(a[3:6]); l=','.join(a[6:9]); fov=a[9] if len(a)>9 else '45'
s=Studio()
s.lua(f'''workspace:SetAttribute("FreeCam",true) local c=workspace.CurrentCamera local RS=game:GetService("RunService") pcall(function() RS:UnbindFromRenderStep("Look") end)
RS:BindToRenderStep("Look",3000,function() local b=workspace.CarVisuals:FindFirstChild("{car}") if not b then return end local m=b.Body.CFrame c.CFrame=CFrame.lookAt(m*Vector3.new({e}),m*Vector3.new({l})) c.FieldOfView={fov} end)''','Client')
import time; time.sleep(.6); f=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+f'/shots/{n}.png'; r=s.shot(f,dm='Client')
s.lua('game:GetService("RunService"):UnbindFromRenderStep("Look") workspace:SetAttribute("FreeCam",nil)','Client'); s.close()
if r==f: im=Image.open(f).convert('RGB'); im.thumbnail((1400,1400)); im.save(f[:-3]+'jpg',quality=86); os.remove(f); print(f[:-3]+'jpg')
else: print(r)
