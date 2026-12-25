-- Things shared by every car, and which body each test car wears.
local Config = { S = 3.57 } -- studs in one metre

-- One file per car in kit/cars. See docs/USAGE.md for every field. kit/Define fills in whatever a file leaves out.
local V = Vector3.new
local Define = require(script.Parent:WaitForChild("Define"))
Config.cars = {}
for _, m in script.Parent:WaitForChild("cars"):GetChildren() do
	local row = require(m)
	row.id = m.Name
	table.insert(Config.cars, row)
end
table.sort(Config.cars, function(a, b) if (a.order or 99) ~= (b.order or 99) then return (a.order or 99) < (b.order or 99) end return a.id < b.id end)
-- how a body sits on its physics: scale, and the shift from the model's own origin to the car's centre of mass
function Config.fit(spec, c)
	local k = spec.wheels.base * Config.S / (c.front - c.rear)
	return k, Vector3.new(0, -spec.cg * Config.S, -spec.wheels.base * (1 - spec.wheels.front) * Config.S + c.front * k)
end
Config.byId = {}
for _, c in Config.cars do
	Config.byId[c.id] = c
	Define.fill(c, script.Parent)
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
	[M.Snow] = { grip = .42, drag = 6, rough = .15, name = "snow" },
	[M.Glacier] = { grip = .22, drag = 1, rough = 0, name = "ice" },
	[M.Ice] = { grip = .16, drag = 1, rough = 0, name = "ice" },
}
Config.weather = { -- what the sky does to every open surface: grip and drag are multipliers
	rain = { grip = .8, drag = 1.05, road = "wet" }, storm = { grip = .7, drag = 1.1, road = "wet" }, snow = { grip = .5, drag = 1.5, road = "snow" },
}
Config.wet = { grip = .7, drag = 1.6, rough = 0, name = "wet" }
Config.road = road
return Config
