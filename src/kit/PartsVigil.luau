-- Written by tools/car_make.py, do not edit by hand: change this car in tools/car_set.py. Body studs, front at -Z, road at 0.
-- moving: hinge lines, on: hangs on another part. back: seats like seat. ride: the floor under your feet on the back. box: middle and size of every part.
local V = Vector3.new
return {
	closed = true,
	front = 8.746, rear = -7.14, r = 1.3209,
	eye = V(0, 4.344, -3.954),
	hood = V(0, 4.344, -3.954),
	seat = V(-1.285, 0.571, -0.161),
	mate = V(1.285, 0.571, -0.161),
	moving = {
		Boot = { pivot = V(0, 3.658, 10.281), axis = V(-1, 0, 0), open = 62, speed = 1.4 },
		DoorFL = { pivot = V(-2.377, 1.596, -2.105), axis = V(0, -1, 0), open = 62, speed = 2 },
		DoorFR = { pivot = V(2.377, 1.596, -2.105), axis = V(0, 1, 0), open = 62, speed = 2 },
	},
	box = {
		Boot = { V(0, 2.674, 10.505), V(1.16, 2.07, 0.45) },
		DoorFL = { V(-2.268, 1.596, -0.856), V(0.39, 1.49, 2.54) },
		DoorFR = { V(2.268, 1.596, -0.856), V(0.39, 1.49, 2.54) },
		HeadL = { V(-1.607, 2.352, -7.997), V(0.49, 0.73, 0.49) },
		HeadR = { V(1.607, 2.352, -7.997), V(0.49, 0.73, 0.49) },
		PlateRL = { V(-3.071, 2.586, 6.86), V(1.52, 2.74, 6.83) },
		PlateRR = { V(3.071, 2.586, 6.86), V(1.52, 2.74, 6.83) },
		PlateSillL = { V(-2.368, 0.848, 0.636), V(1.75, 0.57, 8.44) },
		PlateSillR = { V(2.368, 0.848, 0.636), V(1.75, 0.57, 8.44) },
		TailL = { V(-2.856, 2.139, 10.21), V(0.32, 0.48, 0.32) },
		TailR = { V(2.856, 2.139, 10.21), V(0.32, 0.48, 0.32) },
	},
}
