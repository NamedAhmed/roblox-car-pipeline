-- Tyre smoke, dust, skid marks and sound for one car: the one you are in.
local Fx = {}
local RS = game:GetService("ReplicatedStorage")
local S = require(RS:WaitForChild("CarKit"):WaitForChild("Config")).S
local SMOKE = "rbxasset://textures/particles/smoke_main.dds"
local NS, K, NR = NumberSequence.new, NumberSequenceKeypoint.new, NumberRange.new
local function make(class, props, parent) local o = Instance.new(class) for k, v in props do o[k] = v end o.Parent = parent return o end
local SOUNDS = { idle = 90128839222187, load = 93634035970897, skid = 124978127809544 }
local holder, speaker
local amp = {}
-- The listener is set in world/build.luau. Never set SoundService.DefaultListenerLocation while the game runs: it freezes a Server Authority client.
local function build()
holder = make("Part", { Name = "CarFx", Anchored = true, CanCollide = false, CanQuery = false, CanTouch = false, Transparency = 1, Size = Vector3.one * .1, CFrame = CFrame.identity }, workspace)
for n = 1, 4 do
	local a = make("Attachment", {}, holder)
	local e = make("ParticleEmitter", { Texture = SMOKE, Rate = 0, Lifetime = NR(.6, 1.6), Speed = NR(1, 4), SpreadAngle = Vector2.new(35, 35), Acceleration = Vector3.new(.5, 2, 0), Drag = 1.5, Rotation = NR(0, 360), RotSpeed = NR(-40, 40),
		Size = NS({ K(0, 1.2), K(1, 8) }), Transparency = NS({ K(0, .86), K(.15, .72), K(1, 1) }), LightInfluence = 1 }, a)
	local l, r = make("Attachment", {}, holder), make("Attachment", {}, holder)
	local t = make("Trail", { Attachment0 = l, Attachment1 = r, Lifetime = 14, MinLength = .5, FaceCamera = false, Color = ColorSequence.new(Color3.fromRGB(12, 12, 13)), Transparency = NS({ K(0, .35), K(.7, .5), K(1, 1) }), LightInfluence = 1, Enabled = false }, holder)
	Fx[n] = { a = a, e = e, l = l, r = r, t = t }
end
speaker = make("AudioEmitter", {}, holder)
for n, id in SOUNDS do
	local p = make("AudioPlayer", { Name = n, Asset = "rbxassetid://" .. id, Looping = true, Volume = 0 }, holder)
	make("Wire", { SourceInstance = p, TargetInstance = speaker }, p)
	amp[n] = p
end
end
function Fx.stop()
	if not holder then return end
	for n = 1, 4 do Fx[n].e.Rate = 0 Fx[n].t.Enabled = false end
	for _, p in amp do p.Volume = 0 p:Stop() end
	Fx.on = false
end
local DUST, WHITE = ColorSequence.new(Color3.fromRGB(134, 118, 92)), ColorSequence.new(Color3.fromRGB(214, 214, 216))
function Fx.update(dt, v, out)
	if not (out and out.con and out.s) then return end
	if not holder then build() end
	if not Fx.on then Fx.on = true for _, p in amp do p:Play() end end
	holder.CFrame = CFrame.new(v.shown.Position)
	local squeal = 0
	for n = 1, 4 do
		local q, f = out.con[n], Fx[n]
		local kind = q.surf and q.surf.name or "road"
		local hard = q.on and math.clamp((q.slip - 1.1) * .8, 0, 1) * math.clamp(math.abs(out.vf) / 4 + math.abs(q.kx) * .3, 0, 1) or 0
		if kind == "road" then squeal = math.max(squeal, hard) end
		if q.on then
			local at = v.shown * v.offset * v.mid[n]
			local p = at - v.shown.UpVector * (v.spec.wheels.radius - v.x[n]) * S
			local side = v.shown.RightVector * .11 * S
			local lift = q.n * .06
			f.a.WorldPosition = p + lift
			f.l.WorldPosition, f.r.WorldPosition = p - side + lift, p + side + lift
		end
		f.t.Enabled = q.on and kind == "road" and hard > .15
		local loose = kind == "grass" or kind == "dirt"
		f.e.Color = loose and DUST or WHITE
		f.e.Rate = q.on and (loose and math.clamp(math.abs(out.vf) * 1.2, 0, 30) or hard > .3 and hard * 34) or 0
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
