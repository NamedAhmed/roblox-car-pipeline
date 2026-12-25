-- Rain and snow round the camera, the light that goes with them, and the entry in the wheel menu.
local RS, Lighting, Tween = game:GetService("ReplicatedStorage"), game:GetService("Lighting"), game:GetService("TweenService")
local Weather = {}
local NS, NR, C, V = NumberSequence.new, NumberRange.new, Color3.fromRGB, Vector3.new
-- light: what changes in Lighting and Atmosphere, from the dry look
local SKIES = {
	rain = { rate = 520, light = .62, density = .12, tint = C(150, 160, 172), fall = "rain" },
	storm = { rate = 900, light = .38, density = .2, tint = C(110, 120, 134), fall = "rain", wind = V(26, 0, 10) },
	snow = { rate = 260, light = .8, density = .16, tint = C(214, 222, 232), fall = "snow", wind = V(5, 0, 3) },
}
local FALLS = {
	rain = { Texture = "rbxasset://textures/particles/sparkles_main.dds", Orientation = Enum.ParticleOrientation.VelocityParallel, Lifetime = NR(.5, .7), Speed = NR(95, 120), Size = NS(.16), Squash = NS(3.2), Transparency = NS(.62), Color = ColorSequence.new(C(190, 204, 220)), LightInfluence = .7 },
	snow = { Texture = "rbxasset://textures/particles/smoke_main.dds", Orientation = Enum.ParticleOrientation.FacingCamera, Lifetime = NR(3, 4.5), Speed = NR(10, 16), Size = NS(.24), Squash = NS(0), Transparency = NS(.15), Color = ColorSequence.new(C(250, 252, 255)), SpreadAngle = Vector2.new(24, 24), LightInfluence = .8 },
}
local api, cloud, emitter, base, air, sky
local function change()
	sky = SKIES[workspace:GetAttribute("Weather")]
	local info = TweenInfo.new(2)
	Tween:Create(Lighting, info, { Brightness = base.bright * (sky and sky.light or 1), OutdoorAmbient = base.ambient:Lerp(C(120, 128, 140), sky and .5 or 0) }):Play()
	if air then Tween:Create(air, info, { Density = base.density + (sky and sky.density or 0), Color = sky and sky.tint or base.tint }):Play() end
	emitter.Enabled = sky ~= nil
	if not sky then return end
	emitter.SpreadAngle = Vector2.zero
	for k, v in FALLS[sky.fall] do emitter[k] = v end
	emitter.Rate, emitter.Acceleration = sky.rate * (api.phone and .4 or 1), sky.wind or Vector3.zero
end
function Weather.start(a)
	api = a
	api.phone = game:GetService("UserInputService").TouchEnabled and not game:GetService("UserInputService").MouseEnabled
	air = Lighting:FindFirstChildOfClass("Atmosphere")
	base = { bright = Lighting.Brightness, ambient = Lighting.OutdoorAmbient, density = air and air.Density, tint = air and air.Color }
	cloud = Instance.new("Part")
	cloud.Name, cloud.Anchored, cloud.CanCollide, cloud.CanQuery, cloud.CanTouch, cloud.Transparency, cloud.Size = "WeatherCloud", true, false, false, false, 1, V(90, 1, 90)
	emitter = Instance.new("ParticleEmitter")
	emitter.EmissionDirection, emitter.Enabled, emitter.Parent = Enum.NormalId.Bottom, false, cloud
	cloud.Parent = workspace
	workspace:GetAttributeChangedSignal("Weather"):Connect(change)
	if workspace:GetAttribute("Weather") then change() end
	local remote = RS:WaitForChild("WeatherNext")
	task.defer(function()
		local menu = a.systems.CabinMenu
		if menu then menu.entry({ name = "Weather", order = 30, shown = function() return game:GetService("RunService"):IsStudio() or a.me.UserId == game.CreatorId end, state = function() return workspace:GetAttribute("Weather") or "dry" end, use = function() remote:FireServer() end }) end
	end)
end
function Weather.update(_, v)
	if not sky then return end
	local cam = workspace.CurrentCamera.CFrame
	local vel = v and v.root.AssemblyLinearVelocity or Vector3.zero
	local snow = sky.fall == "snow"
	-- hold it ahead of a fast car, or you drive out from under it
	local at = cam.Position + V(cam.LookVector.X, 0, cam.LookVector.Z) * 28 + vel * (snow and 1.1 or .28) - (sky.wind or Vector3.zero) * .4
	cloud.CFrame = CFrame.new(at + V(0, snow and 26 or 38, 0))
end
return Weather
