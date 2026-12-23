-- Customisation, server side. Checks every change, keeps it in attributes on the car (Paint, Mod_*) and turns it into driving numbers on Root.
-- Mods.get(car) -> small table that fully describes the car. Mods.apply(car, table) dresses a car from one. Mods.reset(car).
local Players, RS = game:GetService("Players"), game:GetService("ReplicatedStorage")
local List = require(RS:WaitForChild("CarKit"):WaitForChild("ModList"))
local Mods = {}
local api
local NONE = {}

function Mods.get(car)
	local t = {}
	for _, r in List.rows do t[r.key] = car:GetAttribute(r.name) end
	return t
end
local function drive(car)
	local root = car:FindFirstChild("Root")
	if not root then return end
	local _, a = List.tune(Mods.get(car))
	local _, stock = List.tune(NONE)
	local plain = true
	for k, v in a do if v ~= stock[k] then plain = false end end
	for k, v in a do local new = if plain then nil else v if root:GetAttribute(k) ~= new then root:SetAttribute(k, new) end end
	if root.Anchored then root.Anchored = false root:SetAttribute("quiet", 0) end -- let a parked car settle on its new springs
end
local function put(car, row, v)
	if car:GetAttribute(row.name) == v then return end
	car:SetAttribute(row.name, v)
	if row.slot then car:SetAttribute("Broken_" .. row.key, nil) end -- a new one is whole again
end
-- one change. Returns true when it was accepted
function Mods.set(car, key, value)
	local row = List.byKey[key]
	if not row then return false end
	local v = List.clean(row, value)
	if v == false then return false end
	put(car, row, v)
	drive(car)
	return true
end
-- the whole car at once: what is left out goes back to stock.
function Mods.apply(car, set)
	for _, r in List.rows do local v = List.clean(r, set[r.key]) put(car, r, v or nil) end
	drive(car)
end
function Mods.reset(car) Mods.apply(car, NONE) end

local function slow(car) return car.Root.AssemblyLinearVelocity.Magnitude < 25 / 3.6 * api.Config.S end
local budget = {} -- a few changes a second each: sliding along a colour bar is the busiest thing allowed
local function ask(player, key, value)
	local now, b = os.clock(), budget[player]
	if not b then b = { left = 30, at = now } budget[player] = b end
	b.left = math.min(30, b.left + (now - b.at) * 15)
	b.at = now
	if b.left < 1 or type(key) ~= "string" then return end
	b.left -= 1
	local h = player.Character and player.Character:FindFirstChildOfClass("Humanoid")
	local seat = h and h.SeatPart
	local car = seat and seat.Name == "DriverSeat" and seat.Parent
	if not car or car.Parent ~= api.folder or not slow(car) then return end
	if key == "Reset" then Mods.reset(car) return end
	Mods.set(car, key, value)
end

function Mods.start(a)
	api = a
	local remote = Instance.new("RemoteEvent")
	remote.Name = "Mods"
	remote.OnServerEvent:Connect(ask)
	remote.Parent = RS
	Players.PlayerRemoving:Connect(function(p) budget[p] = nil end)
end
return Mods
