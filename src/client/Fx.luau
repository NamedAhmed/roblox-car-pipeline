-- Sound for one car: the one you are in. Smoke, dust and marks are in Smoke, Skids and Ground, run by systems/Tyres.
local Fx = {}
local RS = game:GetService("ReplicatedStorage")
local S = require(RS:WaitForChild("CarKit"):WaitForChild("Config")).S
local function make(class, props, parent) local o = Instance.new(class) for k, v in props do o[k] = v end o.Parent = parent return o end
local SOUNDS = { idle = 90128839222187, load = 93634035970897, skid = 124978127809544 }
local holder, speaker
local amp = {}
-- The listener is set in world/build.luau. Never set SoundService.DefaultListenerLocation while the game runs: it freezes a Server Authority client.
local function build()
holder = make("Part", { Name = "CarFx", Anchored = true, CanCollide = false, CanQuery = false, CanTouch = false, Transparency = 1, Size = Vector3.one * .1, CFrame = CFrame.identity }, workspace)
speaker = make("AudioEmitter", {}, holder)
for n, id in SOUNDS do
	local p = make("AudioPlayer", { Name = n, Asset = "rbxassetid://" .. id, Looping = true, Volume = 0 }, holder)
	make("Wire", { SourceInstance = p, TargetInstance = speaker }, p)
	amp[n] = p
end
end
function Fx.stop()
	if not holder then return end
	for _, p in amp do p.Volume = 0 p:Stop() end
	Fx.on = false
end
function Fx.update(dt, v, out)
	if not (out and out.con and out.s) then return end
	if not holder then build() end
	if not Fx.on then Fx.on = true for _, p in amp do p:Play() end end
	holder.CFrame = CFrame.new(v.shown.Position)
	local squeal = 0
	for n = 1, 4 do
		local q = out.con[n]
		local kind = q.surf and q.surf.name or "road"
		local hard = q.on and math.clamp((q.slip - 1.1) * .8, 0, 1) * math.clamp(math.abs(out.vf) / 4 + math.abs(q.kx) * .3, 0, 1) or 0
		if kind == "road" then squeal = math.max(squeal, hard) end
	end
	local s, e = out.s, v.spec.engine
	local rev = math.clamp(s.rpm / e.redline, 0, 1.05)
	local a = 1 - math.exp(-14 * dt)
	Fx.gas = (Fx.gas or 0) + (s.gas - (Fx.gas or 0)) * a
	amp.idle.PlaybackSpeed = .6 + rev * 1.15 amp.idle.Volume = .5 * (1 - .4 * Fx.gas)
	amp.load.PlaybackSpeed = .5 + rev * 1.05 amp.load.Volume = .08 + .6 * Fx.gas * (.4 + .6 * rev)
	Fx.sq = (Fx.sq or 0) + (squeal * math.clamp(math.abs(out.vf) / 8, 0, 1) - (Fx.sq or 0)) * a
	amp.skid.Volume = .35 * Fx.sq amp.skid.PlaybackSpeed = .85 + math.abs(out.vf) * .005
end
return Fx
