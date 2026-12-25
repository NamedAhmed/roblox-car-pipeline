-- The row of slots you see while you stand at an open boot. Press a thing to take it, press an empty slot to put away what you hold.
local RS, UIS, GuiService = game:GetService("ReplicatedStorage"), game:GetService("UserInputService"), game:GetService("GuiService")
local Seats = require(RS:WaitForChild("CarKit"):WaitForChild("Seats"))
local Panel = {}
local C, FONT = Color3.fromRGB, Font.fromName("BuilderSans", Enum.FontWeight.Medium)
local api, remote, gui, row, title, car, wire
local slots = {}
local function make(class, props, parent) local o = Instance.new(class) for k, v in props do o[k] = v end o.Parent = parent return o end
local function tool() return api.me.Character and api.me.Character:FindFirstChildOfClass("Tool") end
local function paint()
	for n, b in slots do
		local name = car:GetAttribute("Trunk" .. n)
		b.Text = name or ""
		b.BackgroundColor3 = name and C(50, 53, 58) or C(24, 26, 29)
	end
	local hand = tool()
	title.Text = hand and "Pick a slot for the " .. hand.Name or "Take something out"
end
local function show(to, info)
	if to == car then return end
	if wire then wire:Disconnect() wire = nil end
	car = to
	gui.Enabled = car ~= nil
	if not car then GuiService.SelectedObject = nil return end
	for _, b in slots do b:Destroy() end
	table.clear(slots)
	for n = 1, info.slots do
		local b = make("TextButton", { LayoutOrder = n, AutoButtonColor = true, BorderSizePixel = 0, Text = "", TextColor3 = C(240, 241, 243), TextSize = 15, TextWrapped = true, FontFace = FONT }, row)
		make("UICorner", { CornerRadius = UDim.new(0, 8) }, b)
		b.Activated:Connect(function() remote:FireServer(car, car:GetAttribute("Trunk" .. n) and "take" or "put", n) end)
		slots[n] = b
	end
	local wide = math.min(info.slots, 6)
	row.Size = UDim2.fromOffset(wide * 98 - 8, math.ceil(info.slots / 6) * 74 - 8)
	wire = car.AttributeChanged:Connect(function(name) if name:sub(1, 5) == "Trunk" then paint() end end)
	paint()
	if UIS.PreferredInput == Enum.PreferredInput.Gamepad then GuiService.SelectedObject = slots[1] end
end
function Panel.start(a)
	api, remote = a, RS:WaitForChild("Trunk")
	gui = make("ScreenGui", { Name = "TrunkPanel", ResetOnSpawn = false, Enabled = false }, a.me:WaitForChild("PlayerGui"))
	local holder = make("Frame", { AnchorPoint = Vector2.new(.5, 1), Position = UDim2.new(.5, 0, 1, -110), AutomaticSize = Enum.AutomaticSize.XY, BackgroundTransparency = 1 }, gui)
	make("UIListLayout", { HorizontalAlignment = Enum.HorizontalAlignment.Center, Padding = UDim.new(0, 10), SortOrder = Enum.SortOrder.LayoutOrder }, holder)
	make("UIScale", { Scale = math.min(1, workspace.CurrentCamera.ViewportSize.X / 640) }, holder)
	title = make("TextLabel", { Size = UDim2.fromOffset(400, 22), BackgroundTransparency = 1, TextColor3 = C(245, 246, 247), TextStrokeTransparency = .7, TextSize = 18, FontFace = FONT }, holder)
	row = make("Frame", { LayoutOrder = 2, BackgroundTransparency = 1 }, holder)
	make("UIGridLayout", { CellSize = UDim2.fromOffset(90, 66), CellPadding = UDim2.fromOffset(8, 8), SortOrder = Enum.SortOrder.LayoutOrder }, row)
end
local clock = 0
function Panel.update(dt, v)
	clock += dt
	if clock < .12 then return end
	clock = 0
	local r = not v and api.me.Character and api.me.Character:FindFirstChild("HumanoidRootPart")
	local best, found, info = 9, nil, nil
	for root, c in r and api.Visual.cars or {} do
		if c.car:GetAttribute("TrunkOpen") then
			local t = Seats.list(c.look, api.Sim.specs[c.look.spec]).trunk
			local far = t and (root.CFrame * t.at - r.Position).Magnitude or 99
			if far < best then best, found, info = far, c.car, t end
		end
	end
	show(found, info)
	if car then paint() end
end
return Panel
