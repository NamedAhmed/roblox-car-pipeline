# one Studio turn for the sound system:  python tools/turn.py Sound "bash tools/snd_test.sh"
P='return game.ReplicatedStorage.SoundProbe:Invoke()'
# listen to what actually reaches the ears and keep the loudest sample
MIX='local l for _,d in game:GetDescendants() do local ok=pcall(function() if d:IsA("AudioListener") then l=d end end) end if not l then return "no listener found" end local a=Instance.new("AudioAnalyzer") a.SpectrumEnabled=false a.Parent=workspace local w=Instance.new("Wire") w.SourceInstance,w.TargetInstance,w.Parent=l,a,a local max,rms=0,0 game:GetService("RunService").Heartbeat:Connect(function() max=math.max(max,a.PeakLevel) rms=math.max(rms,a.RmsLevel) workspace:SetAttribute("mix",("peak %.2f rms %.2f"):format(max,rms)) end) return "listening "..l:GetFullName()'
M='return workspace:GetAttribute("mix")'
CAR='workspace.Cars.Skyline'
python tools/push.py && python tools/play.py start sleep=14 "keys=One:80" sleep=3 state "lua=$MIX" "lua=$P" sleep=2 "lua=$M" \
 "keys=+W wait:2500" "lua=$P" state "keys=wait:2500" "lua=$P" "lua=$M" "keys=-W wait:150" "lua=$P" "keys=+A +W +Space wait:700" "lua=$P" "keys=-Space -A -W wait:300" state \
 "server=$CAR:SetAttribute('Horn',true) $CAR:SetAttribute('Blink',3) $CAR:SetAttribute('Wipers',2) $CAR:SetAttribute('Lights',2) $CAR:SetAttribute('Open_WindowFL',1)" sleep=1 "lua=$P" \
 "server=$CAR:SetAttribute('Horn',false) $CAR:SetAttribute('Blink',0) $CAR:SetAttribute('Wipers',0) $CAR:SetAttribute('Open_DoorFL',1)" sleep=1 "server=$CAR:SetAttribute('Open_DoorFL',0) $CAR:SetAttribute('Broken_WindowFR',true)" \
 "keys=C:80" sleep=1 "lua=$P" "keys=+W wait:3000 -W" "server=local r=$CAR.Root r.AssemblyLinearVelocity=Vector3.zero" sleep=1 \
 "lua=local B=game.ReplicatedStorage.SoundProbe for _,n in {'crash','glass','panel','knock','pop','blowoff','bootOpen','bootClose','bonnetClose','doorOpen','doorClose','tick','clunk'} do B:Invoke('play',n,9) task.wait(.25) end return B:Invoke()" \
 "lua=$M" "keys=F:80" sleep=3 "lua=$P" state log stop
