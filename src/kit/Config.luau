-- Things shared by every car, and which body each test car wears.
local Config = { S = 3.57 } -- studs in one metre

-- body: name in ReplicatedStorage.CarBodies. front/rear: where its axles sit in the model file, in studs. r: its wheel radius in studs.
-- paint: colour. The bodies are stand-ins until Pipe 1 makes real ones.
Config.cars = {
	{ spec = "Simcade", body = "asti", front = 4.183, rear = -4.567, r = 1.077, paint = Color3.fromRGB(150, 22, 18), key = Enum.KeyCode.One },
	{ spec = "Arcade", body = "kiri", front = 4.838, rear = -4.157, r = 1.006, paint = Color3.fromRGB(205, 208, 212), key = Enum.KeyCode.Two },
	{ spec = "Sim", body = "tiara", front = 4.626, rear = -4.014, r = 1.009, paint = Color3.fromRGB(18, 52, 104), key = Enum.KeyCode.Three },
	{ spec = "Cinematic", body = "riverside", front = 4.735, rear = -4.776, r = 1.125, paint = Color3.fromRGB(38, 42, 36), key = Enum.KeyCode.Four },
}
Config.bySpec = {}
for _, c in Config.cars do Config.bySpec[c.spec] = c end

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
