-- Written by tools/car_make.py, do not edit by hand: change this car in tools/car_set.py. Body studs, front at -Z, road at 0.
-- moving: hinge lines, on: hangs on another part. back: seats like seat. ride: the floor under your feet on the back. box: middle and size of every part.
local V = Vector3.new
return {
	closed = true,
	front = 5.176, rear = -8.14, r = 2.0761,
	eye = V(0, 5.092, -13.115),
	hood = V(0, 5.092, -13.115),
	seat = V(-1.285, 2.677, -8.389),
	mate = V(1.285, 2.677, -8.389),
	moving = {
		DoorFL = { pivot = V(-3.242, 2.209, -10.102), axis = V(0, -1, 0), open = 62, speed = 2 },
		DoorFR = { pivot = V(3.242, 2.209, -10.102), axis = V(0, 1, 0), open = 62, speed = 2 },
	},
	box = {
		BumperR = { V(0.969, 2.771, 10.651), V(1.95, 1.29, 1.43) },
		DoorFL = { V(-2.776, 2.209, -8.961), V(1.17, 1.46, 2.32) },
		DoorFR = { V(2.776, 2.209, -8.961), V(1.17, 1.46, 2.32) },
		HeadL = { V(-0.421, 2.278, -13.75), V(0.65, 0.18, 0.31) },
		HeadR = { V(0.421, 2.278, -13.75), V(0.65, 0.18, 0.31) },
		Windscreen = { V(0, 4.235, -10.662), V(2.81, 1.71, 3.12) },
	},
}
