-- Written by tools/car_make.py, do not edit by hand: change this car in tools/car_set.py. Body studs, front at -Z, road at 0.
-- moving: hinge lines, on: hangs on another part. back: seats like seat. ride: the floor under your feet on the back. box: middle and size of every part.
local V = Vector3.new
return {
	front = 3.627, rear = -3.627, r = 0.9166,
	steer = { V(1.052, 3.018, -2.306), V(-0.001, 0.326, 0.945) },
	eye = V(1.071, 3.856, 0.428),
	hood = V(0, 3.856, -1.964),
	seat = V(1.071, 0.714, 0.357),
	mate = V(-1.071, 0.714, 0.357),
	moving = {
		Bonnet = { pivot = V(0, 3.042, -2.764), axis = V(1, 0, 0), open = 52, speed = 1.2 },
		Boot = { pivot = V(0, 1.369, 5.039), axis = V(1, 0, 0), open = 86, speed = 1.4 },
		DoorFL = { pivot = V(-2.458, 2.627, -2.22), axis = V(0, -1, 0), open = 62, speed = 2 },
		DoorFR = { pivot = V(2.458, 2.627, -2.22), axis = V(0, 1, 0), open = 62, speed = 2 },
		WindowFL = { pivot = V(-2.062, 3.624, -0.495), slide = V(-0.116, -1.217, 0), speed = 0.5, on = "DoorFL" },
		WindowFR = { pivot = V(2.062, 3.624, -0.495), slide = V(0.116, -1.217, 0), speed = 0.5, on = "DoorFR" },
	},
	back = { V(-1, 1.214, 2.677), V(1, 1.214, 2.677) },
	ride = { V(-1.071, 1.785, 5.534), V(1.071, 1.785, 5.534) },
	box = {
		Bonnet = { V(0, 2.493, -3.892), V(3.36, 1.2, 2.26) },
		Boot = { V(0, 2.165, 5.039), V(3.44, 1.59, 0.45) },
		BumperF = { V(0, 1.162, -5.066), V(4.95, 0.6, 0.56) },
		BumperR = { V(0, 1.162, 5.166), V(4.95, 0.6, 0.56) },
		DoorFL = { V(-2.23, 2.627, -0.584), V(0.64, 3.33, 3.31) },
		DoorFR = { V(2.23, 2.627, -0.584), V(0.64, 3.33, 3.31) },
		HeadL = { V(-1.819, 2.266, -5.011), V(0.76, 0.76, 0.26) },
		HeadR = { V(1.819, 2.266, -5.012), V(0.76, 0.76, 0.26) },
		TailL = { V(-1.958, 1.962, 5.043), V(0.23, 0.61, 0.26) },
		TailR = { V(1.958, 1.962, 5.043), V(0.23, 0.61, 0.26) },
		WindowBack = { V(0.002, 3.701, 4.255), V(3.29, 1.14, 0.92) },
		WindowFL = { V(-2.062, 3.624, -0.495), V(0.21, 1.31, 2.87) },
		WindowFR = { V(2.062, 3.624, -0.495), V(0.21, 1.31, 2.87) },
		WindowRL = { V(-2.04, 3.648, 2.349), V(0.18, 1.32, 2.54) },
		WindowRR = { V(2.04, 3.648, 2.349), V(0.18, 1.32, 2.54) },
		Windscreen = { V(0, 3.756, -1.984), V(3.97, 1.12, 0.98) },
	},
}
