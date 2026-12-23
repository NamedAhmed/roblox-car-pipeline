-- The small customising panel at the top of the screen. M (or B on a gamepad) while the car is slow. Every tab and choice comes from kit/ModList.
local RS, UIS, Players = game:GetService("ReplicatedStorage"), game:GetService("UserInputService"), game:GetService("Players")
local List = require(RS:WaitForChild("CarKit"):WaitForChild("ModList"))
local Panel = {}
local C, FONT = Color3.fromRGB, Font.fromName("BuilderSans", Enum.FontWeight.Medium)
local BACK, SOFT, LIT, PICK, TEXT, DIM = C(18, 19, 21), C(34, 36, 40), C(50, 53, 58), C(74, 78, 85), C(240, 241, 243), C(166, 170, 176)
local api, remote, car, open
local tab, focus, widgets, tabs = 1, 1, {}, {}
local gui, box, top, row, keys, pill
local function make(class, props, parent) local o = Instance.new(class) for k, v in props do o[k] = v end o.Parent = parent return o end
local function round(o, r) make("UICorner", { CornerRadius = UDim.new(0, r) }, o) return o end
local function strip(y, h, gap)
	local f = make("ScrollingFrame", { Position = UDim2.fromOffset(12, y), Size = UDim2.new(1, -24, 0, h), BackgroundTransparency = 1, BorderSizePixel = 0, ScrollBarThickness = 0, ScrollingDirection = Enum.ScrollingDirection.X, AutomaticCanvasSize = Enum.AutomaticSize.X, CanvasSize = UDim2.new(), SelectionGroup = false, Selectable = false }, box)
	make("UIListLayout", { FillDirection = Enum.FillDirection.Horizontal, Padding = UDim.new(0, gap), VerticalAlignment = Enum.VerticalAlignment.Center, SortOrder = Enum.SortOrder.LayoutOrder }, f)
	return f
end
local function chip(parent, text, press)
	local b = round(make("TextButton", { Size = UDim2.fromOffset(0, 36), AutomaticSize = Enum.AutomaticSize.X, BackgroundColor3 = SOFT, BorderSizePixel = 0, AutoButtonColor = false, Selectable = false, Text = text, TextColor3 = TEXT, FontFace = FONT, TextSize = 16 }, parent), 8)
	make("UIPadding", { PaddingLeft = UDim.new(0, 12), PaddingRight = UDim.new(0, 12) }, b)
	b.Activated:Connect(press)
	return b
end
local function send(key, v) remote:FireServer(key, v) end
local function value(r) local v = car:GetAttribute(r.name) if v == nil then return r.stock end return v end
local function paint() -- which choice is on, which one the gamepad is at
	local pad = UIS.PreferredInput == Enum.PreferredInput.Gamepad
	for n, w in widgets do w.show(pad and n == focus) end
	for n, b in tabs do b.TextColor3 = n == tab and TEXT or DIM b.BackgroundColor3 = n == tab and SOFT or BACK end
end
local function see(f, o) -- scroll so o is in view
	local a, w = o.AbsolutePosition.X - f.AbsolutePosition.X, f.AbsoluteSize.X
	if a < 0 or a + o.AbsoluteSize.X > w then f.CanvasPosition = Vector2.new(math.max(0, f.CanvasPosition.X + a - w / 2 + o.AbsoluteSize.X / 2), 0) end
