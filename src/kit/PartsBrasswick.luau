-- Written by tools/car_make.py, do not edit by hand: change this car in tools/car_set.py. Body studs, front at -Z, road at 0.
-- moving: hinge lines, on: hangs on another part. back: seats like seat. ride: the floor under your feet on the back. box: middle and size of every part.
local V = Vector3.new
return {
	front = 7.211, rear = -6.176, r = 1.9207,
	eye = V(0, 3.927, 6.355),
	hood = V(0, 4.956, -3.416),
	seat = V(0, 1.071, 6.783),
	mate = V(0, 1.071, 6.783),
	moving = {
	},
	box = {
		HeadL = { V(-1.857, 2.498, -8.85), V(0.39, 0.39, 0.15) },
		HeadR = { V(1.857, 2.498, -8.85), V(0.39, 0.39, 0.15) },
		TailL = { V(-0.714, 3.07, 9.964), V(0.23, 0.24, 0.05) },
		TailR = { V(0.714, 3.07, 9.964), V(0.23, 0.24, 0.05) },
	},
}
