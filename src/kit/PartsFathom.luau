-- Written by tools/car_make.py, do not edit by hand: change this car in tools/car_set.py. Body studs, front at -Z, road at 0.
-- moving: hinge lines, on: hangs on another part. back: seats like seat. ride: the floor under your feet on the back. box: middle and size of every part.
local V = Vector3.new
return {
	front = 3.499, rear = -5.783, r = 2.0416,
	eye = V(-0.771, 4.819, -3.106),
	hood = V(0, 5.507, -7.443),
	seat = V(-0.771, 1.964, -2.677),
	mate = V(0.771, 1.964, -2.677),
	moving = {
	},
	box = {
		BumperF = { V(0.001, 1.603, -5.508), V(4.79, 1.41, 3.11) },
		HeadL = { V(-1.369, 4.575, -4.484), V(2.21, 5.34, 1.39) },
		HeadR = { V(1.369, 4.575, -4.484), V(2.21, 5.34, 1.39) },
		PlateFL = { V(-3.278, 3.684, -3.296), V(1.8, 1.71, 4.24) },
		PlateFR = { V(3.278, 3.684, -3.296), V(1.8, 1.71, 4.24) },
		PlateRL = { V(-3.278, 3.752, 5.644), V(1.8, 1.58, 4.23) },
		PlateRR = { V(3.278, 3.752, 5.644), V(1.8, 1.58, 4.23) },
		TailL = { V(-2.652, 3.57, 7.582), V(0.35, 0.37, 0.04) },
		TailR = { V(2.652, 3.57, 7.582), V(0.35, 0.37, 0.04) },
		Windscreen = { V(0, 3.998, -5.471), V(4.3, 4.32, 2.16) },
	},
}
