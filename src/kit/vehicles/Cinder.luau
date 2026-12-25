-- Written by tools/kit_in.py from its one line there. Axles, wheels and track are measured on the model.
return {
	name = "Cinder", mass = 1720, cg = 0.5,
	wheels = { radius = 0.370, base = 3.000, front = 0.55, track = { 1.603, 1.604 } },
	engine = { redline = 6000, curve = { { 700, 428 }, { 1800, 621 }, { 3300, 690 }, { 4800, 635 }, { 6000, 497 } } },
	gears = { ratio = { 3.2, 2.1, 1.5, 1.14, .9 }, final = 3.59 },
	drive = 0,
	tyres = { grip = 1.14 },
	styles = { Sim = { tyres = { rear = 1.1 } } }, -- without help, this much power needs a stickier tail
	camera = { distance = 7.3, height = 2.07 },
}
