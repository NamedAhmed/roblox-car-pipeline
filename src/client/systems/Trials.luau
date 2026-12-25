-- Times whatever you do on the test ground and keeps the best for each car in each driving style, so styles can be compared.
-- Nothing to start: 0 to 100, braking and jumps count anywhere. The slalom, drift circle and lap count where they are painted (world/testground.luau).
-- Results are on the big board in the paddock, and pop up at the top of the screen. Kept until you leave.
local S = 3.57
local Trials = { best = {} }
local V = Vector3.new
-- key, heading, unit, true when a bigger number is better
local TESTS = { { "launch", "0-100", "%.2f s" }, { "stop", "100-0", "%.1f m" }, { "slalom", "Slalom", "%.2f s" }, { "drift", "Drift", "%.0f", true }, { "jump", "Jump", "%.1f m", true }, { "lap", "Lap", "%.1f s" } }
local STYLES = { "Fury", "Simcade", "Arcade", "Sim", "Cinematic" }
local api, toast, title, cells, rows
local t = {} -- what is being timed now
local FONT = Font.fromName("BuilderSans", Enum.FontWeight.Bold)
local WHITE, DIM, HOT = Color3.fromRGB(245, 246, 247), Color3.fromRGB(150, 154, 160), Color3.fromRGB(255, 196, 64)
local function label(props, parent)
	local l = Instance.new("TextLabel")
	l.BackgroundTransparency, l.FontFace, l.TextColor3 = 1, FONT, WHITE
	for k, v in props do l[k] = v end
	l.Parent = parent
	return l
end
local function styleOf(v) return v.root:GetAttribute("Style") or v.look.style or "Simcade" end

local function board()
	local v = Trials.shown
	if not (cells and v) then return end
	title.Text = v.look.id
	local mine, now = Trials.best[v.look.id] or {}, styleOf(v)
	for n, s in STYLES do
		rows[n].TextColor3 = s == now and HOT or WHITE
		for k, q in TESTS do
			local x = mine[s] and mine[s][q[1]]
			cells[n][k].Text = x and q[3]:format(x) or "-"
			cells[n][k].TextColor3 = not x and DIM or s == now and HOT or WHITE
		end
	end
end
local shown = 0
local function done(v, n, x)
	local q = TESTS[n]
	local car = Trials.best[v.look.id] or {}
	Trials.best[v.look.id] = car
	local row = car[styleOf(v)] or {}
	car[styleOf(v)] = row
	local old = row[q[1]]
	local better = not old or (q[4] and x > old) or (not q[4] and x < old)
	if better then row[q[1]] = x end
	toast.Text = q[2] .. "   " .. q[3]:format(x) .. (better and "" or "   best " .. q[3]:format(old))
	toast.TextColor3 = better and old and HOT or WHITE
	toast.Visible = true
	shown = 3.5
	board()
end

local function build(spot)
	local g = Instance.new("SurfaceGui")
	g.Name, g.Adornee, g.Face, g.SizingMode, g.PixelsPerStud, g.LightInfluence, g.ResetOnSpawn = "TrialsBoard", spot, Enum.NormalId.Back, Enum.SurfaceGuiSizingMode.PixelsPerStud, 34, .4, false
	local w, h = spot.Size.X * 34, spot.Size.Y * 34
	title = label({ Size = UDim2.fromOffset(w * .9, h * .2), Position = UDim2.fromOffset(w * .03, h * .02), TextSize = h * .14, TextXAlignment = Enum.TextXAlignment.Left, Text = "Test drive" }, g)
	cells, rows = {}, {}
	local left, col, line = w * .2, w * .78 / #TESTS, h * .115
	for k, q in TESTS do label({ Size = UDim2.fromOffset(col, line), Position = UDim2.fromOffset(left + col * (k - 1), h * .24), TextSize = h * .078, TextColor3 = DIM, Text = q[2] }, g) end
	for n, s in STYLES do
		local y = h * .24 + line * n + h * .01
		rows[n] = label({ Size = UDim2.fromOffset(left, line), Position = UDim2.fromOffset(w * .03, y), TextSize = h * .095, TextXAlignment = Enum.TextXAlignment.Left, Text = s }, g)
		cells[n] = {}
		for k in TESTS do cells[n][k] = label({ Size = UDim2.fromOffset(col, line), Position = UDim2.fromOffset(left + col * (k - 1), y), TextSize = h * .095, TextColor3 = DIM, Text = "-" }, g) end
	end
	g.Parent = api.me:WaitForChild("PlayerGui")
	board()
