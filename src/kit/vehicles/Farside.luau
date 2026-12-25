-- Written by tools/kit_in.py from its one line there. Axles, wheels and track are measured on the model.
return {
	name = "Farside", mass = 3200, cg = 0.78,
	wheels = { radius = 0.582, base = 3.730, front = 0.46, track = { 2.359, 2.392 } },
	engine = { redline = 5200, curve = { { 700, 558 }, { 1560, 810 }, { 2860, 900 }, { 4160, 828 }, { 5200, 648 } } },
	gears = { ratio = { 3.2, 2.1, 1.5, 1.14, .9 }, final = 8.11 },
	drive = 0.5,
	tyres = { grip = 1.08 },
	camera = { distance = 10.0, height = 3.11 },
}
