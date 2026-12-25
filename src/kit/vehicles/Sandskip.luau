-- Written by tools/kit_in.py from its one line there. Axles, wheels and track are measured on the model.
return {
	name = "Sandskip", mass = 1950, cg = 0.74,
	wheels = { radius = 0.560, base = 3.140, front = 0.48, track = { 1.980, 1.980 } },
	engine = { redline = 6400, curve = { { 700, 446 }, { 1920, 648 }, { 3520, 720 }, { 5120, 662 }, { 6400, 518 } } },
	gears = { ratio = { 3.2, 2.1, 1.5, 1.14, .9 }, final = 6.96 },
	drive = 0.4,
	tyres = { grip = 1.1 },
	camera = { distance = 7.4, height = 2.75 },
}
