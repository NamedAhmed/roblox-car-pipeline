-- Four-door pickup, four-wheel drive with more at the back. Tall, soft and heavy: it leans and squats, and grass or dirt hardly bothers it. Everything not listed is the Coupe's.
return require("../Derive")(require("./Coupe"), .354, {
	name = "Truck", mass = 1950, cg = .62, inertia = { 3500, 3700, 1000 },
	wheels = { base = 2.99, front = .55, track = { 1.46, 1.46 } },
	engine = { idle = 750, redline = 5200, launch = 2400, up = 6, lift = 9, inertia = .24, curve = { { 700, 380 }, { 1700, 480 }, { 3000, 500 }, { 4300, 440 }, { 5200, 340 } } },
	gears = { ratio = { 3.7, 2.3, 1.5, 1.1, .85 }, final = 3.6, up = 4900, down = 2400, time = .2 },
	drive = .4,
	brakes = { torque = 7600, hand = 11500 },
	tyres = { grip = 1.12 },
	susp = { spring = { 28000, 27000 }, bump = 3100, rebound = 4300, bar = { 7000, 4500 }, travel = .16, droop = .17 },
	aero = { drag = .85, down = .1 },
	camera = { distance = 7.4, height = 2.5 },
	styles = { Simcade = { tc = .3, tyres = { slide = .8 }, susp = { antiRoll = .34 }, steer = { lock = 36, attack = 3.4 } } },
})
