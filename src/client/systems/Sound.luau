-- All car sound, made on each device from what it can see: engines, tyres, wind, knocks, crashes, doors, indicators and horns.
-- The listener is set in world/build.luau. Never set SoundService.DefaultListenerLocation while the game runs: it freezes a Server Authority client.
local RS, RunService = game:GetService("ReplicatedStorage"), game:GetService("RunService")
local Voice = require(RS:WaitForChild("CarKit"):WaitForChild("Voice")) -- what each car sounds like, from its own numbers
local Sound = { popped = {} } -- popped: functions called with each car whose exhaust bangs
local S -- studs in one metre
local api
local NR, clamp, random = NumberRange.new, math.clamp, math.random

-- loops: id, loop region in seconds. The first three are the sound the owner likes; their code below is unchanged.
local LOOPS = {
	hum = { 90128839222187 }, -- the second bank of cylinders, a little out of step with the first
	idle = { 90128839222187 }, load = { 93634035970897 }, skid = { 124978127809544 },
	off = { 93634035970897 }, -- the load loop again, lower and darker, for a closed throttle at speed
	motor = { 9116979725, NR(1, 2.8) }, -- electric cars
	whine = { 9116979725, NR(1, 2.8) }, horn = { 9120382911, NR(.25, 1.35) },
	gravel = { 9120075324, NR(3.6, 4.7) }, grass = { 9114518077, NR(.15, 1.15) },
	wind = { 9119412790, NR(.5, 8.5) },
	boost = { 9116495977, NR(.8, 2.8) }, window = { 9125348371, NR(1, 2.6) },
}
-- one-shots: id, from, to (seconds in the file), volume at full strength, pitch
local SHOTS = {
	doorOpen = { 9113204879, 0, .6, 1.4, 1 }, doorClose = { 9113204104, .85, 1.5, 1, 1 },
	bootOpen = { 9113205744, 1.35, 1.9, .9, 1 }, bootClose = { 9113205744, 4.35, 5, 1, 1 },
	bonnetOpen = { 9113205744, 2.95, 3.5, .8, .85 }, bonnetClose = { 9112956639, .55, 1.3, 1.6, 1 },
	tick = { 9120089728, 0, .2, .8, 1.15 }, 
	clunk = { 9116545245, .98, 1.35, .45, 1.25 }, pop = { 9113852344, 0, .28, .4, .9 }, blowoff = { 9113046025, 0, .55, .7, 1.1 },
	knock = { 9126155918, 0, .45, .55, .8 }, 
	crash1 = { 9120387061, .5, 1.1, .9, 1.15 }, crash2 = { 9120368953, 0, .9, 1, 1 }, crash3 = { 9116546593, .1, 2.6, 1.3, .9 },
	glass = { 9114592716, .3, 1.7, 1.3, 1 }, panel = { 9120387061, 1.7, 2.3, .8, 1.35 }, 
}

local folder
local voices, shots, live = {}, {}, {} -- by drawn car, by sound name, playing one-shots
local cabin, open, own = false, 0, nil

local function make(class, props, parent) local o = Instance.new(class) for k, v in props do o[k] = v end o.Parent = parent return o end
local function wire(a, b) make("Wire", { SourceInstance = a, TargetInstance = b }, b) end
local function speaker(name)
	local part = make("Part", { Name = name, Anchored = true, CanCollide = false, CanQuery = false, CanTouch = false, Transparency = 1, Size = Vector3.one * .1 }, folder)
	local emitter = make("AudioEmitter", {}, part)
	local filter = make("AudioFilter", { FilterType = Enum.AudioFilterType.Lowpass12dB, Frequency = 22000, Q = .7, Bypass = true }, part)
	wire(filter, emitter)
	return part, emitter, filter
end

-- duller with the windows up: a car's own noises only a little, everything else much more
local function muffle(filter, mine)
	local base = mine and 5000 or 1100
	local shut = cabin and open < .98
	filter.Bypass = not shut
	if shut then filter.Frequency = base * (22000 / base) ^ open end
end
local function outside() return cabin and .55 + .45 * open or 1 end

