-- Written by tools/kit_in.py from its one line there. Axles, wheels and track are measured on the model.
return {
	name = "Brasswick", mass = 1350, cg = 0.55,
	wheels = { radius = 0.538, base = 3.750, front = 0.46, track = { 1.647, 1.661 } },
	engine = { redline = 4200, curve = { { 700, 397 }, { 1260, 576 }, { 2310, 640 }, { 3360, 589 }, { 4200, 461 } } },
	gears = { ratio = { 3.2, 2.1, 1.5, 1.14, .9 }, final = 3.75 },
	drive = 0,
	tyres = { grip = 1.02 },
	camera = { distance = 9.1, height = 2.34 },
}
