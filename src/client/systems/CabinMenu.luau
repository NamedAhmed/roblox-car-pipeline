-- Hold T, D-pad down or the touch button: a ring of the less common actions. Point with mouse, right stick or thumb, let go to use.
-- Other features, in start: task.defer(function() api.systems.CabinMenu.entry({ name, order, shown = function(v, seat), state = function(v), use = function(v), outside }) end)
-- v is the car you sit in (seat = seat name), or with outside = true one you stand beside (seat = nil).
local UIS = game:GetService("UserInputService")
local Seats = require(game:GetService("ReplicatedStorage"):WaitForChild("CarKit"):WaitForChild("Seats"))
local GREY, WHITE = Color3.fromRGB(165, 168, 172), Color3.fromRGB(245, 246, 247)
local FONT = Font.fromName("BuilderSans", Enum.FontWeight.Bold)
local Menu = { open = false }
local api, ring, scale, middle, button
local entries, live = {}, {}
local pick, car, thumb, key, was
local function new(class, props, parent) local o = Instance.new(class) for k, v in props do o[k] = v end o.Parent = parent return o end
local function text(size, at)
	return new("TextLabel", { Size = size, Position = at, AnchorPoint = Vector2.one / 2, BackgroundColor3 = Color3.fromRGB(58, 60, 64), BackgroundTransparency = 1, BorderSizePixel = 0, FontFace = FONT, TextColor3 = GREY, TextSize = 17, Text = "" }, ring)
end
function Menu.entry(e) table.insert(entries, e) end -- not "add": Main calls that with every car
function Menu.show()
	local h = api.me.Character and api.me.Character:FindFirstChildOfClass("Humanoid")
	local at = api.current and Seats.of(h)
	local seat = at and at.Name
	car = api.current
	local r, best = h and h.RootPart, 14
	if not car and r then for root, v in api.Visual.cars do local d = (root.Position - r.Position).Magnitude if d < best then best, car = d, v end end end
	if not car then return end
	for _, e in live do e.label:Destroy() end
	table.clear(live)
	for _, e in entries do if (api.current or e.outside) and (not e.shown or e.shown(car, seat)) then table.insert(live, e) end end
	if #live == 0 then return end
	table.sort(live, function(a, b) return (a.order or 99) < (b.order or 99) end)
	local R = math.max(118, #live * 12)
	ring.Size = UDim2.fromOffset(R * 2 + 130, R * 2 + 130)
	scale.Scale = math.min(1, workspace.CurrentCamera.ViewportSize.Y / (R * 2 + 160))
	for n, e in live do
		local a = (n - 1) / #live * math.pi * 2
		e.label = text(UDim2.fromOffset(126, 26), UDim2.new(.5, math.sin(a) * R, .5, -math.cos(a) * R))
		e.label.Text = e.name
		new("UICorner", { CornerRadius = UDim.new(0, 6) }, e.label)
	end
	pick, middle.Text = nil, ""
	ring.Visible, Menu.open, api.cursor = true, true, true
end
function Menu.hide(use)
	if not Menu.open then return end
	Menu.open, api.cursor, ring.Visible, thumb = false, false, false, nil
	if use and pick then
		local ok, e = pcall(pick.use, car)
		if not ok then warn("CabinMenu " .. pick.name .. ": " .. tostring(e)) end
	end
end
function Menu.start(a)
	api = a
	local gui = new("ScreenGui", { Name = "CabinMenu", ResetOnSpawn = false, IgnoreGuiInset = true, DisplayOrder = 5 }, a.me:WaitForChild("PlayerGui"))
	ring = new("Frame", { AnchorPoint = Vector2.one / 2, Position = UDim2.fromScale(.5, .5), BackgroundColor3 = Color3.fromRGB(14, 15, 16), BackgroundTransparency = .25, BorderSizePixel = 0, Visible = false }, gui)
	scale = new("UIScale", {}, ring)
	new("UICorner", { CornerRadius = UDim.new(.5, 0) }, ring)
	middle = text(UDim2.fromOffset(120, 44), UDim2.fromScale(.5, .5))
	middle.TextColor3 = WHITE
	button = new("TextButton", { AnchorPoint = Vector2.new(0, 1), Position = UDim2.new(0, 28, 1, -136), Size = UDim2.fromOffset(52, 52), BackgroundColor3 = Color3.new(), BackgroundTransparency = .62, AutoButtonColor = false, Text = "Menu", TextColor3 = WHITE, TextSize = 15, FontFace = FONT, Visible = false }, gui)
	new("UICorner", { CornerRadius = UDim.new(.5, 0) }, button)
	-- thumb: hold and slide to an entry, or tap the button and then the entry
	local began = 0
	button.InputBegan:Connect(function(i)
		if i.UserInputType ~= Enum.UserInputType.Touch then return end
		if Menu.open then Menu.hide(false) else Menu.show() thumb, began = i, os.clock() end
	end)
	UIS.InputBegan:Connect(function(i) if Menu.open and not thumb and i.UserInputType == Enum.UserInputType.Touch then thumb, began = i, 0 end end)
	UIS.InputEnded:Connect(function(i)
		if i ~= thumb then return end
		if os.clock() - began < .3 then thumb = nil else Menu.hide(true) end
	end)
	key = a.ctx:WaitForChild("Menu")
end
function Menu.leave() Menu.hide(false) end
function Menu.update()
	local touch = UIS.PreferredInput == Enum.PreferredInput.Touch
	button.Visible = touch and api.current ~= nil
	local down = key:GetState() == true -- read here, not from its events: those fire inside the predicted simulation
	if down ~= (was or false) then
		was = down
		if down then Menu.show() else Menu.hide(true) end
	end
	if not Menu.open then return end
	local d, dead = Vector2.zero, 45
	if thumb then d = Vector2.new(thumb.Position.X, thumb.Position.Y) - ring.AbsolutePosition - ring.AbsoluteSize / 2
		if thumb.Position.X < 90 and d.Magnitude > ring.AbsoluteSize.X / 2 then d = Vector2.zero end -- still on the button
	elseif UIS.PreferredInput == Enum.PreferredInput.Gamepad then
		dead = .4
		for _, i in UIS:GetGamepadState(Enum.UserInputType.Gamepad1) do if i.KeyCode == Enum.KeyCode.Thumbstick2 then d = Vector2.new(i.Position.X, -i.Position.Y) end end
		if d.Magnitude < dead then return end -- the stick springs back before the button is let go: keep the choice
	elseif not touch then d = UIS:GetMouseLocation() - workspace.CurrentCamera.ViewportSize / 2 end
	local now
	if d.Magnitude > dead then now = live[math.round((math.atan2(d.X, -d.Y) % (math.pi * 2)) / (math.pi * 2) * #live) % #live + 1] end
	if now ~= pick then
		if pick then pick.label.BackgroundTransparency, pick.label.TextColor3 = 1, GREY end
		if now then now.label.BackgroundTransparency, now.label.TextColor3 = 0, WHITE end
		pick = now
	end
	local word = pick and pick.state and pick.state(car) or ""
	if middle.Text ~= word then middle.Text = word end
end
return Menu
