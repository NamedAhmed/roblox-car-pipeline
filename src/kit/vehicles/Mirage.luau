-- Written by tools/kit_in.py from its one line there. Axles, wheels and track are measured on the model.
return {
	name = "Mirage", mass = 1320, cg = 0.43,
	wheels = { radius = 0.309, base = 2.500, front = 0.43, track = { 1.570, 1.550 } },
	engine = { redline = 7600, curve = { { 700, 267 }, { 2280, 387 }, { 4180, 430 }, { 6080, 396 }, { 7600, 310 } } },
	gears = { ratio = { 3.2, 2.1, 1.5, 1.14, .9 }, final = 3.37 },
	drive = 0,
	tyres = { grip = 1.26 },
	camera = { distance = 6.2, height = 1.79 },
}
