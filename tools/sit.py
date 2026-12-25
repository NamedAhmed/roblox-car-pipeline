"""python tools/sit.py out.jpg Car[:Key=Value,...] ... [view=3]   In Play: sit in each car with those parts on and take the real picture. view 1 chase, 2 bonnet, 3 cockpit"""
import sys,time,os; sys.path.insert(0,'tools'); from studio import Studio; from play import keys; from PIL import Image
s=Studio(); s.limit=40; L=[]; view=int(next((a[5:] for a in sys.argv if a.startswith('view=')),3)); S=lambda c:s.lua(c,'Server').strip(); C=lambda c:s.lua(c,'Client').strip()
S('workspace:SetAttribute("FreeCam",nil) return 1'); C('workspace:SetAttribute("FreeCam",nil) game.Players.LocalPlayer:SetAttribute("FreeCam",nil) return 1')
for i,a in enumerate([a for a in sys.argv[2:] if '=' not in a or ':' in a]):
    car,_,m=a.partition(':'); sets=''.join(f'c:SetAttribute("{"Paint" if k=="Paint" else "Mod_"+k}",{v}) ' for k,v in (q.split('=') for q in m.split(',') if q))
    if S('return tostring(game.Players:GetPlayers()[1].Character.Humanoid.SeatPart~=nil)')=='true': keys(s,'F:80'); time.sleep(2) # out like a player: moving a seated character drags the car
    S(f'local h=game.Players:GetPlayers()[1].Character.Humanoid local c=workspace.Cars["{car}"] {sets} local w=c.Root.Size.X/2+2.2 h.Parent:PivotTo(CFrame.new((c.Root.CFrame*CFrame.new(-w,0,c.Root.CFrame:PointToObjectSpace(c.DriverSeat.Position).Z)).Position*Vector3.new(1,0,1)+Vector3.new(0,3.2,0))) return 1'); time.sleep(.5); keys(s,'F:80'); time.sleep(1.6)
    if i==0:
        for _ in range(view-1): keys(s,'C:60'); time.sleep(.2)
    time.sleep(1.2); f=f'shots/_s{i}.png'
    for _ in range(3):
        r=s.call('screen_capture',capture_id=f'sit{i}{int(time.time())}',datamodel_type='Client') if not hasattr(s,'shot') else s.shot(f,None,None,dm='Client')
        if os.path.exists(f): break
        time.sleep(1)
    if os.path.exists(f): im=Image.open(f).convert('RGB'); L.append(im.resize((900,int(900*im.height/im.width)))); os.remove(f)
    else: print('no picture',car,str(r)[:150])
if L:
    h=L[0].height; o=Image.new('RGB',(1800 if len(L)>1 else 900,h*((len(L)+1)//2)))
    for i,m in enumerate(L): o.paste(m,(i%2*900,i//2*h))
    o.save(sys.argv[1])
s.close()
