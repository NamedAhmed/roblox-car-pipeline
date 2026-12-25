-- Every key, button and touch control in one list.
local K = Enum.KeyCode
local BOOL, AXIS, STICK = Enum.InputActionType.Bool, Enum.InputActionType.Direction1D, Enum.InputActionType.Direction2D
-- composite = { up/right key, down/left key }. touch = driven by the on-screen buttons
return {
	{ "Throttle", AXIS, pairs = { { K.W }, { K.Up } }, keys = { K.ButtonR2 }, touch = true },
	{ "Brake", AXIS, pairs = { { K.S }, { K.Down } }, keys = { K.ButtonL2 }, touch = true },
	{ "Steer", AXIS, pairs = { { K.D, K.A }, { K.Right, K.Left } }, keys = {}, touch = true },
	{ "SteerStick", STICK, keys = { K.Thumbstick1 } },
	{ "Hand", BOOL, keys = { K.Space, K.ButtonA }, touch = true },
	{ "Boost", BOOL, keys = { K.LeftShift, K.ButtonX }, touch = true },
	{ "GearUp", BOOL, keys = { K.E, K.ButtonR1 }, touch = true },
	{ "GearDown", BOOL, keys = { K.Q, K.ButtonL1 }, touch = true },
	{ "Reset", BOOL, keys = { K.R, K.DPadUp }, touch = true }, -- special vehicles: between driving and working. With Rules.flip = "key" also: back on its wheels
	{ "Tool", BOOL, keys = { K.MouseLeftButton, K.ButtonX }, touch = true }, -- special vehicles: fire, dig, grab
	{ "Door", BOOL, keys = { K.F, K.ButtonY }, touch = true },
	{ "Camera", BOOL, keys = { K.C, K.ButtonR3 }, touch = true },
	{ "Tune", BOOL, keys = { K.P } },
	{ "Car1", BOOL, keys = { K.One } }, { "Car2", BOOL, keys = { K.Two } }, { "Car3", BOOL, keys = { K.Three } }, { "Car4", BOOL, keys = { K.Four } }, { "Car5", BOOL, keys = { K.Five } },
	{ "Car6", BOOL, keys = { K.Six } }, { "Car7", BOOL, keys = { K.Seven } }, { "Car8", BOOL, keys = { K.Eight } }, { "Car9", BOOL, keys = { K.Nine } }, { "Car10", BOOL, keys = { K.Zero } },
	{ "CarNext", BOOL, keys = { K.RightBracket } }, { "CarBack", BOOL, keys = { K.LeftBracket } }, -- step through every car
	{ "Lights", BOOL, keys = { K.H }, touch = true }, -- off, low, high
	{ "Left", BOOL, keys = { K.Z, K.DPadLeft }, touch = true }, { "Right", BOOL, keys = { K.X, K.DPadRight }, touch = true }, { "Hazard", BOOL, keys = { K.B } },
	{ "Horn", BOOL, keys = { K.G, K.ButtonL3 }, touch = true },
	{ "Menu", BOOL, keys = { K.T, K.DPadDown }, touch = true }, -- hold for the wheel menu
	{ "Use", BOOL, keys = { K.MouseLeftButton, K.ButtonSelect }, touch = true }, -- click the switch you look at, or fire while leaning out
	{ "Lean", BOOL, keys = { K.MouseRightButton, K.ButtonL2 }, touch = true }, -- passengers: hold to lean out and aim
	{ "Swap", BOOL, keys = { K.V }, touch = true }, -- next free seat
	{ "Style", BOOL, keys = { K.N } }, -- next driving style. Gamepad and touch: the wheel menu
	{ "Mods", BOOL, keys = { K.M, K.ButtonB }, touch = true }, -- customise the car you are in
}
