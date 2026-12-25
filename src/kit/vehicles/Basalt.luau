-- Written by tools/kit_in.py from its one line there. Axles, wheels and track are measured on the model.
return {
	name = "Basalt", mass = 1900, cg = 0.44,
	wheels = { radius = 0.395, base = 2.950, front = 0.44, track = { 1.720, 1.720 } },
	engine = { redline = 7000, curve = { { 700, 484 }, { 2100, 702 }, { 3850, 780 }, { 5600, 718 }, { 7000, 562 } } },
	gears = { ratio = { 3.2, 2.1, 1.5, 1.14, .9 }, final = 3.95 },
	drive = 0.25,
	tyres = { grip = 1.32 },
	camera = { distance = 6.7, height = 1.94 },
}