---- one-shots
local function slot(name)
	local list = shots[name]
	if not list then list = { n = 0 } shots[name] = list end
	for _, s in list do if type(s) == "table" and not s.busy then return s end end
	if #list >= 3 then list.n = list.n % 3 + 1 return list[list.n] end
	local def = SHOTS[name]
	local part, emitter, filter = speaker("Shot_" .. name)
	local s = { part = part, emitter = emitter, filter = filter, def = def }
	s.player = make("AudioPlayer", { Asset = "rbxassetid://" .. def[1], PlaybackRegion = NR(def[2], def[3]) }, part)
	s.direct = make("Wire", { SourceInstance = s.player, TargetInstance = filter }, filter)
	table.insert(list, s)
	return s
end
local function shot(name, at, volume, pitch, mine)
	local s = slot(name)
	local def = s.def
	s.part.Position = at
	muffle(s.filter, mine)
	s.volume = def[4] * volume * (mine and 1 or outside())
	s.player.Volume = s.volume
	s.player.PlaybackSpeed = def[5] * (pitch or 1) * (.96 + random() * .08)
	s.player.TimePosition = def[2]
	s.player:Play()
	s.busy, s.age, s.len = true, 0, (def[3] - def[2]) / s.player.PlaybackSpeed
	if not table.find(live, s) then table.insert(live, s) end
end
-- cut regions are faded out so the end never clicks
local function runShots(dt)
	for i = #live, 1, -1 do
		local s = live[i]
		s.age += dt
		local left = s.len - s.age
		if left <= 0 then s.player:Stop() s.busy = false table.remove(live, i)
		elseif left < .1 then s.player.Volume = s.volume * left / .1 end
	end
end

local lastHit = {} -- name -> time and place, so two callers reporting one crash make one sound
-- For other features. name: crash, glass, panel, knock, clunk, pop, doorOpen, doorClose ... at: a position or a part.
-- strength: 1 = one bullet, 10 = a 50 km/h crash.
function Sound.play(name, at, strength)
	if not folder then return end
	if typeof(at) == "Instance" then at = at:IsA("Attachment") and at.WorldPosition or at.Position end
	if typeof(at) ~= "Vector3" then return end
	strength = strength or 5
	local volume = clamp(.25 + strength / 13, 0, 1)
	if name == "crash" then name = strength < 3 and "crash1" or strength < 8 and "crash2" or "crash3"
	end
	if not SHOTS[name] then return end
	local now, was = os.clock(), lastHit[name]
	if was and now - was[1] < .15 and (was[2] - at).Magnitude < 12 then return end
	lastHit[name] = { now, at }
	if (at - workspace.CurrentCamera.CFrame.Position).Magnitude > 900 then return end
	shot(name, at, volume, nil, false)
end

---- one car
local function loop(voice, name)
	local p = voice.loops[name]
	if p then return p end
	local def = LOOPS[name]
	p = make("AudioPlayer", { Name = name, Asset = "rbxassetid://" .. def[1], Looping = true, Volume = 0 }, voice.part)
	if def[2] then p.LoopRegion = def[2] p.TimePosition = def[2].Min end
	local into = voice.filter
	if name == "idle" or name == "load" or name == "hum" then into = voice.eq elseif name == "off" then into = voice.dark end
	wire(p, into)
	voice.loops[name] = p
	return p
end
-- a silent loop is stopped, so it costs nothing
local function set(voice, name, volume, speed)
	local p = voice.loops[name]
	if volume < .004 then
		if p and p.IsPlaying then p.Volume = 0 p:Stop() end
		return
	end
	p = p or loop(voice, name)
	p.Volume = volume
	if speed then p.PlaybackSpeed = speed end
	if not p.IsPlaying then p:Play() end
end

local PARTS = { "DoorFL", "DoorFR", "DoorRL", "DoorRR", "Boot", "Bonnet", "WindowFL", "WindowFR", "WindowRL", "WindowRR" }
local OPENKEY, BROKENKEY = {}, {}
for _, n in PARTS do OPENKEY[n] = "Open_" .. n end
local GLASS = { "WindowFL", "WindowFR", "WindowRL", "WindowRR", "Windscreen", "WindowBack", "HeadL", "HeadR", "TailL", "TailR", "MirrorL", "MirrorR" }
for _, n in GLASS do BROKENKEY[n] = "Broken_" .. n end

