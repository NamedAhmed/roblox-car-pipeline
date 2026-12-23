-- Horn, radio and the indicator tick. Everyone hears the same song at the same moment because the shared clock picks it.
local RS = game:GetService("ReplicatedStorage")
local Stations = require(RS:WaitForChild("CarKit"):WaitForChild("Stations"))
local HORN, REACH = 547270621, 130
local M = {}
local cars = {}
local click, lit
local function new(class, props, parent) local o = Instance.new(class) for k, v in props do o[k] = v end o.Parent = parent return o end
local function wire(a, b) new("Wire", { SourceInstance = a, TargetInstance = b }, a) end
function M.add(v) cars[v] = {} end
function M.remove(v) cars[v] = nil end
local function speaker(v, c)
	if c.out then return end
	c.out = new("AudioEmitter", {}, v.body)
	c.out:SetDistanceAttenuation({ [0] = 1, [15] = .8, [50] = .25, [REACH] = 0 })
	c.horn = new("AudioPlayer", { Asset = "rbxassetid://" .. HORN, Looping = true, Volume = .7 }, v.body)
	c.radio = new("AudioPlayer", { Volume = 0 }, v.body)
	c.muffle = new("AudioFilter", { FilterType = Enum.AudioFilterType.Lowpass12dB, Frequency = 700 }, v.body) -- heard through closed windows
	wire(c.horn, c.out) wire(c.radio, c.muffle) wire(c.muffle, c.out)
end
local function playing(songs) -- song and second, from the clock
	local all = 0
	for _, s in songs do all += s[2] end
	local t = workspace:GetServerTimeNow() % all
	for _, s in songs do
		if t < s[2] then return s[1], t end
		t -= s[2]
	end
end
local wait = 0
function M.update(dt, mine)
	local eye = workspace.CurrentCamera.CFrame.Position
	wait -= dt
	local slow = wait <= 0
	if slow then wait = .5 end
	for v, c in cars do
		local near = (v.root.Position - eye).Magnitude < REACH
		local horn = near and v.car:GetAttribute("Horn") == true
		if horn ~= (c.on or false) then
			c.on = horn
			speaker(v, c)
			if horn then c.horn:Play() else c.horn:Stop() end
		end
		if slow then
			local station = near and Stations[v.car:GetAttribute("Radio") or 0]
			if station then
				speaker(v, c)
				local id, t = playing(station.songs)
				if c.song ~= id then c.song = id c.radio:Stop() c.radio.Asset = "rbxassetid://" .. id end
				if c.radio.IsReady and not c.radio.IsPlaying and t < c.radio.TimeLength - 1 then c.radio.TimePosition = t c.radio:Play() end
				c.radio.Volume = v.car:GetAttribute("RadioVolume") or .6
				local open = v == mine
				for name, h in v.moving do if h.now > .1 and (name:find("^Window") or name:find("^Door")) then open = true end end
				c.muffle.Frequency = open and 12000 or 700
			elseif c.song then c.song = nil c.radio:Stop() end
		end
	end
	local b = mine and mine.car:GetAttribute("Blink") or 0
	local on = b > 0 and ((workspace:GetServerTimeNow() - (mine.car:GetAttribute("BlinkAt") or 0)) % .7) < .35
	if on ~= lit then
		lit = on
		if b > 0 then
			click = click or new("Sound", { SoundId = "rbxasset://sounds/clickfast.wav", Volume = .25 }, workspace)
			click.PlaybackSpeed = on and 1 or .8
			click:Play()
		end
	end
end
return M
