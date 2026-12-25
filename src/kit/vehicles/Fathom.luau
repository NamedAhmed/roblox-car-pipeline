-- Written by tools/kit_in.py from its one line there. Axles, wheels and track are measured on the model.
return {
	name = "Fathom", mass = 2100, cg = 0.8,
	wheels = { radius = 0.572, base = 2.600, front = 0.5, track = { 1.880, 1.880 } },
	engine = { redline = 4800, curve = { { 700, 298 }, { 1440, 432 }, { 2640, 480 }, { 3840, 442 }, { 4800, 346 } } },
	gears = { ratio = { 3.2, 2.1, 1.5, 1.14, .9 }, final = 7.62 },
	drive = 0.5,
	tyres = { grip = 1.05 },
	camera = { distance = 6.5, height = 2.82 },
}