local List = require(RS.CarKit:WaitForChild("ModList"))
local function fitted(v) -- what the car file says, plus what the driver bolted on
	local own = type(v.look.sound) == "table" and table.clone(v.look.sound) or {}
	local function on(key) local x = v.car:GetAttribute("Mod_" .. key) return x and List.byKey[key].byId[x] end
	local e, b, h, t = on("Exhaust"), on("Backfire"), on("Horn"), on("Turbo")
	if e and e.open then own.exhaust = clamp((own.exhaust or Voice.of(v.spec, own).open) + e.open, 0, 1.1) end
	if b then own.pops = b.pops end
	if h then own.horn = h.pitch end
	if t then own.turbo = true end
	return own
end
local function newVoice(v)
	local part, emitter, filter = speaker("Car_" .. v.car.Name)
	local c = Voice.of(v.spec, fitted(v))
	local eq = make("AudioEqualizer", { LowGain = c.eq[1], MidGain = c.eq[2], HighGain = c.eq[3] }, part)
	local dark = make("AudioEqualizer", { LowGain = c.eq[1] + 2, MidGain = c.eq[2] - 5, HighGain = c.eq[3] - 20 }, part)
	wire(eq, filter) wire(dark, filter)
	return { v = v, c = c, part = part, emitter = emitter, filter = filter, eq = eq, dark = dark, loops = {}, gas = 0, sq = 0, shift = 0, spool = 0, wobble = random() * 100, t = 0,
		parts = {}, tickT = 0, pops = 0, popT = 0, knockT = 0, crashT = 1, was = 0 }
end
local function drop(v)
	local voice = voices[v]
	if voice then voice.part:Destroy() voices[v] = nil end
end

local where = {} -- per driving style: which attribute holds each number we need from a car that is not ours
local function read(voice, key)
	local style = api.Sim.style(voice.v.root)
	local w = where[style]
	if not w then w = {} where[style] = w for _, k in { "rpm", "gas", "gear", "boost" } do local name, axis, by = api.Sim.slot(style, k) w[k] = name and { name, axis, by } end end
	local at = w[key] and voice.v.root:GetAttribute(w[key][1])
	return at and at[w[key][2]] * w[key][3] or 0
end

-- wheel compression in metres and body velocity tell of knocks, landings and crashes, the same way for every car
local function hits(dt, voice, vel, pos, mine)
	local v = voice.v
	local lag = voice.lag
	if not lag or (pos - voice.pos).Magnitude > 4 + vel.Magnitude * dt * 3 or v.root:GetAttribute("resetWas") then voice.lag, voice.pos, voice.crashT = vel, pos, .5 voice.x = nil return end
	voice.pos = pos
	local d = vel - lag
	voice.lag = lag:Lerp(vel, 1 - math.exp(-12 * dt))
	voice.crashT = math.max(0, voice.crashT - dt)
	voice.knockT = math.max(0, voice.knockT - dt)
	local flat = Vector3.new(d.X, 0, d.Z).Magnitude
	if flat > 13 and voice.crashT == 0 then
		voice.crashT = .45
		Sound.play("crash", pos, flat / 5)
	end
	if d.Y > 9 and lag.Y < -6 and voice.knockT == 0 then
		voice.knockT = .4
		shot("knock", pos, clamp(d.Y / 30, .3, 1), .9, mine)
	end
	local x = voice.x
	if not x then voice.x = { v.x[1], v.x[2], v.x[3], v.x[4] } return end
	for n = 1, 4 do
		local rate = (v.x[n] - x[n]) / math.max(dt, 1e-3)
		x[n] = v.x[n]
		if rate > 1.1 and voice.knockT == 0 and vel.Magnitude > 10 then
			voice.knockT = .3
			shot("knock", pos, clamp((rate - .8) * .25, .1, .6), 1.25, mine)
		end
	end
end

-- doors, boot, bonnet and windows: follow what is drawn when the body has that part, else what the server says
local function openings(voice, pos, mine)
	local v, was = voice.v, voice.parts
	local motor = 0
	for _, name in PARTS do
		local h = v.moving[name]
		local now = h and h.now or v.car:GetAttribute(OPENKEY[name]) or 0
		local old = was[name]
		was[name] = now
		if old and now ~= old then
			if name:find("^Window") then motor = 1 voice.motorT = .12
			else
				local kind = name == "Boot" and "boot" or name == "Bonnet" and "bonnet" or "door"
				if old <= .03 and now > .03 then shot(kind .. "Open", pos, 1, nil, mine)
				elseif old > .03 and now <= .03 then shot(kind .. "Close", pos, 1, nil, mine) end
			end
		end
	end
	return motor
