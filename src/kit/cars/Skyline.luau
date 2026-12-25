local V = Vector3.new
return {
	scale = 1.03,
	order = 11,
	front = 5.121,
	rear = -4.057,
	r = 1.064,
	paint = Color3.fromRGB(18, 64, 150),
	eye = V(1.3, 3.42, .15),
	hood = V(0, 3.5, -2.5),
	steer = { V(1.3, 2.35, -1.78), V(0, .34, .94) },
	seat = V(1.3, .36, .4),
	mate = V(-1.3, .36, .4),
	sound = { cylinders = 6, turbo = true },
}
