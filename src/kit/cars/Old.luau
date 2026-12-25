local V = Vector3.new
return {
	order = 12,
	spec = "Coupe",
	body = "asti",
	front = 4.183,
	rear = -4.567,
	r = 1.077,
	frontYaw = 30,
	paint = Color3.fromRGB(150, 22, 18),
	eye = V(-1.285, 3.75, .8),
	hood = V(0, 4.1, -2.9),
	seat = V(-1.285, .57, .8),
	mate = V(1.285, .57, .8),
	cabin = "classic",
	sound = { cylinders = 4, turbo = true },
}