end

local function update(dt, voice, mine, out, dist)
	local v, c = voice.v, voice.c
	local root, car = v.root, v.car
	local cf = v.shown or root.CFrame
	local pos = cf.Position
	voice.part.Position = pos
	voice.t += dt
	local seat = car:FindFirstChild("DriverSeat")
	local engine = car:GetAttribute("Engine")
	local on = engine ~= false and (mine or engine == true or (seat and seat.Occupant ~= nil) or root:GetAttribute("bot") == true)
	local vel = root.Anchored and Vector3.zero or root.AssemblyLinearVelocity
	local speed = vel.Magnitude
	local vf = vel:Dot(cf.LookVector) / S

	local s = mine and out and out.s
	local rpm, gas, gear, boost
	if s then rpm, gas, gear, boost = s.rpm, s.gas, s.gear, s.boost or 0
	else rpm, gas, gear, boost = read(voice, "rpm"), read(voice, "gas"), read(voice, "gear"), read(voice, "boost") end
	local e = v.spec.engine
	local rev = clamp((on and rpm or 0) / e.redline, 0, 1.05)
	local a = 1 - math.exp(-14 * dt)
	local before = voice.gas
	voice.gas += (gas - voice.gas) * a

	if voice.gear and gear ~= voice.gear and on then
		if gear > 0 and voice.gear > 0 then
			voice.shift = 1
			if dist < 60 then shot("clunk", pos, gear > voice.gear and 1 or .6, nil, mine) end
		end
	end
	voice.gear = gear
	voice.shift = math.max(0, voice.shift - dt / .2)

	local far = mine and 1 or outside()
	muffle(voice.filter, mine)

	-- engine
	local level = on and c.volume * far * (1 - .4 * voice.shift) or 0
	local calm = 1 - rev * .7
 -- every number below comes from kit/Voice
	local lump = c.lump
	local wob = math.noise(voice.t * 5.3, voice.wobble) * calm * lump
	local beat = math.sin(voice.t * (6 + rev * 30) * math.pi) * lump * calm * calm -- you can count a big single at idle, never a twelve
	local pitch = c.pitch * (1 + wob * .022 - .035 * voice.shift)
	local climb = c.climb
	level *= 1 + math.noise(voice.t * 8.1, voice.wobble + 7) * .12 * calm + beat * .1
	-- working hard: loaded engines get rough and bright, an engine on the limiter stutters
	local limit = rev > .985 and voice.gas > .6 and math.sin(voice.t * 75) > 0 and .45 or 1
	level *= limit
	voice.level = level
	if c.electric then
		set(voice, "motor", (.03 + .16 * voice.gas + .08 * rev) * level, .35 + rev * 2.4)
		set(voice, "hum", .1 * level * voice.gas, .5 + rev * .4)
	else
		local pull = Voice.pull(c, rev)
		set(voice, "idle", .5 * (1 - .4 * voice.gas) * level, (.6 + rev * 1.15 * climb) * pitch)
		set(voice, "load", (.08 + .62 * voice.gas * pull) * level, (.5 + rev * 1.05 * climb) * pitch)
		set(voice, "off", .3 * (1 - voice.gas) * clamp((rev - .25) * 1.6, 0, 1) * level, (.36 + rev * .8 * climb) * pitch)
		if c.cylinders >= 8 then set(voice, "hum", .22 * (.5 + .5 * voice.gas) * level, (.6 + rev * 1.15 * climb) * pitch * .502) end -- an octave below: the burble
		voice.eq.HighGain = c.eq[3] + voice.gas * 4 * c.open
		if c.blower then set(voice, "motor", .07 * voice.gas * (.3 + rev) * level, .9 + rev * 2) end
	end

	if on and (c.turbo or v.spec.boost) then
		local want = voice.gas * clamp((rev - .35) * 2.2, 0, 1)
		voice.spool += (want - voice.spool) * (1 - math.exp(-(want > voice.spool and 2.5 or 7) * dt))
		set(voice, "whine", .09 * voice.spool ^ 1.5 * level, (.8 + voice.spool * .9 + rev * .3))
		if before > .5 and voice.gas <= .5 and voice.peak and voice.peak > .55 then shot("blowoff", pos, voice.peak * far, nil, mine) voice.peak = 0 end
		voice.peak = math.max(voice.spool, (voice.peak or 0) - dt * 1.5)
	end
	-- overrun: lift off at high revs and the exhaust crackles, now and then
	if c.pops and on and before > .45 and voice.gas <= .45 and rev > .6 and random() < .6 then voice.pops, voice.popT = random(2, 5), .08 end
	if voice.pops > 0 then
		if voice.gas > .55 then voice.pops = 0 end
		voice.popT -= dt
		if voice.popT <= 0 then
			voice.pops -= 1 voice.popT = .05 + random() * .2
			for _, fn in Sound.popped do fn(v) end
			shot("pop", pos - cf.LookVector * (2 * S), (.4 + random() * .6) * far, .85 + random() * .35, mine)
		end
	end
	local boosting = voice.boost and boost < voice.boost - 1e-5
	if boost ~= voice.boost then voice.boostT = boosting and .1 or 0 end
	voice.boost = boost
	voice.boostT = math.max(0, (voice.boostT or 0) - dt)
	set(voice, "boost", voice.boostT > 0 and .9 * far or 0, 1.2)

	-- tyres
	local squeal, gravel, grass, grounded = 0, 0, 0, 0
	if mine and out and out.con then
		for n = 1, 4 do
			local q = out.con[n]
			if q.on then
				grounded += 1
				local kind = q.surf and q.surf.name or "road"
				if kind == "road" then squeal = math.max(squeal, clamp((q.slip - 1.1) * .8, 0, 1) * clamp(math.abs(out.vf) / 4 + math.abs(q.kx) * .3, 0, 1))
				elseif kind == "dirt" then gravel += .25
				elseif kind == "grass" then grass += .25 end
			end
		end
		squeal *= clamp(math.abs(out.vf) / 8, 0, 1)
	elseif speed > 8 then -- others: only the sideways slide is known
		squeal = clamp((math.abs(vel:Dot(cf.RightVector)) / S - 2.5) / 5, 0, 1)
	end
	voice.sq += (squeal - voice.sq) * a
	set(voice, "skid", .35 * voice.sq * far, (.85 + math.abs(vf) * .005) * c.tyre)
	local roll = clamp(speed / S / 14, 0, 1)
	set(voice, "gravel", .75 * gravel * roll * far, .75 + speed / S * .012)
	set(voice, "grass", 1.6 * grass * roll * far, .7 + speed / S * .008)
	local rush = mine and clamp((speed / S - 9) / 45, 0, 1) or 0
	set(voice, "wind", 1.5 * c.body * rush ^ 1.3 * (cabin and .35 + .65 * open or 1), .75 + rush * .55)

	local horn = car:GetAttribute("Horn") == true
	set(voice, "horn", horn and 1.6 * far or 0, c.horn)

	if dist < 250 then
		local motor = openings(voice, pos, mine)
		voice.motorT = math.max(0, (voice.motorT or 0) - dt)
		set(voice, "window", (motor == 1 or voice.motorT > 0) and 3 * (mine and 1 or far) or 0, 1)
		hits(dt, voice, vel, pos, mine)
	end

	-- indicator tick, from your own seat
	local blink = car:GetAttribute("Blink") or 0
	if blink > 0 and mine then
		voice.tickT -= dt
		if voice.tickT <= 0 then
			voice.tickT = .38
			voice.tock = not voice.tock
			shot("tick", pos, 1, voice.tock and .82 or 1, true)
		end
	else voice.tickT, voice.tock = 0, false end