end
function Trials.start(a)
	api = a
	local gui = Instance.new("ScreenGui")
	gui.Name, gui.ResetOnSpawn = "Trials", false
	toast = label({ AnchorPoint = Vector2.new(.5, 0), Position = UDim2.new(.5, 0, 0, 20), Size = UDim2.new(1, -40, 0, 40), TextSize = 30, Text = "", Visible = false }, gui)
	local edge = Instance.new("UIStroke") edge.Transparency, edge.Thickness, edge.Parent = .7, 1.5, toast
	gui.Parent = a.me:WaitForChild("PlayerGui")
	task.spawn(function() local world = workspace:WaitForChild("World", 20) local test = world and world:WaitForChild("Test", 20) local spot = test and test:WaitForChild("Board", 60) if spot then build(spot) end end)
end
function Trials.enter(v)
	table.clear(t)
	Trials.shown = v
	board()
	t.watch = v.root:GetAttributeChangedSignal("Style"):Connect(function() local w = t.watch table.clear(t) t.watch = w board() end) -- a run may not mix two styles
end
function Trials.leave() if t.watch then t.watch:Disconnect() end table.clear(t) end

function Trials.update(dt, v, out)
	if shown > 0 then shown -= dt if shown <= 0 then toast.Visible = false end end
	if not (v and out and out.s and out.con) then return end
	local p, vel = v.root.Position, v.root.AssemblyLinearVelocity / S
	local sp = vel.Magnitude
	local last = t.p or p
	t.p = p
	if (p - last).Magnitude > 60 then local w = t.watch table.clear(t) t.watch, t.p = w, p return end -- put back or moved
	local now = os.clock()
	local on = 0
	for n = 1, 4 do if out.con[n].on then on += 1 end end
	-- launch
	if sp < .4 then t.go = nil t.ready = true elseif t.ready then t.ready = false t.go = now end
	if t.go and sp >= 100 / 3.6 then if on > 0 and p.Y > last.Y - 1 then done(v, 1, now - t.go) end t.go = nil end
	-- braking: from the moment it drops through 100 with the brakes on
	if t.was and t.was >= 100 / 3.6 and sp < 100 / 3.6 and (out.brake or 0) > .05 then t.from = p end
	if t.from then if (out.brake or 0) <= .02 and sp > 2 then t.from = nil elseif sp < .4 then done(v, 2, (p - t.from).Magnitude / S) t.from = nil end end
	t.was = sp
	-- slalom: from one painted line to the other, either way
	if math.abs(p.X + 160) < 26 then
		for _, z in { 222, -272 } do
			if (last.Z - z) * (p.Z - z) < 0 then
				if t.gate and t.gate ~= z then done(v, 3, now - t.slalom) t.gate = nil else t.gate, t.slalom = z, now end
			end
		end
	else t.gate = nil end
	-- drift: angle times distance while sideways round the circle. Ends when it straightens for a second or leaves
	local d = (V(p.X, 0, p.Z) - V(210, 0, -160)).Magnitude
	local lv = v.root.CFrame:VectorToObjectSpace(vel)
	local angle = sp > 5 and math.deg(math.abs(math.atan2(lv.X, -lv.Z))) or 0
	if d < 125 and angle > 12 and angle < 110 and on > 1 then t.score = (t.score or 0) + angle * sp * dt / 10 t.calm = 0
	elseif t.score then t.calm += dt if t.calm > 1 or d > 125 then if t.score > 40 then done(v, 4, t.score) end t.score = nil end end
	-- jump
	if on == 0 and sp > 8 then t.air = t.air or p elseif t.air and on > 1 then local far = (V(p.X, 0, p.Z) - V(t.air.X, 0, t.air.Z)).Magnitude / S if far > 6 then done(v, 5, far) end t.air = nil end
	-- lap: over the line on the long straight, with the far side of the loop in between
	if p.X < -450 then t.far = true end
	if math.abs(p.X - 620) < 24 and last.Z * p.Z < 0 then
		if t.lap and t.far then done(v, 6, now - t.lap) end
		t.lap, t.far = now, false
	end
end
return Trials
