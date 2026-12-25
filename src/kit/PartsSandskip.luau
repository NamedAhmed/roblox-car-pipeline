-- Written by tools/car_make.py, do not edit by hand: change this car in tools/car_set.py. Body studs, front at -Z, road at 0.
-- moving: hinge lines, on: hangs on another part. back: seats like seat. ride: the floor under your feet on the back. box: middle and size of every part.
local V = Vector3.new
return {
	front = 5.783, rear = -5.426, r = 1.9991,
	eye = V(-1.285, 4.819, 0.036),
	hood = V(0, 6.142, -2.917),
	seat = V(-1.285, 1.964, 0.464),
	mate = V(1.285, 1.964, 0.464),
	moving = {
		Bonnet = { pivot = V(0, 4.923, -2.75), axis = V(1, 0, 0), open = 52, speed = 1.2 },
		DoorFL = { pivot = V(-3.059, 3.391, -2.622), axis = V(0, -1, 0), open = 62, speed = 2 },
		DoorFR = { pivot = V(3.059, 3.391, -2.622), axis = V(0, 1, 0), open = 62, speed = 2 },
	},
	box = {
		Bonnet = { V(0, 4.209, -5.767), V(4.75, 1.53, 6.04) },
		BumperF = { V(0, 3.243, -8.595), V(4.14, 0.86, 0.91) },
		BumperR = { V(0.001, 2.915, 8.898), V(3.28, 0.86, 0.79) },
		DoorFL = { V(-2.832, 3.391, -0.143), V(0.68, 2.32, 5) },
		DoorFR = { V(2.832, 3.391, -0.143), V(0.68, 2.32, 5) },
		HeadL = { V(-1.419, 3.213, -8.27), V(0.76, 0.31, 0.27) },
		HeadR = { V(1.419, 3.213, -8.27), V(0.76, 0.31, 0.27) },
		PlateFL = { V(-3.231, 3.895, -5.569), V(2.18, 1.9, 6.72) },
		PlateFR = { V(3.231, 3.895, -5.569), V(2.18, 1.9, 6.72) },
		PlateRL = { V(-3.139, 3.934, 6.067), V(2.41, 2.07, 7.15) },
		PlateRR = { V(3.139, 3.934, 6.067), V(2.41, 2.07, 7.15) },
		PlateSillL = { V(-2.897, 2.043, -0.256), V(1.37, 0.42, 5.84) },
		PlateSillR = { V(2.897, 2.043, -0.256), V(1.37, 0.42, 5.84) },
		TailL = { V(-2.321, 3.786, 8.948), V(0.76, 0.18, 0.34) },
		TailR = { V(2.321, 3.786, 8.948), V(0.76, 0.18, 0.34) },
	},
}
