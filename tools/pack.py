"""python tools/pack.py skyline   (Edit) get every texture set of a car packed by Roblox, one at a time, because it refuses more than a few a minute and then draws the part matte"""
import sys,time
from studio import Studio
F='local n=0 for _,l in game:GetService("LogService"):GetLogHistory() do if l.message:find("Failed to upload TexturePack") then n+=1 end end '
def model(name):
    s=Studio(); G=f'local U,L={{}},{{}} for _,p in game.ReplicatedStorage.CarBodies["{name}"]:GetChildren() do local a=p:FindFirstChildOfClass("SurfaceAppearance") if a and a.RoughnessMap~="" then local k=a.ColorMap..a.RoughnessMap..a.AlphaMode.Name if not U[k] then U[k]={{}} L[#L+1]=k end table.insert(U[k],a) end end '
    n=int(s.lua(G+'return #L')); wait=6
    for i in range(1,n+1):
        for t in range(6):
            r=s.lua(F+'local before=n '+G+f'local a=U[L[{i}]][1] local w=a.Parent a.Parent=nil local r=a.RoughnessMap a.RoughnessMap="" task.wait(.1) a.RoughnessMap=r a.Parent=w local hold=w:Clone() hold.Name="PackProbe" hold.CFrame=CFrame.new(0,-60,0) hold.Parent=workspace task.wait({wait}) hold:Destroy() '+F.replace('local n','n')+f'if n>before then return "refused" end for q=2,#U[L[{i}]] do local o=U[L[{i}]][q] local c=a:Clone() c.Color=o.Color c.Parent=o.Parent o:Destroy() end return "ok "..w.Name')
            print(i,'/',n,r[:80],flush=True)
            if 'ok' in r: break
            time.sleep(25*(t+1))
    s.close()
if __name__=='__main__': model(sys.argv[1])
