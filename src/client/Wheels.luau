-- What every tyre is doing, for any car near you: v.tyre. Your own car gives exact numbers. Other cars are worked out from how they move
-- and from the wheel speeds in their Root attributes, because this device does not simulate them.
-- v.tyre = { live, speed (m/s), rpm, gas, gear, slip (the worst), rough, [1 to 4] = { on, at, normal, vel, surf, slip, long, side, spin, load, heat, rear } }
local RS = game:GetService("ReplicatedStorage")
local Config, Sim = require(RS:WaitForChild("CarKit"):WaitForChild("Config")), require(RS:WaitForChild("Simulation"))
local S = Config.S
local Wheels = {}
local ray = RaycastParams.new()
ray.CollisionGroup = "WheelRay"
local clamp, abs = math.clamp, math.abs

local function width(v) -- of the tyre, in studs, measured on the model
	local big
	for _, p in v.model:GetChildren() do if p.Name == "Wheel_RL" and (not big or p.Size.Y > big.Size.Y) then big = p end end
	return big and clamp(math.min(big.Size.X, big.Size.Y, big.Size.Z), .15 * S, .4 * S) or .22 * S
end
local function fresh(v)
	local t = { wide = width(v), slip = 0, rough = 0, rpm = 0, gas = 0, gear = 1, speed = 0, wait = 0, since = 9 }
	for n = 1, 4 do t[n] = { on = false, at = Vector3.zero, normal = Vector3.yAxis, vel = Vector3.zero, slip = 0, long = 0, side = 0, load = 1, heat = 0, speed = 0, rear = n > 2, grip = 1, w = 0 } end
	v.tyre = t
	return t
end

-- every: seconds between looks at a car that is not simulated here
function Wheels.read(dt, v, every)
	local t = v.tyre or fresh(v)
	local out, spec, cf, root = Sim.out[v.root], v.spec, v.shown, v.root
	if not cf then return t end
	-- Sim.out stays behind when this device stops simulating a car, so trust it only while its numbers keep changing
	if out and out.s and out.s ~= t.last then t.last, t.since = out.s, 0 else t.since += dt end
	t.live = out ~= nil and out.con ~= nil and t.since < .25
	t.wait -= dt
	local look = not t.live and t.wait <= 0
	if look then t.wait = every end
	local s = t.live and out.s or look and Sim.read(root, v.car:GetAttribute("Spec"))
	if s then t.rpm, t.gas, t.gear, t.steer = s.rpm, s.gas, s.gear, s.delta end
	t.speed = root.AssemblyLinearVelocity.Magnitude / S
	t.slip, t.rough = 0, 0
	local up, base = cf.UpVector, cf * v.offset
	for n = 1, 4 do
		local w = t[n]
		local hub = base * v.mid[n]
		w.at = hub - up * (spec.wheels.radius - v.x[n]) * S
		w.vel = root:GetVelocityAtPosition(w.at) / S
		if t.live then
			local q = out.con[n]
			w.on, w.load = q.on, q.load / q.stat
			if q.on then w.normal, w.surf = q.n, q.surf end
			w.kx, w.ky, w.slip, w.w = q.kx, q.ky, q.slip, q.spin
		else
			if look then
				if s then w.w = s["w" .. n] end
				local hit = workspace:Raycast(hub, up * -(spec.wheels.radius + spec.susp.droop + .05) * S, ray)
				w.on = hit ~= nil
				if hit then w.normal, w.surf = hit.Normal, hit.Instance:HasTag("Wet") and Config.wet or Config.surfaces[hit.Material] or Config.road end
				w.load = 1 + clamp(v.x[n] / spec.susp.travel, -1, 1) * .6
			end
			local a = n < 3 and t.steer or 0
			local f = cf.LookVector * math.cos(a) + cf.RightVector * math.sin(a)
			local vl, vt = w.vel:Dot(f), w.vel:Dot(f:Cross(up))
			local den = math.max(abs(vl), 1.5)
			w.kx, w.ky = (w.w * spec.wheels.radius - vl) / den / spec.tyres.peakX, vt / den / (n < 3 and spec.tyres.peakF or spec.tyres.peakR)
			w.slip = w.on and math.sqrt(w.kx * w.kx + w.ky * w.ky) or 0
		end
		local all = abs(w.kx) + abs(w.ky) + 1e-3
		w.long, w.side, w.spin = abs(w.kx) / all, abs(w.ky) / all, w.kx * (w.w < 0 and -1 or 1) > 1.4
		w.speed = w.vel.Magnitude
		-- rubber warms up over most of a second of hard sliding, and cools over a few
		local work = w.on and clamp((w.slip - 1) * .6, 0, 1) * clamp(w.speed / 5 + w.long, 0, 1) or 0
		w.heat = clamp(w.heat + (work * 1.5 - .32) * dt, 0, 1)
		if w.on then t.slip, t.rough = math.max(t.slip, w.slip), math.max(t.rough, w.surf and w.surf.rough or 0) end
	end
	return t
end
return Wheels
