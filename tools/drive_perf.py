"""python tools/drive_perf.py [Car]   In Play: 20 seconds of hard driving, frame times by the second and what the slow frames had in common"""
import sys,time; sys.path.insert(0,'tools'); from studio import Studio; from play import keys
s=Studio(); s.limit=60; car=(sys.argv+['Mirage'])[1]
s.lua(f'local h=game.Players:GetPlayers()[1].Character.Humanoid local c=workspace.Cars["{car}"] local w=c.Root.Size.X/2+2.2 h.Parent:PivotTo(CFrame.new((c.Root.CFrame*CFrame.new(-w,0,1)).Position*Vector3.new(1,0,1)+Vector3.new(0,3.2,0))) return 1','Server'); time.sleep(.5); keys(s,'F:80'); time.sleep(1.8)
s.lua('''_G.log={} _G.con=game:GetService("RunService").RenderStepped:Connect(function(dt) table.insert(_G.log,dt*1000) end) return 1''','Client')
keys(s,'+W wait:3500 +D wait:900 -D +Space wait:500 -Space wait:1500 +A wait:1200 -A wait:2500 +S wait:900 -S +D wait:1500 -D wait:2500 -W')
print(s.lua('''_G.con:Disconnect() local L=_G.log table.sort(L) local n=#L local t=0 for _,x in L do t+=x end local sl=0 for _,x in L do if x>25 then sl+=1 end end
return ("%d frames, mean %.1f ms (%.0f fps), 95%% %.1f, 99%% %.1f, worst %.0f ms, over 25 ms: %d"):format(n,t/n,1000*n/t,L[math.ceil(n*.95)],L[math.ceil(n*.99)],L[n],sl)''','Client')); print(s.lua('return game.ReplicatedStorage.Probe:Invoke()','Client')[:100]); s.close()
