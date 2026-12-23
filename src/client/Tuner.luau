-- Live tuning. T opens it. Drag a row to change a number for everyone while you drive.
local RS, UIS = game:GetService("ReplicatedStorage"), game:GetService("UserInputService")
local Sim = require(RS:WaitForChild("Simulation"))
local remote = RS:WaitForChild("Tune")
local Tuner = {}
local ROWS = {
	{ "Grip", "tyres.grip", nil, .5, 2.2 }, { "Rear grip", "tyres.rear", nil, .8, 1.2 }, { "Grip left when sliding", "tyres.slide", nil, .5, 1 }, { "Steering lock", "steer.lock", nil, 20, 50 }, { "Steering speed", "steer.attack", nil, 1, 12 },
	{ "Counter-steer help", "steer.catch", nil, 0, 1.2 }, { "Spin help", "stability", nil, 0, 1.5 }, { "Brakes", "brakes.torque", nil, 2000, 14000 }, { "Handbrake", "brakes.hand", nil, 1000, 9000 }, { "Traction control", "tc", nil, 0, 1 },
	{ "Front springs", "susp.spring", 1, 10000, 80000 }, { "Rear springs", "susp.spring", 2, 10000, 80000 }, { "Lean resistance", "susp.antiRoll", nil, 0, 1 }, { "Weight height", "cg", nil, .3, .8 }, { "Camera distance", "camera.distance", nil, 4, 12 }, { "Camera swing", "camera.slide", nil, 0, 1 },
}
local function make(class, props, parent) local o = Instance.new(class) for k, v in props do o[k] = v end o.Parent = parent return o end
local FONT = Font.fromName("BuilderSans", Enum.FontWeight.Medium)
local gui = make("ScreenGui", { Name = "Tuner", ResetOnSpawn = false, Enabled = false }, game.Players.LocalPlayer:WaitForChild("PlayerGui"))
local box = make("Frame", { Position = UDim2.fromOffset(20, 20), Size = UDim2.fromOffset(330, #ROWS * 30 + 24), BackgroundColor3 = Color3.fromRGB(18, 19, 21), BackgroundTransparency = .12, BorderSizePixel = 0 }, gui)
make("UICorner", { CornerRadius = UDim.new(0, 12) }, box)
make("UIPadding", { PaddingTop = UDim.new(0, 12), PaddingLeft = UDim.new(0, 14), PaddingRight = UDim.new(0, 14) }, box)
make("UIListLayout", { Padding = UDim.new(0, 2) }, box)
local function find(spec, path) local t = spec local keys = path:split(".") for n = 1, #keys - 1 do t = t[keys[n]] end return t, keys[#keys] end
local function get(name, row) local t, k = find(Sim.specs[name], row[2]) return row[3] and t[k][row[3]] or t[k] end
local ui, drag = {}, nil
for n, row in ROWS do
	local f = make("TextButton", { Size = UDim2.new(1, 0, 0, 28), BackgroundTransparency = 1, Text = "", AutoButtonColor = false }, box)
	make("TextLabel", { Size = UDim2.new(.7, 0, 0, 20), BackgroundTransparency = 1, Text = row[1], TextColor3 = Color3.fromRGB(226, 228, 231), FontFace = FONT, TextSize = 15, TextXAlignment = Enum.TextXAlignment.Left }, f)
	local val = make("TextLabel", { Position = UDim2.fromScale(.7, 0), Size = UDim2.new(.3, 0, 0, 20), BackgroundTransparency = 1, TextColor3 = Color3.fromRGB(160, 164, 170), FontFace = FONT, TextSize = 15, TextXAlignment = Enum.TextXAlignment.Right }, f)
	local back = make("Frame", { Position = UDim2.new(0, 0, 0, 22), Size = UDim2.new(1, 0, 0, 3), BackgroundColor3 = Color3.fromRGB(58, 61, 66), BorderSizePixel = 0 }, f)
	local fill = make("Frame", { Size = UDim2.fromScale(0, 1), BackgroundColor3 = Color3.fromRGB(240, 241, 243), BorderSizePixel = 0 }, back)
	ui[n] = { f = f, val = val, fill = fill, back = back }
	f.InputBegan:Connect(function(i) if i.UserInputType == Enum.UserInputType.MouseButton1 or i.UserInputType == Enum.UserInputType.Touch then drag = n end end)
end
local function show()
	for n, row in ROWS do
		local v = get(Tuner.car, row)
		ui[n].fill.Size = UDim2.fromScale(math.clamp((v - row[4]) / (row[5] - row[4]), 0, 1), 1)
		ui[n].val.Text = row[5] > 200 and ("%d"):format(v) or ("%.2f"):format(v)
	end
end
local last = 0
UIS.InputEnded:Connect(function(i) if i.UserInputType == Enum.UserInputType.MouseButton1 or i.UserInputType == Enum.UserInputType.Touch then drag = nil end end)
UIS.InputChanged:Connect(function(i)
	if not drag or not Tuner.car then return end
	local row, back = ROWS[drag], ui[drag].back
	local x = math.clamp((i.Position.X - back.AbsolutePosition.X) / back.AbsoluteSize.X, 0, 1)
	if os.clock() - last < .05 then return end
	last = os.clock()
	remote:FireServer(Tuner.car, row[2], row[3], row[4] + (row[5] - row[4]) * x)
end)
remote.OnClientEvent:Connect(function(name, path, i, value)
	local t, k = find(Sim.specs[name], path)
	if i then t[k][i] = value else t[k] = value end
	if gui.Enabled and Tuner.car then show() end
end)
function Tuner.open() return gui.Enabled end
function Tuner.toggle(car) gui.Enabled = not gui.Enabled and car ~= nil Tuner.car = car if gui.Enabled then show() end end
function Tuner.set(car) if car ~= Tuner.car then Tuner.car = car if not car then gui.Enabled = false elseif gui.Enabled then show() end end end
return Tuner
