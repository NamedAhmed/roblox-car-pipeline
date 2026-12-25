-- Driving styles: N takes the next one, the wheel menu does the same for gamepad and touch. The name shows for a moment.
local RS = game:GetService("ReplicatedStorage")
local Style = {}
local api, remote, seen
local function nextStyle(v)
	local list = api.Sim.order
	remote:FireServer(list[(table.find(list, api.Sim.style(v.root)) or 0) % #list + 1])
end
local function driving(v, seat) return v ~= nil and seat == "DriverSeat" end
function Style.start(a)
	api = a
	remote = RS:WaitForChild("DriveStyle")
	api.tap("Style", function() if api.current and not api.Hud.passenger then nextStyle(api.current) end end)
	task.defer(function() api.systems.CabinMenu.entry({ name = "Driving style", order = 12, shown = driving, state = function(v) return api.Sim.style(v.root) end, use = nextStyle }) end)
end
function Style.enter(v) seen = api.Sim.style(v.root) end
function Style.update(_, v)
	if not v then return end
	local now = api.Sim.style(v.root)
	if now == seen then return end
	seen = now
	local note = now .. (v.spec.gears.manual and "   E up   Q down" or "")
	api.Hud.note = note
	task.delay(2.5, function() if api.Hud.note == note then api.Hud.note = nil end end)
end
return Style
