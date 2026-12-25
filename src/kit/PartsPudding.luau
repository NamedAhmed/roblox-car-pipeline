-- Written by tools/car_make.py, do not edit by hand: change this car in tools/car_set.py. Body studs, front at -Z, road at 0.
-- moving: hinge lines, on: hangs on another part. back: seats like seat. ride: the floor under your feet on the back. box: middle and size of every part.
local V = Vector3.new
return {
	closed = true,
	front = 2.856, rear = -2.927, r = 1.0353,
	eye = V(0, 4.877, -4.107),
	hood = V(0, 4.877, -4.107),
	seat = V(-0.771, 1, 0.178),
	mate = V(0.771, 1, 0.178),
	moving = {
		Boot = { pivot = V(0, 3.146, 3.985), axis = V(-1, 0, 0), open = 62, speed = 1.4 },
		DoorFL = { pivot = V(-2.552, 1.883, -1.255), axis = V(0, -1, 0), open = 62, speed = 2 },
		DoorFR = { pivot = V(2.552, 1.883, -1.255), axis = V(0, 1, 0), open = 62, speed = 2 },
		WindowFL = { pivot = V(-2.095, 4.093, 0.481), slide = V(-0.309, -1.423, 0), speed = 0.5, on = "DoorFL" },
		WindowFR = { pivot = V(2.095, 4.093, 0.481), slide = V(0.309, -1.423, 0), speed = 0.5, on = "DoorFR" },
	},
	box = {
		Boot = { V(0, 2.631, 4.322), V(2.03, 1.13, 0.67) },
		BumperR = { V(0, 1.183, 4.369), V(3.5, 0.25, 0.9) },
		DoorFL = { V(-2.366, 1.883, 0.029), V(0.56, 2.34, 2.61) },
		DoorFR = { V(2.366, 1.883, 0.029), V(0.56, 2.34, 2.61) },
		HeadL = { V(-1.87, 2.139, -3.906), V(0.64, 0.64, 0.19) },
		HeadR = { V(1.87, 2.139, -3.906), V(0.64, 0.64, 0.19) },
		MirrorL = { V(-2.166, 3.608, -2.128), V(0.54, 0.66, 0.25) },
		MirrorR = { V(2.166, 3.608, -2.128), V(0.54, 0.66, 0.25) },
		WindowBack = { V(0, 4.137, 3.555), V(2.46, 1.26, 0.83) },
		WindowFL = { V(-2.095, 4.093, 0.481), V(0.56, 1.53, 4.39) },
		WindowFR = { V(2.095, 4.093, 0.481), V(0.56, 1.53, 4.39) },
		Windscreen = { V(0, 4.075, -2.603), V(2.86, 1.49, 1.22) },
	},
}
