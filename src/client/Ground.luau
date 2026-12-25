-- What each surface throws up and what a tyre leaves on it. A surface is a row in SURFACES, named like the `name` of its row in Config.surfaces.
-- Works for every car. A car's Config row may carry feel = { smoke = 1.3, marks = .8 } to give more or less.
local NS, K, NR, C = NumberSequence.new, NumberSequenceKeypoint.new, NumberRange.new, Color3.fromRGB
local clamp = math.clamp
local ROLL = "rbxassetid://71214511527802" -- 16 moments of a rolling smoke ball, painted by tools/feel_tex.py like the rest
local Ground = {}

-- Things in the air. Every entry is one ParticleEmitter, taken from a pool. `most` = particles a second from one wheel at full strength.
-- pace: how quickly it is thrown from the tyre. Few, big and soft: the cost is the screen they cover, not the number.
Ground.PUFFS = {
	rubber = { most = 20, props = { Texture = ROLL, Lifetime = NR(.4, .85), Speed = NR(3, 9), Drag = 3, Acceleration = Vector3.new(0, 2, 0), Color = C(226, 226, 228),
		Size = NS({ K(0, 1), K(.4, 3.4, .5), K(1, 5.6, 1) }), Transparency = NS({ K(0, .8), K(.15, .5), K(.5, .72), K(1, 1) }) } },
	cloud = { most = 6, props = { Texture = ROLL, Lifetime = NR(1.8, 3.6), Speed = NR(2, 6), Drag = 1.4, Acceleration = Vector3.new(.4, 1.1, 0), Color = C(218, 218, 221),
		Size = NS({ K(0, 2.2), K(.25, 7, 1), K(1, 14, 2.5) }), Transparency = NS({ K(0, .92), K(.12, .6), K(.45, .74), K(1, 1) }) } },
	dust = { most = 12, props = { Texture = ROLL, Lifetime = NR(.9, 2.4), Speed = NR(2, 8), Drag = 1.8, Acceleration = Vector3.new(.4, .6, 0), Color = C(150, 132, 104),
		Size = NS({ K(0, 1.2), K(.3, 5, 1), K(1, 10, 2) }), Transparency = NS({ K(0, .85), K(.15, .62), K(.5, .8), K(1, 1) }) } },
	spray = { most = 26, props = { Texture = "rbxassetid://85297476856741", Lifetime = NR(.3, .8), Speed = NR(7, 18), Drag = 2.4, Acceleration = Vector3.new(0, -14, 0), Color = C(206, 212, 218), still = true,
		Size = NS({ K(0, .8), K(.4, 3.4, .8), K(1, 6, 1) }), Transparency = NS({ K(0, .7), K(.2, .55), K(1, 1) }), Rotation = NR(-20, 20) } },
}

-- Marks. amount(w): 0 to 1, how dark, for a wheel w = { slip, long, side, load, heat, speed, rear } (long, side: share of the slip along and across the tyre).
-- Slip 1 is the edge of grip.
local function skid(w) return clamp((w.slip - .8) * .9, 0, 1) * clamp(w.load * .85, .25, 1) end
local function press(w) return (w.slip > .7 and clamp(w.slip * .5, 0, .6) or 0) + (w.rear and .32 or 0) end
Ground.MARKS = {
	smear = { texture = "rbxassetid://107672321978240", length = 11, wide = 1, color = C(24, 23, 23), amount = function(w) return skid(w) * clamp(w.side * 1.7 + (w.spin and .45 or 0), 0, 1) * .6 end },
	edges = { texture = "rbxassetid://118580282578592", length = 11, wide = 1, color = C(26, 25, 25), amount = function(w) return skid(w) * clamp(1.15 - w.side * 1.3, 0, 1) * .5 end },
	damp = { texture = "rbxassetid://107672321978240", length = 11, wide = 1, color = C(30, 32, 35), amount = function(w) return skid(w) * .3 end },
	rut = { texture = "rbxassetid://119305163216230", length = 7, wide = 1.15, lift = .1, color = C(96, 82, 60), amount = press },
	torn = { texture = "rbxassetid://107672321978240", length = 8, wide = 1.5, lift = .13, color = C(58, 44, 31), amount = function(w) return clamp((w.slip - 1) * .6, 0, .85) end },
}

-- One row per surface. air: { puff, strength(w) }. marks: names from MARKS, two at most.
local function hard(w) return clamp((w.slip - 1.1) * .8, 0, 1) * clamp(w.speed / 4 + w.long * w.slip * .3, 0, 1) end
local function rolling(from, to) return function(w) return clamp((w.speed - from) / (to - from), 0, 1) end end
Ground.SURFACES = {
	road = { heats = true, marks = { "smear", "edges" }, air = { { "rubber", function(w) return hard(w) * (.35 + .65 * w.heat) end }, { "cloud", function(w) return hard(w) * w.heat end } } },
	grass = { marks = { "rut", "torn" }, air = { { "dust", function(w) return rolling(5, 30)(w) * .22 + hard(w) * .5 end } } },
	dirt = { marks = { "rut", "torn" }, air = { { "dust", function(w) return rolling(2, 22)(w) * .5 + hard(w) * .6 end } } },
	wet = { marks = { "damp" }, air = { { "spray", function(w) return clamp(rolling(3, 26)(w) + hard(w) * .5, 0, 1) end } } },
	snow = { marks = { "rut" }, air = { { "spray", function(w) return rolling(3, 26)(w) * .6 + hard(w) * .4 end } } },
	ice = { marks = { "damp" }, air = { { "spray", function(w) return hard(w) * .4 end } } },
}
function Ground.of(surf) return Ground.SURFACES[surf and surf.name or "road"] or Ground.SURFACES.road end
return Ground
