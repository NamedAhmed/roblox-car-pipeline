-- Written by tools/kit_in.py from its one line there. Axles, wheels and track are measured on the model.
return {
	name = "Vigil", mass = 1800, cg = 0.5,
	wheels = { radius = 0.370, base = 4.450, front = 0.5, track = { 1.676, 1.782 } },
	engine = { redline = 5600, curve = { { 700, 459 }, { 1680, 666 }, { 3080, 740 }, { 4480, 681 }, { 5600, 533 } } },
	gears = { ratio = { 3.2, 2.1, 1.5, 1.14, .9 }, final = 3.25 },
	drive = 0,
	tyres = { grip = 1.12 },
	camera = { distance = 7.8, height = 2.12 },
}
