-- The door prompt and the touch controls. The dials are in systems/Gauges.
local Hud = {}
local Players, UIS = game:GetService("Players"), game:GetService("UserInputService")
local me = Players.LocalPlayer
local gui = Instance.new("ScreenGui")
gui.Name, gui.ResetOnSpawn, gui.IgnoreGuiInset, gui.ScreenInsets = "CarHud", false, true, Enum.ScreenInsets.DeviceSafeInsets
local FONT = Font.fromName("BuilderSans", Enum.FontWeight.Bold)
local WHITE = Color3.fromRGB(245, 246, 247)
local function make(class, props, parent) local o = Instance.new(class) for k, v in props do o[k] = v end o.Parent = parent return o end
local function text(props, parent)
	local t = make("TextLabel", { BackgroundTransparency = 1, FontFace = FONT, TextColor3 = WHITE, TextXAlignment = Enum.TextXAlignment.Right, TextYAlignment = Enum.TextYAlignment.Bottom }, parent)
	for k, v in props do t[k] = v end
	make("UIStroke", { Color = Color3.new(0, 0, 0), Transparency = .78, Thickness = 1.5 }, t)
	return t
end
local hint = text({ AnchorPoint = Vector2.new(.5, 1), Position = UDim2.new(.5, 0, 1, -48), Size = UDim2.fromOffset(700, 30), TextSize = 22, TextXAlignment = Enum.TextXAlignment.Center, Text = "", Visible = false }, gui)
gui.Parent = me:WaitForChild("PlayerGui")

-- touch
local pad = make("Frame", { Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1, Visible = false }, gui)
local ctx
local function fire(name, v) local a = ctx and ctx:FindFirstChild(name) local b = a and a:FindFirstChild("Touch") if b then b:Fire(v) end end
local steer = { L = false, R = false }
local function button(label, x, y, w, anchorRight, down, up)
	local b = make("TextButton", { AnchorPoint = Vector2.new(anchorRight and 1 or 0, 1), Position = UDim2.new(anchorRight and 1 or 0, x, 1, y), Size = UDim2.fromOffset(w, w), BackgroundColor3 = Color3.new(0, 0, 0), BackgroundTransparency = .62, AutoButtonColor = false, Text = label, TextColor3 = WHITE, FontFace = FONT, TextSize = w > 70 and 26 or 17 }, pad)
	make("UICorner", { CornerRadius = UDim.new(.5, 0) }, b)
	local held
	b.InputBegan:Connect(function(i) if i.UserInputType == Enum.UserInputType.Touch or i.UserInputType == Enum.UserInputType.MouseButton1 then held = i b.BackgroundTransparency = .4 down() end end)
	UIS.InputEnded:Connect(function(i) if held and i == held then held = nil b.BackgroundTransparency = .62 up() end end)
end
local function turn() fire("Steer", (steer.R and 1 or 0) - (steer.L and 1 or 0)) end
button("‹", 28, -32, 86, false, function() steer.L = true turn() end, function() steer.L = false turn() end)
button("›", 130, -32, 86, false, function() steer.R = true turn() end, function() steer.R = false turn() end)
local function hold(name, v, off) return function() fire(name, v) end, function() fire(name, off) end end
do
	local a, b = hold("Throttle", 1, 0) button("Go", -28, -44, 92, true, a, b)
	a, b = hold("Brake", 1, 0) button("Stop", -136, -32, 78, true, a, b)
	a, b = hold("Hand", true, false) button("Drift", -36, -152, 64, true, a, b)
	a, b = hold("Boost", true, false) button("Boost", -116, -128, 60, true, a, b)
	a, b = hold("GearUp", true, false) button("+", -36, -236, 52, true, a, b)
	a, b = hold("GearDown", true, false) button("-", -100, -224, 52, true, a, b)
end
function Hud.setContext(c) ctx = c end
-- hints are written for the keyboard and said again for a controller. On a phone the buttons speak for themselves
local PAD = { { "^F  ", "Y  " }, { "^Hold F  ", "Hold Y  " } }
local DRIVE = "RT and LT drive   A handbrake   RS click camera   B customise   Y get out"
local function words(t)
	local now = UIS.PreferredInput
	if now == Enum.PreferredInput.KeyboardAndMouse then return t end
	if t:find("^WASD") then return now == Enum.PreferredInput.Gamepad and DRIVE or "" end
	if t:find("^Right mouse") then return now == Enum.PreferredInput.Gamepad and "LT lean out   Y get out" or "" end
	for _, w in PAD do t = t:gsub(w[1], now == Enum.PreferredInput.Gamepad and w[2] or "") end
	return t
end
function Hud.update(v, out, near)
	local driving = v ~= nil
	local touch = UIS.PreferredInput == Enum.PreferredInput.Touch
	pad.Visible = driving and touch and not Hud.quiet and not Hud.passenger
	hint.Visible = Hud.note ~= nil or (not driving and near ~= nil)
	hint.Text = words(Hud.note or near or "")
end
return Hud
