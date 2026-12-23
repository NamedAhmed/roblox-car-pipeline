-- Written by tools/split_bring.py, do not edit by hand. The parts of this car that move, in the body's own studs: hinge lines, people spots, and a box round every part.
-- on: this part hangs on another one. Windows swing on a big circle, as curved side glass really does.
-- rear: seat spots, like seat in Config. ride: the panel under your feet when you stand on the back.
local V = Vector3.new
return {
	moving = {
		DoorFL = { pivot = V(-2.7, 1.7, -2.74), axis = V(0, -1, 0), open = 62, speed = 2 },
		DoorFR = { pivot = V(2.7, 1.7, -2.74), axis = V(0, 1, 0), open = 62, speed = 2 },
		Bonnet = { pivot = V(0, 2.84, -3.56), axis = V(1, 0, 0), open = 52, speed = 1.2 },
		Boot = { pivot = V(0, 2.8, 5.72), axis = V(-1, 0, 0), open = 62, speed = 1.4 },
		WindowFL = { pivot = V(1.89, 2.15, 0.13), axis = V(0, 0, 1), open = 18.5, speed = 0.5, on = "DoorFL" },
		WindowFR = { pivot = V(-1.89, 2.15, 0.13), axis = V(0, 0, -1), open = 18.5, speed = 0.5, on = "DoorFR" },
		WiperL = { pivot = V(-0.745, 2.95, -3.18), axis = V(0, 0.785, -0.62), open = 92, speed = 1.5 },
		WiperR = { pivot = V(1.86, 2.93, -3.1), axis = V(0, 0.785, -0.62), open = 92, speed = 1.5 },
	},
	rear = { V(-1.1, 0.62, 1.9), V(1.1, 0.62, 1.9) },
	ride = { V(-1.15, 2.72, 6.5), V(1.15, 2.72, 6.5) },
	box = { -- middle, size
		Bonnet = { V(0.001, 2.62, -5.511), V(4.92, 0.73, 4.18) },
		Boot = { V(0.001, 2.672, 6.624), V(4.84, 0.81, 2.32) },
		BumperF = { V(0.001, 0.816, -7.122), V(5.64, 0.91, 1.32) },
		BumperR = { V(0.001, 1.188, 7.428), V(5.73, 0.35, 0.97) },
		DoorFL = { V(-2.499, 2.358, -0.656), V(0.73, 3.62, 4.31) },
		DoorFR = { V(2.501, 2.358, -0.656), V(0.73, 3.62, 4.31) },
		HeadL = { V(-2.104, 1.919, -7.131), V(1.31, 0.58, 0.58) },
		HeadR = { V(2.103, 1.919, -7.131), V(1.31, 0.58, 0.58) },
		MirrorL = { V(-2.577, 2.88, -5.703), V(0.46, 0.46, 0.56) },
		MirrorR = { V(2.579, 2.88, -5.703), V(0.46, 0.46, 0.56) },
		TailL = { V(-1.866, 2.011, 7.632), V(1.24, 0.3, 0.03) },
		TailR = { V(1.867, 2.011, 7.632), V(1.24, 0.3, 0.03) },
		WindowBack = { V(0.001, 3.554, 4.369), V(4.78, 1.25, 1.99) },
		WindowFL = { V(-2.352, 3.534, 0.131), V(0.52, 1.48, 2.96) },
		WindowFR = { V(2.353, 3.534, 0.131), V(0.52, 1.48, 2.96) },
		WindowRL = { V(-1.88, 3.515, 2.509), V(1.46, 1.41, 1.94) },
		WindowRR = { V(1.882, 3.515, 2.509), V(1.46, 1.41, 1.94) },
		Windscreen = { V(0, 3.598, -2.208), V(4.66, 1.36, 2.11) },
		WiperL = { V(-1.528, 3.001, -3.002), V(1.64, 0.19, 0.42) },
		WiperR = { V(1.059, 2.991, -3.077), V(1.68, 0.2, 0.11) },
	},
}
