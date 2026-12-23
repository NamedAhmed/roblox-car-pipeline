-- Smoke and marks for every car near you, and gamepad rumble for yours. Far cars are looked at less often and give less smoke.
local Haptic, UIS = game:GetService("HapticService"), game:GetService("UserInputService")
local here = script.Parent.Parent
local Wheels, Smoke, Skids = require(here:WaitForChild("Wheels")), require(here:WaitForChild("Smoke")), require(here:WaitForChild("Skids"))
local Tyres = {}
local NEAR, MARKS, FAR, MOST = 60, 220, 380, 8 -- studs: full detail, last marks, last smoke. MOST: cars at once
local PAD, LOW, HIGH = Enum.UserInputType.Gamepad1, Enum.VibrationMotor.Large, Enum.VibrationMotor.Small
local api
function Tyres.start(a) api = a end

local sent = { [LOW] = 0, [HIGH] = 0 }
local function motor(m, x)
	if math.abs(x - sent[m]) > .03 or x == 0 and sent[m] ~= 0 then sent[m] = x Haptic:SetMotor(PAD, m, x) end
end
local function quiet(v)
	if v.tyre and v.tyre.busy then
		v.tyre.busy = false
		Smoke.stop(v)
		for n = 1, 4 do Skids.finish(v.tyre[n]) end
	end
end
Tyres.remove = quiet
function Tyres.leave() motor(LOW, 0) motor(HIGH, 0) end

local list = {}
local function closer(a, b) return a.far < b.far end
function Tyres.update(dt, mine)
	local eye = workspace.CurrentCamera.CFrame.Position
	Smoke.begin(dt)
	table.clear(list)
	for _, v in api.Visual.cars do
		if v.shown then
			v.far = v == mine and 0 or (v.shown.Position - eye).Magnitude
			if v.far < FAR and not v.root.Anchored then table.insert(list, v) else quiet(v) end
		end
	end
	if #list > 1 then table.sort(list, closer) end
	for k, v in list do
		if k > MOST then quiet(v) continue end
		local far = v.far
		v.tick = (v.tick or 0) + dt
		if far > NEAR and v.tick < (far > 160 and .12 or .045) then continue end
		local step = v.tick
		v.tick = 0
		local t = Wheels.read(step, v, far < NEAR and .06 or .15)
		t.busy = true
		local level = 1 - .7 * math.clamp((far - NEAR) / (FAR - NEAR), 0, 1)
		Smoke.car(v, t, level, eye)
		local feel = v.look.feel
		for n = 1, 4 do
			if far < MARKS then Skids.wheel(step, v, t, t[n], feel and feel.marks or 1) else Skids.finish(t[n]) end
		end
	end
	Skids.age()
	local m = api.Chase.motion
	if mine and m and UIS.PreferredInput == Enum.PreferredInput.Gamepad then motor(LOW, m.rumbleLow or 0) motor(HIGH, m.rumbleHigh or 0) else motor(LOW, 0) motor(HIGH, 0) end
end

if game:GetService("RunService"):IsStudio() then -- for tools/drift.py: what the smoke and marks are doing now
	local f = Instance.new("BindableFunction")
	f.Name, f.Parent = "ProbeFeel", game:GetService("ReplicatedStorage")
	f.OnInvoke = function()
		local o = {}
		for _, v in list do
			local t, w = v.tyre, {}
			if t then for n = 1, 4 do w[n] = ("%.1f/%.1f"):format(t[n].slip, t[n].heat) end table.insert(o, ("%s %s %s"):format(v.car.Name, t.live and "live" or "guessed", table.concat(w, " "))) end
		end
		local m = api.Chase.motion
		return ("screen cost %.1f, share %.2f, %d marks | %s | shake move %.4f m turn %.3f deg, rumble %.2f %.2f"):format(Smoke.spent or 0, Smoke.share or 1, Skids.count or 0, table.concat(o, ", "), m and m.move and m.move.Magnitude or 0, m and m.turn and math.deg(m.turn.Magnitude) or 0, m and m.rumbleLow or 0, m and m.rumbleHigh or 0)
	end
end
return Tyres
