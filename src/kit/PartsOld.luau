-- Written by tools/split_bring.py, do not edit by hand. The parts of this car that move, in the body's own studs: hinge lines, people spots, and a box round every part.
-- on: this part hangs on another one. Windows swing on a big circle, as curved side glass really does.
-- back: seat spots, like seat in Config. ride: the panel under your feet when you stand on the back.
local V = Vector3.new
return {
	moving = {
		DoorFL = { pivot = V(-2.62, 1.7, -2.5), axis = V(0, -1, 0), open = 62, speed = 2 },
		DoorFR = { pivot = V(2.62, 1.7, -2.5), axis = V(0, 1, 0), open = 62, speed = 2 },
		DoorRL = { pivot = V(-2.7, 1.7, 1.12), axis = V(0, -1, 0), open = 58, speed = 2 },
		DoorRR = { pivot = V(2.7, 1.7, 1.12), axis = V(0, 1, 0), open = 58, speed = 2 },
		Bonnet = { pivot = V(0, 3.05, -3), axis = V(1, 0, 0), open = 50, speed = 1.2 },
		Boot = { pivot = V(0, 4.55, 4.5), axis = V(-1, 0, 0), open = 78, speed = 1.4 },
		WindowBack = { pivot = V(0, 4.55, 4.5), axis = V(-1, 0, 0), open = 0, speed = 1, on = "Boot" },
		WindowFL = { pivot = V(1.9, 2.2, -0.3), axis = V(0, 0, 1), open = 17, speed = 0.5, on = "DoorFL" },
		WindowFR = { pivot = V(-1.9, 2.2, -0.3), axis = V(0, 0, -1), open = 17, speed = 0.5, on = "DoorFR" },
		WindowRL = { pivot = V(1.9, 2.2, 2.2), axis = V(0, 0, 1), open = 17, speed = 0.5, on = "DoorRL" },
		WindowRR = { pivot = V(-1.9, 2.2, 2.2), axis = V(0, 0, -1), open = 17, speed = 0.5, on = "DoorRR" },
	},
	back = { V(-1.1, 0.75, 2.6), V(1.1, 0.75, 2.6) },
	ride = { V(-1, 4.85, 3.2), V(1, 4.85, 3.2) },
	box = { -- middle, size
		Bonnet = { V(0, 2.855, -4.766), V(4.8, 0.82, 3.71) },
		Boot = { V(-0.003, 3.417, 5.555), V(4.94, 2.71, 2.37) },
		BumperF = { V(0.005, 1.38, -6.131), V(5.88, 1.2, 1.66) },
		BumperR = { V(0.004, 1.489, 6.205), V(6.15, 1.23, 1.51) },
		DoorFL = { V(-2.434, 2.809, -0.689), V(1.72, 3.57, 4.07) },
		DoorFR = { V(2.5, 2.837, -0.689), V(1.55, 3.56, 4.07) },
		DoorRL = { V(-2.36, 2.808, 2.683), V(1.27, 3.57, 3.4) },
		DoorRR = { V(2.37, 2.837, 2.683), V(1.26, 3.56, 3.4) },
		HeadL = { V(-1.878, 2.332, -6.636), V(0.94, 0.5, 0.09) },
		HeadR = { V(1.883, 2.356, -6.636), V(0.94, 0.51, 0.09) },
		TailL = { V(-2.363, 2.562, 6.581), V(0.66, 0.95, 0.24) },
		TailR = { V(2.368, 2.594, 6.581), V(0.67, 0.94, 0.24) },
		WindowBack = { V(-0.018, 4.03, 5.395), V(4.17, 1.15, 1.71) },
		WindowFL = { V(-2.283, 3.831, -0.345), V(0.65, 1.41, 2.93) },
		WindowFR = { V(2.267, 3.861, -0.345), V(0.67, 1.41, 2.93) },
		WindowRL = { V(-2.292, 3.861, 2.279), V(0.64, 1.37, 2.09) },
		WindowRR = { V(2.276, 3.89, 2.279), V(0.65, 1.37, 2.09) },
		Windscreen = { V(-0.004, 3.973, -1.818), V(4.96, 1.52, 1.97) },
	},
}
