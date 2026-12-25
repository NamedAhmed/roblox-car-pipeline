"""python tools/eye.py out.jpg Car ...   In Play: what the driver of each car sees (up to four)"""
import sys,subprocess; sys.path.insert(0,'tools'); from studio import Studio
s=Studio(); a=[]
for n in sys.argv[2:]:
    a.append(s.lua(f'local Config=require(game.ReplicatedStorage.CarKit.Config) local Sim=require(game.ReplicatedStorage.Simulation) local c=workspace.Cars["{n}"] local l=Config.byId[c:GetAttribute("Look")] local k,sh=Config.fit(Sim.specs[l.spec],l) local e=l.seat*k+Vector3.new(0,3.05*k,-.2) local r=c.Root.CFrame*CFrame.new(sh) local a=r*e local b=r*(e+Vector3.new(0,-.25,-1)) return ("%.2f,%.2f,%.2f>%.2f,%.2f,%.2f"):format(a.X,a.Y,a.Z,b.X,b.Y,b.Z)','Client').strip())
s.close(); subprocess.run([sys.executable,'tools/look.py',sys.argv[1],*a])
