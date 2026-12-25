-- Big V8, rear-wheel drive. Lazy to turn in, then the back steps out on the throttle and stays there. Everything not listed is the Coupe's.
return require("../Derive")(require("./Coupe"), .324, {
	name = "Muscle", mass = 1640, cg = .52, inertia = { 2600, 2850, 720 },
	wheels = { base = 2.75, front = .56, track = { 1.53, 1.53 } },
	engine = { idle = 750, redline = 5900, launch = 2600, up = 7, lift = 10, inertia = .2, curve = { { 700, 390 }, { 1800, 510 }, { 3200, 560 }, { 4600, 500 }, { 5900, 390 } } },
	gears = { ratio = { 2.8, 1.95, 1.4, 1.05, .84 }, final = 3.1, up = 5600, down = 2900, time = .18 },
	drive = 0,
	tyres = { grip = 1.2 },
	susp = { spring = { 25500, 26000 }, bar = { 7000, 4200 } },
	aero = { drag = .62, down = .25 },
	camera = { distance = 6.9, height = 1.75 },
	styles = { Simcade = { tc = .18, steer = { attack = 3.6 } }, Sim = { tyres = { rear = 1.07 } } },
})
