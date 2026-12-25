-- Smoke, dust and spray. What comes off which surface is in Ground.luau; this file only draws it.
-- All emitters come from pools. The cost of smoke is the screen it covers, so there is a budget for that: too much of it near the camera and every tyre gives less.
local S = require(game:GetService("ReplicatedStorage"):WaitForChild("CarKit"):WaitForChild("Config")).S
local Ground = require(script.Parent:WaitForChild("Ground"))
local Smoke = { BUDGET = 26 } -- see cost() below
local clamp = math.clamp
local holder
local pools, size = {}, {}

local function cost(puff) -- how much of the screen one particle a second fills: life times area
	local p, sum = puff.props, 0
	for t = .1, .9, .2 do
		local a, b
		for _, k in p.Size.Keypoints do if k.Time <= t then a = k elseif not b then b = k end end
		local q = a.Value + (b.Value - a.Value) * (t - a.Time) / (b.Time - a.Time)
		sum += q * q / 5
	end
	return sum * (p.Lifetime.Min + p.Lifetime.Max) / 2
end
local function new(name)
	local puff = Ground.PUFFS[name]
	local a = Instance.new("Attachment")
	local e = Instance.new("ParticleEmitter")
	e.Rate, e.LightInfluence, e.SpreadAngle, e.FlipbookLayout, e.FlipbookBlendFrames = 0, 1, Vector2.new(28, 28), Enum.ParticleFlipbookLayout.Grid4x4, true
	e.FlipbookMode, e.Rotation, e.RotSpeed, e.WindAffectsDrag = Enum.ParticleFlipbookMode.OneShot, NumberRange.new(-22, 22), NumberRange.new(-14, 14), true -- turned only a little: the light is painted in from above
	for k, v in puff.props do if k ~= "still" and k ~= "Color" then e[k] = v end end
	if puff.props.still then e.FlipbookMode, e.FlipbookStartRandom, e.FlipbookFramerate = Enum.ParticleFlipbookMode.Loop, true, NumberRange.new(0) end
	e.Color = ColorSequence.new(puff.props.Color)
	e.Parent = a
	a.Parent = holder
	return { a = a, e = e, rate = 0, name = name }
end
local function take(name)
	if not holder then
		holder = Instance.new("Part")
		holder.Name, holder.Anchored, holder.CanCollide, holder.CanQuery, holder.CanTouch, holder.Transparency, holder.Size, holder.CFrame = "CarSmoke", true, false, false, false, 1, Vector3.one * .1, CFrame.identity
		holder.Parent = workspace
	end
	if not size[name] then size[name] = cost(Ground.PUFFS[name]) end
	local p = pools[name]
	return p and table.remove(p) or new(name)
end
local function give(j) -- its last particles live on where they are
	if j.rate ~= 0 then j.rate = 0 j.e.Rate = 0 end
	local p = pools[j.name]
	if not p then p = {} pools[j.name] = p end
	table.insert(p, 1, j)
end

local spent, share = 0, 1
function Smoke.begin(dt) -- once a frame, before the cars
	share += (clamp(Smoke.BUDGET / math.max(spent, .01), .15, 1) - share) * (1 - math.exp(-6 * dt))
	Smoke.spent, Smoke.share = spent, share
	spent = 0
end

local function aim(j, at, dir) j.a.CFrame = CFrame.fromMatrix(at, dir:Cross(math.abs(dir.X) < .9 and Vector3.xAxis or Vector3.zAxis).Unit, dir) end
-- far: 1 close, falling with distance. eye: the camera
function Smoke.car(v, t, far, eye)
	local feel = v.look.feel
	local much = far * (feel and feel.smoke or 1)
	local fwd = v.shown.LookVector
	for n = 1, 4 do
		local w = t[n]
		local own = w.jets
		if not own then own = {} w.jets = own end
		local air = Ground.of(w.surf).air
		if w.air ~= air then for k, j in own do give(j) own[k] = nil end w.air = air end
		for k, q in air do
			local puff = Ground.PUFFS[q[1]]
			local rate = w.on and q[2](w) * puff.most * much or 0
			local j = own[k]
			if rate < .3 then
				if j then give(j) own[k] = nil end
				continue
			end
			if not j then j = take(q[1]) own[k] = j end
			-- off the back of the contact patch, thrown the way the tread runs, dragged along by a sliding car
			local tread = fwd * (w.kx >= 0 and -1 or 1) * clamp(w.long + .25, 0, 1)
			local dir = (w.normal * .55 + tread * .8 + (w.speed > 1 and w.vel.Unit * (w.side * .7) or Vector3.zero)).Unit
			if j.tint ~= v.smoke then j.tint = v.smoke j.e.Color = ColorSequence.new(v.smoke or puff.props.Color) end
			aim(j, w.at + w.normal * .25 - fwd * .5, dir)
			local d = math.max((w.at - eye).Magnitude, 9)
			spent += rate * size[q[1]] / (d * d)
			rate *= share
			if math.abs(j.rate - rate) > .6 or j.rate == 0 then j.rate = rate j.e.Rate = rate end
		end
	end
end

function Smoke.stop(v)
	local t = v.tyre
	if not t then return end
	for n = 1, 4 do if t[n].jets then for k, j in t[n].jets do give(j) t[n].jets[k] = nil end end end
end
return Smoke
