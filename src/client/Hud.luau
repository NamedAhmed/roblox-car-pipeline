-- Speed, gear, revs, boost, a door prompt and touch controls. Nothing else.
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
local dash = make("Frame", { AnchorPoint = Vector2.new(1, 1), Position = UDim2.new(1, -36, 1, -32), Size = UDim2.fromOffset(230, 110), BackgroundTransparency = 1, Visible = false }, gui)
local scale = make("UIScale", {}, dash)
local speed = text({ Size = UDim2.fromOffset(160, 70), Position = UDim2.fromOffset(0, 6), TextSize = 76, Text = "0" }, dash)
text({ Size = UDim2.fromOffset(60, 20), Position = UDim2.fromOffset(170, 52), TextSize = 17, Text = "km/h", TextXAlignment = Enum.TextXAlignment.Left, TextTransparency = .25 }, dash)
local gear = text({ Size = UDim2.fromOffset(60, 34), Position = UDim2.fromOffset(170, 18), TextSize = 32, Text = "1", TextXAlignment = Enum.TextXAlignment.Left }, dash)
local function bar(y, h, colour)
	local back = make("Frame", { Position = UDim2.fromOffset(0, y), Size = UDim2.new(1, 0, 0, h), BackgroundColor3 = Color3.new(0, 0, 0), BackgroundTransparency = .6, BorderSizePixel = 0 }, dash)
	local fill = make("Frame", { Size = UDim2.fromScale(0, 1), BackgroundColor3 = colour, BorderSizePixel = 0 }, back)
	make("UICorner", { CornerRadius = UDim.new(1, 0) }, back) make("UICorner", { CornerRadius = UDim.new(1, 0) }, fill)
	return back, fill
end
local _, revs = bar(84, 6, WHITE)
local boostBack, boost = bar(98, 6, Color3.fromRGB(255, 176, 32))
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
function Hud.update(v, out, near)
	local driving = v ~= nil
	local touch = UIS.PreferredInput == Enum.PreferredInput.Touch
	dash.Visible = driving and not (Hud.quiet and touch) -- quiet: the customising panel is open and needs the room
	pad.Visible = driving and touch and not Hud.quiet
	dash.AnchorPoint, dash.Position = touch and Vector2.new(.5, 0) or Vector2.new(1, 1), touch and UDim2.new(.5, 0, 0, 14) or UDim2.new(1, -36, 1, -32)
	scale.Scale = touch and .7 or 1
	hint.Visible = Hud.note ~= nil or (not driving and near ~= nil)
	hint.Text = Hud.note or (near and "F  Drive the " .. near or "")
	if not (driving and out and out.s) then return end
	local s, spec = out.s, v.spec
	speed.Text = tostring(math.floor(math.abs(out.vf) * 3.6 + .5))
	gear.Text = s.gear < 0 and "R" or tostring(math.floor(s.gear))
	local r = math.clamp(s.rpm / spec.engine.redline, 0, 1)
	revs.Size = UDim2.fromScale(r, 1)
	revs.BackgroundColor3 = r > .93 and Color3.fromRGB(255, 70, 52) or WHITE
	boostBack.Visible = spec.boost ~= nil
	if spec.boost then boost.Size = UDim2.fromScale(s.boost, 1) end
end
return Hud
