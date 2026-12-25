-- Things shared by every car, and which body each test car wears.
local Config = { S = 3.57 } -- studs in one metre

-- id: the car's name in the world. spec: its facts, a file in vehicles/. style: the driving style it starts in, a file in styles/ (Simcade when left out). body: its model in ReplicatedStorage.CarBodies (front at -Z, wheels on y = 0, studs).
-- front/rear: axle positions in that model, minus sign dropped. r: wheel radius there. frontYaw: degrees its front wheels were modelled already turned.
-- eye, hood: camera spots. seat: where the driver sits. steer: middle and axle of the steering wheel.
local V = Vector3.new
Config.cars = {
	{ id = "Skyline", sound = "turboSix", parts = "PartsSkyline", spec = "Skyline", body = "skyline", front = 5.121, rear = -4.057, r = 1.064, paint = Color3.fromRGB(18, 64, 150), eye = V(1.3, 3.42, .15), hood = V(0, 3.5, -2.5), steer = { V(1.3, 2.35, -1.78), V(0, .34, .94) }, seat = V(1.3, .36, .4), mate = V(-1.3, .36, .4), key = Enum.KeyCode.One },
	{ id = "Old", sound = "classic", parts = "PartsOld", spec = "Coupe", body = "asti", front = 4.183, rear = -4.567, r = 1.077, frontYaw = 30, paint = Color3.fromRGB(150, 22, 18), eye = V(-1.285, 3.75, .8), hood = V(0, 4.1, -2.9), seat = V(-1.285, .57, .8), mate = V(1.285, .57, .8), key = Enum.KeyCode.Two },
	{ id = "Muscle", parts = "PartsMuscle", spec = "Muscle", body = "muscle", paint = Color3.fromRGB(196, 84, 14), key = Enum.KeyCode.Three },
	{ id = "Hatch", parts = "PartsHatch", spec = "Hatch", body = "hatch", paint = Color3.fromRGB(22, 80, 46), key = Enum.KeyCode.Four },
	{ id = "Truck", parts = "PartsTruck", spec = "Truck", body = "truck", paint = Color3.fromRGB(150, 134, 100), key = Enum.KeyCode.Five },
}
-- the cars made from scratch come first, on number keys 1 to 0. The older five follow: walk up to one, or step through with [ and ]
do
	local all = {}
	for _, c in require(script.Parent:WaitForChild("KitCars")) do table.insert(all, c) end
	for _, c in Config.cars do table.insert(all, c) end
	Config.cars = all
end
-- how a body sits on its physics: scale, and the shift from the model's own origin to the car's centre of mass
function Config.fit(spec, c)
	local k = spec.wheels.base * Config.S / (c.front - c.rear)
	return k, Vector3.new(0, -spec.cg * Config.S, -spec.wheels.base * (1 - spec.wheels.front) * Config.S + c.front * k)
end
local Cabins = require(script.Parent:WaitForChild("Cabins")) -- lamp and switch spots per body. A row may hold its own `cabin` instead
for _, c in Config.cars do c.cabin = c.cabin or Cabins[c.body] end
Config.byId = {}
for _, c in Config.cars do
	Config.byId[c.id] = c
	if c.parts then for k, v in require(script.Parent:WaitForChild(c.parts)) do c[k] = v end end -- moving, rear, ride, box: see that file
	-- a new car needs only its axles and wheel size: people and cameras get a sensible place until you give better ones
	local base = c.front - c.rear
	c.seat = c.seat or V(-base * .145, .4, base * .6 - c.front)
	if c.mate == nil then c.mate = V(-c.seat.X, c.seat.Y, c.seat.Z) end
	c.eye = c.eye or c.seat + V(0, 3.05, -.2)
end

local M = Enum.Material
local road = { grip = 1, drag = 1, rough = 0, name = "road" }
Config.surfaces = {
	[M.Asphalt] = road, [M.Concrete] = road, [M.SmoothPlastic] = road, [M.Pavement] = road,
	[M.Grass] = { grip = .62, drag = 7, rough = .4, name = "grass" },
	[M.LeafyGrass] = { grip = .62, drag = 7, rough = .4, name = "grass" },
	[M.Ground] = { grip = .7, drag = 4, rough = .5, name = "dirt" },
	[M.Mud] = { grip = .5, drag = 9, rough = .5, name = "dirt" },
	[M.Sand] = { grip = .55, drag = 10, rough = .3, name = "dirt" },
	[M.Glacier] = { grip = .22, drag = 1, rough = 0, name = "ice" },
	[M.Ice] = { grip = .16, drag = 1, rough = 0, name = "ice" },
}
Config.wet = { grip = .7, drag = 1.6, rough = 0, name = "wet" }
Config.road = road
return Config
