-- Everything a switch, a key or the wheel menu can do. One row = one action, server and client both read it.
-- kind: toggle (attr is value or 0), hold (attr true while pressed), lever (steps through states), dial (min to max), part (opens Open_<name>).
-- key: input action that also works it. menu: place in the wheel menu. driver: driver only. slow: not above this many km/h. outside: also from beside the car.
local Stations = require(script.Parent:WaitForChild("Stations"))
local radio = { "off" }
for _, s in Stations do table.insert(radio, s.name) end
return {
	Lights = { label = "Headlights", kind = "lever", attr = "Lights", states = { "off", "low", "high" }, key = "Lights", menu = 1 },
	Left = { label = "Left indicator", kind = "toggle", attr = "Blink", value = 1, stamp = "BlinkAt", key = "Left", driver = true, menu = 2 },
	Right = { label = "Right indicator", kind = "toggle", attr = "Blink", value = 2, stamp = "BlinkAt", key = "Right", driver = true, menu = 3 },
	Hazard = { label = "Hazards", kind = "toggle", attr = "Blink", value = 3, stamp = "BlinkAt", key = "Hazard", menu = 4 },
	Horn = { label = "Horn", kind = "hold", attr = "Horn", key = "Horn", driver = true },
	Radio = { label = "Radio", kind = "lever", attr = "Radio", states = radio, menu = 5, hide = #Stations == 0 },
	Volume = { label = "Volume", kind = "dial", attr = "RadioVolume", min = .2, max = 1, step = .2, start = .6, hide = #Stations == 0 },
	WindowFL = { label = "Left window", kind = "part", menu = 6 },
	WindowFR = { label = "Right window", kind = "part", menu = 7 },
	WindowRL = { label = "Rear left window", kind = "part", menu = 8 },
	WindowRR = { label = "Rear right window", kind = "part", menu = 9 },
	Bonnet = { label = "Bonnet", kind = "part", slow = 10, outside = true, menu = 10 },
	Boot = { label = "Boot", kind = "part", slow = 10, outside = true, menu = 11 },
}