end
local kinds = {}
local function shade(b, on, at) b.BackgroundColor3 = on and PICK or at and LIT or SOFT end
function kinds.choice(r)
	for _, c in r.choices do
		local function press() send(r.key, c[1]) end
		local b = chip(row, #r.choices == 2 and r.stock == c[1] and "No " .. r.label:lower() or #r.choices == 2 and r.label or c[1], press)
		table.insert(widgets, { b = b, press = press, show = function(at) shade(b, value(r) == c[1], at) end })
	end
end
function kinds.level(r)
	local function press() send(r.key, ((value(r) or 0) + 1) % 4) end
	local b = chip(row, r.label, press)
	b.RichText = true
	table.insert(widgets, { b = b, press = press, show = function(at) b.Text = ("%s  %d"):format(r.label, value(r)) shade(b, value(r) > 0, at) end })
end
local held, last = nil, 0
local function bar(width, set) -- something to drag along; set(0 to 1)
	local b = round(make("TextButton", { Size = UDim2.fromOffset(width, 36), BackgroundColor3 = SOFT, BorderSizePixel = 0, AutoButtonColor = false, Selectable = false, Text = "", ClipsDescendants = true }, row), 8)
	local function move(x, done) if done or os.clock() - last > .09 then last = os.clock() set(math.clamp((x - b.AbsolutePosition.X) / b.AbsoluteSize.X, 0, 1)) end end
	b.InputBegan:Connect(function(i) if i.UserInputType == Enum.UserInputType.MouseButton1 or i.UserInputType == Enum.UserInputType.Touch then held = move move(i.Position.X, true) end end)
	return b
end
function kinds.slider(r)
	local b = bar(230, function(x) send(r.key, r.from + (r.to - r.from) * x) end)
	local fill = round(make("Frame", { BackgroundColor3 = PICK, BorderSizePixel = 0 }, b), 8)
	local name = make("TextLabel", { Position = UDim2.fromOffset(12, 0), Size = UDim2.new(1, -24, 1, 0), BackgroundTransparency = 1, Text = r.label, TextColor3 = TEXT, FontFace = FONT, TextSize = 16, TextXAlignment = Enum.TextXAlignment.Left }, b)
	local num = name:Clone() num.TextXAlignment = Enum.TextXAlignment.Right num.Parent = b
	table.insert(widgets, { b = b, press = function() send(r.key, 0) end, nudge = function(d) send(r.key, value(r) + d * r.step * 2) end, show = function(at)
		local v = value(r)
		fill.Size = UDim2.fromScale((v - r.from) / (r.to - r.from), 1)
		num.Text = ("%g %s"):format(v, r.unit)
		b.BackgroundColor3 = at and LIT or SOFT
	end })
end
function kinds.colour(r)
	for _, c in List.colours do
		local b = round(make("TextButton", { Size = UDim2.fromOffset(36, 36), BackgroundColor3 = c[2], BorderSizePixel = 0, AutoButtonColor = false, Selectable = false, Text = "" }, row), 8)
		local dot = round(make("Frame", { AnchorPoint = Vector2.new(.5, .5), Position = UDim2.fromScale(.5, .5), Size = UDim2.fromOffset(8, 8), BackgroundColor3 = c[2]:ToHSV() and select(3, c[2]:ToHSV()) > .8 and BACK or TEXT, BorderSizePixel = 0 }, b), 4)
		local function press() send(r.key, c[2]) end
		b.Activated:Connect(press)
		table.insert(widgets, { b = b, press = press, show = function(at)
			local now = car:GetAttribute(r.name)
			dot.Visible = at or now == c[2]
			dot.Size = at and UDim2.fromOffset(14, 14) or UDim2.fromOffset(8, 8)
		end })
	end
	local hue = 0
	local function set(x) hue = x send(r.key, Color3.fromHSV(math.min(x, .999), .88, .55)) end
	local b = bar(170, set)
	b.BackgroundColor3 = Color3.new(1, 1, 1)
	local k = {}
	for n = 0, 6 do k[n + 1] = ColorSequenceKeypoint.new(n / 6, Color3.fromHSV(n / 6 % 1, .88, .55)) end
	make("UIGradient", { Color = ColorSequence.new(k) }, b)
	table.insert(widgets, { b = b, press = function() end, nudge = function(d) set((hue + d * .04) % 1) end, show = function() end })
end
local function fill()
	row:ClearAllChildren()
	make("UIListLayout", { FillDirection = Enum.FillDirection.Horizontal, Padding = UDim.new(0, 8), VerticalAlignment = Enum.VerticalAlignment.Center, SortOrder = Enum.SortOrder.LayoutOrder }, row)
	widgets, focus, row.CanvasPosition = {}, 1, Vector2.zero
	local name = List.tabs[tab]
	if name then
		for _, r in List.rows do if r.tab == name and api.systems.Mods.has(Panel.v, r) then kinds[r.kind](r) end end
	else
		local function press() send("Reset") end
		local b = chip(row, "Back to stock", press)
		table.insert(widgets, { b = b, press = press, show = function(at) shade(b, false, at) end })
	end
	for n, w in widgets do w.b.LayoutOrder = n end
	paint()
end
local function openTab(n) tab = (n - 1) % (#List.tabs + 1) + 1 fill() see(top, tabs[tab]) end
local function step(d) if #widgets > 0 then focus = (focus + d - 1) % #widgets + 1 paint() see(row, widgets[focus].b) end end
local function slow() return Panel.v and Panel.v.root.AssemblyLinearVelocity.Magnitude < 6.5 * api.Config.S end
local event
function Panel.show(on)
	on = on and slow() and remote ~= nil and api.systems.Mods ~= nil or false
	if on == open then return end
	open, gui.Enabled, keys.Enabled, api.Hud.quiet = on, on, on, on
	held = nil
	if event then event:Disconnect() event = nil end
	if on then
		car = Panel.v.car
		event = car.AttributeChanged:Connect(function(n) if n == "Paint" or n:sub(1, 4) == "Mod_" then paint() end end)
		openTab(tab)
	end
end
function Panel.toggle() Panel.show(not open) end
-- the mouse is free while the panel is open. Hold the right button to look round the car
function Panel.cursor() return open and not UIS:IsMouseButtonPressed(Enum.UserInputType.MouseButton2) end

function Panel.start(a)
	api = a
	local home = Players.LocalPlayer:WaitForChild("PlayerGui")
	gui = make("ScreenGui", { Name = "CarMods", ResetOnSpawn = false, Enabled = false, ScreenInsets = Enum.ScreenInsets.CoreUISafeInsets }, home)
	box = round(make("Frame", { AnchorPoint = Vector2.new(.5, 0), Position = UDim2.new(.5, 0, 0, 12), Size = UDim2.new(1, -24, 0, 104), BackgroundColor3 = BACK, BackgroundTransparency = .06, BorderSizePixel = 0 }, gui), 14)
	make("UISizeConstraint", { MaxSize = Vector2.new(730, 104) }, box)
	top, row = strip(12, 36, 0), strip(56, 36, 8)
	for n = 1, #List.tabs + 1 do tabs[n] = chip(top, List.tabs[n] or "Stock", function() openTab(n) end) tabs[n].LayoutOrder = n end
	local touch = make("ScreenGui", { Name = "CarModsButton", ResetOnSpawn = false }, home)
	pill = chip(touch, "Customise", Panel.toggle)
	pill.AnchorPoint, pill.Position, pill.Size, pill.BackgroundColor3, pill.Visible = Vector2.new(1, 0), UDim2.new(1, -16, 0, 12), UDim2.fromOffset(0, 44), BACK, false
	keys = make("InputContext", { Name = "CarModsKeys", Priority = 3000, Sink = true, Enabled = false }, home) -- takes these keys from driving while the panel is open
	local K = Enum.KeyCode
	local function key(name, codes, fn)
		local act = make("InputAction", { Name = name, Type = Enum.InputActionType.Bool }, keys)
		for _, c in codes do make("InputBinding", { KeyCode = c }, act) end
		act.Pressed:Connect(fn)
	end
	local function nudge(d) return function() local w = widgets[focus] if w and w.nudge then w.nudge(d) end end end
	key("Before", { K.ButtonL1, K.Q }, function() openTab(tab - 1) end) key("After", { K.ButtonR1, K.E }, function() openTab(tab + 1) end)
	key("Back", { K.DPadLeft, K.Left }, function() step(-1) end) key("Next", { K.DPadRight, K.Right }, function() step(1) end)
	key("More", { K.DPadUp, K.Up }, nudge(1)) key("Less", { K.DPadDown, K.Down }, nudge(-1))
	key("Pick", { K.ButtonA, K.Return }, function() local w = widgets[focus] if w then w.press() end end)
	UIS.InputChanged:Connect(function(i) if held and (i.UserInputType == Enum.UserInputType.MouseMovement or i.UserInputType == Enum.UserInputType.Touch) then held(i.Position.X) end end)
	UIS.InputEnded:Connect(function(i) if held and (i.UserInputType == Enum.UserInputType.MouseButton1 or i.UserInputType == Enum.UserInputType.Touch) then held(i.Position.X, true) held = nil end end)
	a.tap("Mods", Panel.toggle)
	task.spawn(function() remote = RS:WaitForChild("Mods") end)
end
local function driving(v) local s = v.car:FindFirstChild("DriverSeat") local h = s and s.Occupant return h and h.Parent == Players.LocalPlayer.Character end
function Panel.enter(v) Panel.v = driving(v) and v or nil end
function Panel.leave() Panel.show(false) Panel.v = nil end
function Panel.update()
	if open and not slow() then Panel.show(false) end
	pill.Visible = Panel.v ~= nil and UIS.PreferredInput == Enum.PreferredInput.Touch and not open and slow()
end
return Panel