end

local ranked, dists = {}, {}
local function closer(a, b) return dists[a] < dists[b] end
local since = 1
function Sound.update(dt, mine, out)
	own = mine
	cabin = mine ~= nil and api.Chase.inside()
	open = 0
	if mine then
		for _, n in PARTS do if n ~= "Boot" and n ~= "Bonnet" then open = math.max(open, mine.car:GetAttribute(OPENKEY[n]) or 0) end end
		for n = 1, 6 do if mine.car:GetAttribute(BROKENKEY[GLASS[n]]) then open = 1 end end
	end
	local eye = workspace.CurrentCamera.CFrame.Position
	since += dt
	if since > .25 or (mine and not voices[mine]) then
		since = 0
		table.clear(ranked) table.clear(dists)
		for _, v in api.Visual.cars do
			table.insert(ranked, v)
			dists[v] = v == mine and -1 or (v.root.Position - eye).Magnitude
		end
		table.sort(ranked, closer)
		for i, v in ranked do
			-- the nearest four have every layer, the next three only what set() is asked for from far off
			if i <= 4 and dists[v] < 600 then voices[v] = voices[v] or newVoice(v) voices[v].thin = false
			elseif i <= 7 and dists[v] < 500 then voices[v] = voices[v] or newVoice(v) voices[v].thin = true
			else drop(v) end
		end
	end
	for v, voice in voices do
		if api.Visual.cars[v.root] ~= v then drop(v) continue end
		local dist = (v.root.Position - eye).Magnitude
		if voice.thin then
			-- far car: engine note and horn only
			local seat = v.car:FindFirstChild("DriverSeat")
			local on = v.car:GetAttribute("Engine") ~= false and (v.car:GetAttribute("Engine") or seat and seat.Occupant or v.root:GetAttribute("bot"))
			voice.part.Position = v.root.Position
			local rev = clamp(read(voice, "rpm") / v.spec.engine.redline, 0, 1.05)
			muffle(voice.filter, false)
			for name, p in voice.loops do if name ~= "load" and name ~= "horn" and p.IsPlaying then p.Volume = 0 p:Stop() end end
			set(voice, "load", on and .4 * voice.c.volume * outside() or 0, (.5 + rev * 1.05 * voice.c.climb) * voice.c.pitch)
			set(voice, "horn", v.car:GetAttribute("Horn") and 1.6 * outside() or 0, voice.c.horn)
			voice.lag, voice.gear = nil, nil
		else
			update(dt, voice, v == mine, out, dist)
		end
	end
	runShots(dt)
