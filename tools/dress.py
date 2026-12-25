"""python tools/dress.py out.jpg Car:Key=Value,... x4   In Play: puts parts on up to four cars and pictures each from the front corner (or Car@back)"""
import sys,subprocess; sys.path.insert(0,'tools'); from studio import Studio
s=Studio(); a=[]
for q in sys.argv[2:]:
    n,_,m=q.partition(':'); n,_,where=n.partition('@'); f=-1 if where!='back' else 1
    sets=''.join(f'c:SetAttribute("{"Paint" if k=="Paint" else "Mod_"+k}",{v}) ' for k,v in (x.split('=') for x in m.split(';') if x))
    a.append(s.lua(f'local c=workspace.Cars["{n}"] {sets} local r=c.Root local z=r.Size.Z*.95+3 local b=(r.CFrame*CFrame.new(-7.5,4.6,{f}*z)).Position local p=r.Position+Vector3.new(0,.4,0) return ("%.1f,%.1f,%.1f>%.1f,%.1f,%.1f"):format(b.X,b.Y,b.Z,p.X,p.Y,p.Z)','Server').strip())
s.lua('workspace.CurrentCamera.CameraType=Enum.CameraType.Scriptable workspace.CurrentCamera.CFrame=workspace.Cars.Mirage.Root.CFrame+Vector3.new(0,30,0) return 1','Client')
import time; time.sleep(1.5); s.close(); subprocess.run([sys.executable,'tools/look.py',sys.argv[1],*a])
