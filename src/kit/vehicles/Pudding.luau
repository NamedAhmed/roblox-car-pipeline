-- Written by tools/kit_in.py from its one line there. Axles, wheels and track are measured on the model.
return {
	name = "Pudding", mass = 620, cg = 0.5,
	wheels = { radius = 0.290, base = 1.620, front = 0.5, track = { 1.217, 1.217 } },
	engine = { redline = 6200, curve = { { 700, 59 }, { 1860, 86 }, { 3410, 95 }, { 4960, 87 }, { 6200, 68 } } },
	gears = { ratio = { 3.2, 2.1, 1.5, 1.14, .9 }, final = 4.04 },
	drive = 1,
	tyres = { grip = 1.12 },
	camera = { distance = 5.6, height = 2.64 },
}