end

local heard = {}
local function near(v) return (v.root.Position - workspace.CurrentCamera.CFrame.Position).Magnitude < 250 end
function Sound.add(v)
	heard[v] = v.car.AttributeChanged:Connect(function(name)
		if name == "Mod_Exhaust" or name == "Mod_Backfire" or name == "Mod_Horn" or name == "Mod_Turbo" then
			local voice = voices[v]
			if voice then
				voice.c = Voice.of(v.spec, fitted(v))
				voice.eq.LowGain, voice.eq.MidGain = voice.c.eq[1], voice.c.eq[2]
			end
		end
		local value = v.car:GetAttribute(name)
		if value == true and name:sub(1, 7) == "Broken_" then
			local part = name:sub(8)
			Sound.play(BROKENKEY[part] and "glass" or "panel", v.root.Position, 6)
		end
	end)
end
function Sound.remove(v)
	if heard[v] then heard[v]:Disconnect() heard[v] = nil end
	drop(v)
end

function Sound.start(a)
	api = a
	S = a.Config.S
	folder = make("Folder", { Name = "CarSound" }, workspace)
	-- load every one-shot now, so the first crash is not silent
	for name in SHOTS do slot(name) end
	-- Studio only: tools/play.py has its own copy of modules, so it asks through this
	if RunService:IsStudio() then
		local probe = make("BindableFunction", { Name = "SoundProbe" }, RS)
		probe.OnInvoke = function(cmd, name, strength)
			if cmd == "play" then Sound.play(name, workspace.CurrentCamera.CFrame.Position + workspace.CurrentCamera.CFrame.LookVector * 15, strength) return "ok" end
			local o = {}
			for v, voice in voices do
				local t = {}
				for n, p in voice.loops do if p.IsPlaying then table.insert(t, ("%s %.3f x%.2f%s"):format(n, p.Volume, p.PlaybackSpeed, p.IsReady and "" or " NOTREADY")) end end
				table.sort(t)
				table.insert(o, ("%s%s: %s"):format(v.car.Name, voice.thin and " thin" or "", table.concat(t, ", ")))
			end
			local bad, n = {}, 0
			for name, list in shots do for _, s in list do if type(s) == "table" then n += 1 if not (s.player.IsReady and s.player.TimeLength > 0) then table.insert(bad, name) end end end end
			table.insert(o, ("cabin %s open %.1f | one-shot players %d, live %d, not loaded: %s"):format(tostring(cabin), open, n, #live, table.concat(bad, " ")))
			return table.concat(o, "\n")
		end
	end
end
return Sound
