-- Tiny front-wheel drive hatch. Light, darts into corners, and the handbrake swings the tail. Everything not listed is the Coupe's.
return require("../Derive")(require("./Coupe"), .257, {
	name = "Hatch", mass = 720, cg = .42, inertia = { 760, 860, 260 }, rightHand = true,
	wheels = { base = 2.03, front = .62, track = { 1.25, 1.25 } },
	engine = { idle = 950, redline = 7800, launch = 4000, up = 13, lift = 16, drag = 26, inertia = .08, curve = { { 900, 95 }, { 2500, 132 }, { 4800, 152 }, { 6500, 145 }, { 7800, 120 } } },
	gears = { ratio = { 3.3, 2.15, 1.5, 1.15, .93 }, up = 7400, down = 4300 },
	drive = 1,
	brakes = { torque = 2300, hand = 3900 },
	tyres = { grip = 1.22 },
	susp = { spring = { 14500, 9800 }, bump = 1350, rebound = 1850, bar = { 3200, 4200 }, travel = .08, droop = .09, stop = 80000 },
	aero = { drag = .4, down = .15 },
	camera = { distance = 4.7, height = 1.7 },
	styles = { Simcade = { tc = .3, steer = { attack = 5, cross = 9 } } }, -- this car's own touch-ups for one style
})
