-- Written by tools/kit_in.py from its one line there. Axles, wheels and track are measured on the model.
return {
	name = "Glasswing", mass = 1380, cg = 0.4,
	wheels = { radius = 0.350, base = 2.810, front = 0.45, track = { 1.730, 1.710 } },
	engine = { redline = 8600, curve = { { 700, 384 }, { 2580, 558 }, { 4730, 620 }, { 6880, 570 }, { 8600, 446 } } },
	gears = { ratio = { 3.2, 2.1, 1.5, 1.14, .9 }, final = 3.92 },
	drive = 0.3,
	tyres = { grip = 1.42 },
	camera = { distance = 6.7, height = 1.82 },
}
