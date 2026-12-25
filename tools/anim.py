"""python tools/anim.py out.jpg Car [out]   In Play: walks up, gets in (or out) with F and catches the movement at set moments on one strip"""
import sys,time,os,threading; sys.path.insert(0,'tools'); from studio import Studio; from play import keys; from PIL import Image
car=sys.argv[2]; out=len(sys.argv)>3; s=Studio(); s.limit=40; L=[]
# slow motion by script: People.Slow stretches the timeline so that slow pictures still land on the right pose
s.lua('workspace:SetAttribute("SlowPeople",9) return 1','Server'); s.lua('workspace:SetAttribute("FreeCam",true) return 1','Client')
if not out:
    s.lua(f'local h=game.Players:GetPlayers()[1].Character.Humanoid h.Sit=false task.wait(.5) local c=workspace.Cars["{car}"] local w=c.Root.Size.X/2+4 h.Parent:PivotTo(CFrame.lookAlong((c.Root.CFrame*CFrame.new(-w,0,3)).Position*Vector3.new(1,0,1)+Vector3.new(0,3.2,0),c.Root.CFrame.LookVector)) return 1','Server'); time.sleep(.6)
a=[float(q) for q in s.lua(f'local r=workspace.Cars["{car}"].Root.CFrame local a=(r*CFrame.new(-10,3.4,-5)).Position local b=(r*CFrame.new(-2.4,.9,.6)).Position return ("%.2f,%.2f,%.2f,%.2f,%.2f,%.2f"):format(a.X,a.Y,a.Z,b.X,b.Y,b.Z)','Server').strip().split(',')]
keys(s,'F:60'); t0=time.time()
for i in range(8):
    f=f'shots/_a{i}.png'; s.shot(f,a[:3],a[3:],dm='Client')
    if os.path.exists(f): L.append((time.time()-t0,Image.open(f).convert('RGB').resize((640,int(640*.62))))); os.remove(f)
    time.sleep(max(0,1.45*(i+1)-(time.time()-t0)))
s.lua('workspace:SetAttribute("SlowPeople",nil) return 1','Server'); s.lua('workspace:SetAttribute("FreeCam",nil) return 1','Client'); s.close()
o=Image.new('RGB',(2560,2*L[0][1].height))
for i,(t,m) in enumerate(L): o.paste(m,(i%4*640,i//4*m.height))
o.save(sys.argv[1]); print(['%.1f'%t for t,_ in L])
