-- The sky, and what it leaves on cars. workspace attribute Weather: nil (dry), "rain", "storm" or "snow". Grip follows it in kit/Config.weather.
-- Car attributes for everyone to draw: Dirt (dust), Mud, Snow, all 0 to 1. Rain washes them off, and so does a part tagged CarWash.
local RS, Run = game:GetService("ReplicatedStorage"), game:GetService("RunService")
local Kit = RS:WaitForChild("CarKit")
local Rules, Config = require(Kit:WaitForChild("Rules")), require(Kit:WaitForChild("Config"))
local Weather = { order = { "dry", "rain", "storm", "snow" } }
local api
-- per second at 60 km/h, by surface name (Config.surfaces). wet: how much worse in the rain
local GROUND = { road = { .0006 }, grass = { .006, .012 }, dirt = { .022, .03 }, snow = { 0, 0 }, wet = { 0, .001 }, ice = { 0, 0 } }
local ray = RaycastParams.new()
ray.CollisionGroup, ray.IgnoreWater = "WheelRay", true

function Weather.set(name) workspace:SetAttribute("Weather", Config.weather[name] and name or nil) end
function Weather.next()
	local now = table.find(Weather.order, workspace:GetAttribute("Weather") or "dry") or 1
	Weather.set(Weather.order[now % #Weather.order + 1])
end
function Weather.start(a)
	api = a
	local remote = Instance.new("RemoteEvent")
	remote.Name = "WeatherNext"
	remote.OnServerEvent:Connect(function(p) if Run:IsStudio() or p.UserId == game.CreatorId then Weather.next() end end) -- a test tool: games call Weather.set themselves
	remote.Parent = RS
end
local function put(car, name, x)
	x = math.clamp(x, 0, 1)
	local shown = x > .01 and math.round(x * 50) / 50 or nil
	if car:GetAttribute(name) ~= shown then car:SetAttribute(name, shown) end
	return x
end
local levels, clock = {}, 0
function Weather.car(car) car.Destroying:Connect(function() levels[car] = nil end) end
function Weather.step(dt)
	clock += dt
	if clock < .5 then return end
	dt, clock = clock * Rules.dirt, 0
	local sky = workspace:GetAttribute("Weather")
	local rain = sky == "rain" and 1 or sky == "storm" and 2 or 0
	for _, car in api.folder:GetChildren() do
		local root = car.PrimaryPart
		if not root then continue end
		local l = levels[car]
		if not l then l = { Dirt = 0, Mud = 0, Snow = 0 } levels[car] = l end
		for k in l do local a = car:GetAttribute(k) or 0 if math.abs(a - l[k]) > .025 then l[k] = a end end -- somebody washed it, or a script made it dirty
		local speed = root.AssemblyLinearVelocity.Magnitude / Config.S / 16.7
		local g, washed = nil, false
		if speed > .05 then
			local hit = workspace:Raycast(root.Position, Vector3.new(0, -9, 0), ray)
			if hit then
				g = GROUND[(Config.surfaces[hit.Material] or Config.road).name]
				washed = hit.Instance:HasTag("CarWash")
			end
		end
		local s = math.min(speed, 2)
		local dust, mud = g and g[1] or 0, g and g[2] or 0
		if washed then l.Dirt, l.Mud, l.Snow = 0, 0, 0 end
		l.Dirt = put(car, "Dirt", l.Dirt + (rain > 0 and -.02 * rain or dust * s) * dt)
		l.Mud = put(car, "Mud", l.Mud + mud * s * (rain > 0 and 3 or 1) * dt - rain * .004 * dt)
		l.Snow = put(car, "Snow", l.Snow + (sky == "snow" and .022 - math.min(speed, 3) * .012 or -.05 * (1 + rain)) * dt)
	end
end
return Weather
