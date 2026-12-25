-- Written by tools/car_make.py, do not edit by hand: change this car in tools/car_set.py. Body studs, front at -Z, road at 0.
-- moving: hinge lines, on: hangs on another part. back: seats like seat. ride: the floor under your feet on the back. box: middle and size of every part.
local V = Vector3.new
return {
	front = 5.176, rear = -4.855, r = 1.2495,
	eye = V(-1.285, 3.427, 0.054),
	hood = V(0, 3.75, -8.247),
	seat = V(-1.285, 0.571, 0.482),
	mate = V(1.285, 0.571, 0.482),
	moving = {
		Bonnet = { pivot = V(0, 2.475, -2.855), axis = V(1, 0, 0), open = 52, speed = 1.2 },
		DoorFL = { pivot = V(-3.33, 1.833, -2.829), axis = V(0, -1, 0), open = 62, speed = 2 },
		DoorFR = { pivot = V(3.33, 1.833, -2.829), axis = V(0, 1, 0), open = 62, speed = 2 },
	},
	box = {
		Bonnet = { V(0, 2.152, -5.003), V(5.53, 0.75, 4.3) },
		BumperF = { V(0, 1.254, -7.584), V(6.99, 1.42, 2.27) },
		BumperR = { V(0, 2.382, 7.912), V(6.93, 0.89, 1.3) },
		DoorFL = { V(-2.76, 1.833, -0.354), V(1.38, 1.67, 4.99) },
		DoorFR = { V(2.76, 1.833, -0.354), V(1.38, 1.67, 4.99) },
		HeadL = { V(-2.063, 1.26, -7.54), V(2.47, 0.08, 1.91) },
		HeadR = { V(2.063, 1.26, -7.54), V(2.47, 0.08, 1.91) },
		MirrorL = { V(-3.21, 2.772, -1.787), V(0.72, 0.33, 0.42) },
		MirrorR = { V(3.21, 2.772, -1.787), V(0.72, 0.33, 0.42) },
		PlateFL = { V(-2.921, 2.072, -4.731), V(1.46, 1.55, 4.5) },
		PlateFR = { V(2.921, 2.072, -4.731), V(1.46, 1.55, 4.5) },
		PlateNose = { V(0, 0.439, -7.475), V(6.95, 0.08, 2.79) },
		PlateRL = { V(-3.006, 2.408, 5.133), V(1.43, 1.72, 6.72) },
		PlateRR = { V(3.006, 2.408, 5.133), V(1.43, 1.72, 6.72) },
		PlateSillL = { V(-3.401, 0.727, -0.073), V(0.39, 0.6, 6.99) },
		PlateSillR = { V(3.401, 0.727, -0.073), V(0.39, 0.6, 6.99) },
		PlateTail = { V(0, 0.801, 7.281), V(5, 0.78, 1.72) },
		TailR = { V(0, 2.486, 7.994), V(6.73, 0.09, 0.52) },
		Windscreen = { V(0, 2.815, 0.071), V(4.5, 2.03, 14.85) },
	},
}
