-- Draws everyone in and on the cars: getting in and out, hands on the wheel, heads that look around, leaning out. All poses are in the car's own space, so nobody shakes.
local Players, RS, UIS = game:GetService("Players"), game:GetService("ReplicatedStorage"), game:GetService("UserInputService")
local Kit = RS:WaitForChild("CarKit")
local Seats, Config = require(Kit:WaitForChild("Seats")), require(Kit.Config)
local V, ANG, S = Vector3.new, CFrame.Angles, Config.S
local People = { riders = {} } -- riders[player] = record. record.gunAt: hand and aim in car space while leaning
local api, me, Visual_sit
local foot, sent, sentAt, asked = {}, V(9, 9, 0), 0, 0
local parts, frames = {}, {}
local SCALE = .72 -- blocky avatars are about twice as wide as a real car seat, so they are drawn a little smaller inside
local function smooth(x) x = math.clamp(x, 0, 1) return x * x * (3 - 2 * x) end

-- one limb from joint a to b. la, lb: the same joints inside the part. front: where its front faces
local function bone(la, lb, a, b, front, face)
	return CFrame.lookAt(a, b, front) * CFrame.lookAt(la, lb, face):Inverse()
end
local FACE = V(0, 0, -1)
local function limb(out, rig, root, up, low, tip, target, pole, tipRot)
	local j1, j2, j3 = rig[up], rig[low], rig[tip]
	local a = (root * j1.a).Position
	local l1, l2 = (j2.a.Position - j1.b.Position).Magnitude, (j3.a.Position - j2.b.Position).Magnitude
	local d = target - a
	local len = math.clamp(d.Magnitude, math.abs(l1 - l2) + .05, (l1 + l2) * .995)
	local dir = d.Magnitude > .01 and d.Unit or -Vector3.yAxis
	local side = pole - dir * pole:Dot(dir)
	side = side.Magnitude > .01 and side.Unit or Vector3.zAxis
	local x = (l1 * l1 - l2 * l2 + len * len) / (2 * len)
	local mid, last = a + dir * x + side * math.sqrt(math.max(l1 * l1 - x * x, 0)), a + dir * len
	local front = up:find("Leg") and side or -side
	out[up] = bone(j1.b.Position, j2.a.Position, a, mid, front, FACE)
	out[low] = bone(j2.b.Position, j3.a.Position, mid, last, front, FACE)
	out[tip] = CFrame.new(last) * (tipRot or out[low].Rotation) * CFrame.new(-j3.b.Position)
end
-- T: hip, turn (pitch, yaw, roll of the hips), chest (same), look (yaw, pitch), hl hr fl fr (wrists and ankles)
local KEYS = { "hip", "turn", "chest", "look", "hl", "hr", "fl", "fr" }
local function solve(R, T)
	local o, rig = R.out, R.rig
	local hips = CFrame.new(T.hip) * ANG(0, T.turn.Y, 0) * ANG(T.turn.X, 0, T.turn.Z)
	local low = hips * CFrame.new(-(rig.LeftUpperLeg.a.Position + rig.RightUpperLeg.a.Position) / 2)
	local chest = low * rig.UpperTorso.a * ANG(0, T.chest.Y, 0) * ANG(T.chest.X, 0, T.chest.Z) * rig.UpperTorso.b:Inverse()
	o.LowerTorso, o.UpperTorso, o.HumanoidRootPart = low, chest, low
	local neck = chest * rig.Head.a
	local want = ANG(0, T.turn.Y + math.clamp(T.look.X, -1.9, 1.9), 0) * ANG(T.look.Y, 0, 0)
	o.Head = CFrame.new(neck.Position) * want * CFrame.new(-rig.Head.b.Position)
	limb(o, rig, chest, "LeftUpperArm", "LeftLowerArm", "LeftHand", T.hl, hips:VectorToWorldSpace(V(-.6, -1, .3)))
	limb(o, rig, chest, "RightUpperArm", "RightLowerArm", "RightHand", T.hr, hips:VectorToWorldSpace(V(.6, -1, .3)))
	local knee = hips:VectorToWorldSpace(V(0, 1, -.6))
	limb(o, rig, low, "LeftUpperLeg", "LeftLowerLeg", "LeftFoot", T.fl, knee, CFrame.Angles(0, T.turn.Y, 0))
	limb(o, rig, low, "RightUpperLeg", "RightLowerLeg", "RightFoot", T.fr, knee, CFrame.Angles(0, T.turn.Y, 0))
end
local function standing(T, R, cf) -- on foot at cf, the root part seen from the car
	local _, yaw = cf:ToOrientation()
	local c = CFrame.new(cf.Position) * ANG(0, yaw, 0)
	T.hip, T.turn, T.chest, T.look = c * V(0, -.75 * R.size, 0), V(0, yaw, 0), Vector3.zero, Vector3.zero
	T.hl, T.hr = c * V(-1.3 * R.size, -1 * R.size, 0), c * V(1.3 * R.size, -1 * R.size, 0)
	T.fl, T.fr = c * V(-.45 * R.size, -.75 * R.size - R.leg, 0), c * V(.45 * R.size, -.75 * R.size - R.leg, 0)
end

-- One pose per kind of seat. s: the seat's row, look: yaw and pitch from the car's front
local POSE = {}
function POSE.sit(T, R, s, look)
	local z = R.size
	T.hip = s.hip + V(0, .28 * z, 0)
	T.turn, T.chest = V(.12, 0, 0), V(.05, math.clamp(look.X * .35, -.6, .6), 0)
	T.look = look
	local y, f = s.floor + R.sole, math.min(s.legs, R.leg * .95)
	T.fl, T.fr = V(s.hip.X - .4 * z, y, s.hip.Z - f), V(s.hip.X + .4 * z, y, s.hip.Z - f)
	local lap = V(0, .62 * z, -R.thigh * .75)
	T.hl, T.hr = T.hip + lap - V(.42 * z, 0, 0), T.hip + lap + V(.42 * z, 0, 0)
end
function POSE.drive(T, R, s, look)
	POSE.sit(T, R, s, look)
	T.chest = V(.05, math.clamp(look.X * .15, -.2, .2), 0)
	local v = R.v
	local at = v.offset * (v.wheelAt or CFrame.lookAlong(s.eye - v.offset.Position + V(0, -1.05, -1.9), V(0, .34, .94)))
	local reach = R.arm * .96
	local gap = (at.Position - (T.hip + V(0, R.back, 0))).Magnitude - reach
	if gap > 0 then T.hip -= V(0, 0, math.min(gap * 1.2, .9)) end
	for n, key in { "hr", "hl" } do -- the hands hold the rim, and take a new grip when they have turned too far
		local home = n == 1 and math.pi - .25 or .25
		local g = R.grip[n]
		local turn = v.hand or 0
		if math.abs(g.on - turn - home) > 1.2 and g.t >= 1 and R.grip[3 - n].t >= 1 then g.from, g.t = g.on - turn, 0 g.on = home + turn - math.sign(g.on - turn - home) * .4 end
		g.t = math.min(g.t + R.dt * 6, 1)
		local a = g.on - turn
		if g.t < 1 then a = g.from + (a - g.from) * smooth(g.t) end
		T[key] = at * V(math.cos(a) * R.rim, math.sin(a) * R.rim, -.12 - .25 * math.sin(g.t * math.pi))
	end
end
function POSE.ride(T, R, s, look) -- crouched on the back, holding on
	local w = R.v.sway or Vector3.zero
	local up = s.kind == "stand" and R.leg * .92 or R.leg * .5
	T.hip = V(s.at.X, s.floor + R.sole + up, s.at.Z + .3) + V(w.X * .8, 0, w.Z * .5)
	T.turn, T.chest = V(-.3 + w.Z * .4, 0, -w.X * .5), V(-.1, math.clamp(look.X * .35, -.6, .6), 0)
	T.look = look
	local y = s.floor + R.sole
	T.fl, T.fr = V(s.at.X - .5, y, s.at.Z - .4), V(s.at.X + .5, y, s.at.Z + .4)
	local g = s.grip or T.hip + V(0, .6, -1.4)
	T.hl, T.hr = g - V(.5, 0, 0), g + V(.5, 0, 0)
end
POSE.stand = POSE.ride
local function aiming(T, R, s, look) -- both hands on the gun. Inside a car the body goes out of the window first
	if s.window then
		T.hip = V(s.side * (R.list.wide - .75), s.sill.Y - .1, s.hip.Z)
		T.turn, T.chest = V(0, 0, -s.side * .25), V(-.1, math.clamp(look.X * .6, -1.2, 1.2), -s.side * .15)
	end
	T.look = look
	local dir = (ANG(0, look.X, 0) * ANG(look.Y, 0, 0)).LookVector
	local from = T.hip + V(s.window and s.side * .45 or 0, R.back + .1, 0)
	local hand = from + dir * (R.arm * .85 - (R.kick or 0) * 3)
	local right = dir:Cross(Vector3.yAxis)
	right = right.Magnitude > .05 and right.Unit or Vector3.xAxis
	T.hr, T.hl = hand + right * .06, hand - right * .12 - V(0, .08, 0)
	R.gunAt = CFrame.lookAlong(hand + dir * .3 + V(0, .12, 0), dir) * ANG((R.kick or 0) * 2, 0, 0)
end

---- getting in and out: one timeline, played forwards or backwards. A: on foot, B: in the seat. u: 0 outside, 1 seated
-- Walk to the door, take the handle, draw it back, one leg in, duck under the roof, sit, pull the other leg in and the door shut.
local TIMES = { 0, .22, .38, .60, .80, 1 }
local function curve(keys, u) -- a smooth line through the keys, no stops between them
	local i = 1
	while i < #TIMES - 1 and u > TIMES[i + 1] do i += 1 end
	local t0, t1 = TIMES[i], TIMES[i + 1]
	local h = t1 - t0
	local a, b = keys[i], keys[i + 1]
	local m0 = i > 1 and (b - keys[i - 1]) / (t1 - TIMES[i - 1]) or Vector3.zero
	local m1 = i + 2 <= #TIMES and (keys[i + 2] - a) / (TIMES[i + 2] - t0) or Vector3.zero
	local x = math.clamp((u - t0) / h, 0, 1)
	local x2, x3 = x * x, x * x * x
	return a * (2 * x3 - 3 * x2 + 1) + m0 * (h * (x3 - 2 * x2 + x)) + b * (3 * x2 - 2 * x3) + m1 * (h * (x3 - x2))
end
local function step(a, b, c, u, t0, t1, t2, t3) -- a foot stands still, or it is in the air on its way to the next place
	local from, to, x
	if u < t2 then from, to, x = a, b, (u - t0) / (t1 - t0) else from, to, x = b, c, (u - t2) / (t3 - t2) end
	x = math.clamp(x, 0, 1)
	local far = math.min((to - from).Magnitude, 2.5)
	return from:Lerp(to, smooth(x)) + V(0, math.sin(x * math.pi) * far * .22, 0)
end
local function boarding(T, R, A, u) -- T comes in as the seat pose B and goes out as the pose at u
	local s, side, wide = R.s, R.s.side, R.list.wide
	local z, H, ground = s.hip.Z, A.hip.Y, math.min(A.fl.Y, A.fr.Y)
	local size = R.size
	local b = {}
	for _, k in KEYS do b[k] = T[k] end
	local yaw = side * 1.05
	local near = A.turn.Y + math.pi -- do not spin the long way round
	local y0 = yaw + math.round((A.turn.Y - yaw) / (2 * math.pi)) * 2 * math.pi
	local spin = y0 - yaw
	local out = V(side * (wide + 1.0), H, z + .15)
	local pull = V(side * (wide + 1.35), H - .08, z + .75)
	local duck = V(side * math.max(wide - .45, math.abs(b.hip.X) + .35), b.hip.Y + math.min(.75, (H - b.hip.Y) * .5), z + .12)
	T.hip = curve({ A.hip, out, pull, duck, b.hip + V(side * .12, .06, .04), b.hip }, u)
	T.turn = curve({ A.turn, V(0, y0, 0), V(0, y0 - side * .25, 0), V(-.1, spin + side * .55, side * .12), V(.02, spin + side * .28, 0), b.turn + V(0, spin, 0) }, u)
	if spin ~= 0 and u >= 1 then T.turn = b.turn end
	T.chest = curve({ A.chest, V(-.10, 0, 0), V(.04, -side * .12, 0), V(-.78, -side * .2, 0), V(-.42, side * .15, 0), b.chest }, u)
	T.look = curve({ A.look, V(-side * .3, -.35, 0), V(-side * .2, -.35, 0), V(side * .1, -.1, 0), V(side * .5, -.35, 0), b.look }, u)
	-- the hand nearer the tail works the door, the other one goes ahead to the wheel
	local handle = V(side * (wide + .05), ground + 2.45 * size, z + .1)
	local edge = V(side * (wide + 1.05), handle.Y, z - .45)
	local pullIn = V(side * (wide + .35), b.hip.Y + .75 * size, z - 1.5)
	local work, lead = side < 0 and "hr" or "hl", side < 0 and "hl" or "hr"
	local hang = V(side * (wide + 1.6), H - .35 * size, z + .5)
	local roof = V(side * (wide - .3), R.list.roof - .1, z - .7)
	T[work] = curve({ A[work], handle, edge, roof, b[work]:Lerp(b.hip + V(0, .8, -.8), .4), b[work] }, u)
	T[lead] = curve({ A[lead], hang, hang + V(0, 0, .5), b[lead]:Lerp(duck, .35), pullIn, b[lead] }, u)
	if s.kind ~= "drive" then T[lead], T[work] = T[work], T[lead] T[work] = curve({ A[work], handle, edge, roof, pullIn, b[work] }, u) T[lead] = curve({ A[lead], hang, hang, b[lead] + V(0, .5, 0), b[lead], b[lead] }, u) end
	-- feet: the one nearer the nose goes in first
	local first, last = side < 0 and "fl" or "fr", side < 0 and "fr" or "fl"
	if side * (b[first].X - b[last].X) > 0 then first, last = last, first end
	T[first] = step(A[first], V(side * (wide + .75), ground, z - .25), b[first], u, 0, .13, .40, .60)
	T[last] = step(A[last], V(side * (wide + .95), ground, z + .45), b[last], u, .09, .24, .62, .88)
end

local function rowOf(car, seat)
	local look = Config.byId[car:GetAttribute("Look")]
	local list = Seats.list(look, api.Sim.specs[look.spec])
	return list[seat:GetAttribute("Index")], list
end
local function begin(p, char, v, seat)
	local s, list = rowOf(v.car, seat)
	local c = Visual_sit(p, v, 1)
	if not c or not (c.rig.UpperTorso and c.rig.LeftHand and c.rig.LeftFoot) then if c then api.Visual.stand(p, v) end return end -- old six-part bodies stay as they are
	local rig = c.rig
	local function len(a, b) return (rig[b].a.Position - rig[a].b.Position).Magnitude end
	local thigh = len("LeftUpperLeg", "LeftLowerLeg")
	local R = { p = p, char = char, v = v, seat = seat, s = s, list = list, model = c.model, rig = rig, limbs = c.limbs, out = {}, T = {}, from = {}, now = {}, t = 1, lean = 0, look = Vector3.zero, dt = 0, thigh = thigh, rim = .52,
		leg = thigh + len("LeftLowerLeg", "LeftFoot"), arm = len("LeftUpperArm", "LeftLowerArm") + len("LeftLowerArm", "LeftHand"), size = c.limbs.LowerTorso.Size.X / 2,
		grip = { { on = math.pi - .25 + (v.hand or 0), t = 1 }, { on = .25 + (v.hand or 0), t = 1 } }, real = {}, head = {}, stood = {}, tall = {} }
	R.sole = c.limbs.LeftFoot.Size.Y / 2 + rig.LeftFoot.b.Y
	R.ghost = c.ghost
	R.back = (rig.UpperTorso.a.Position - rig.LeftUpperLeg.a.Position).Y + (rig.LeftUpperArm.a.Position - rig.UpperTorso.b.Position).Y
	for _, q in v.model:GetChildren() do if q.Name == "Steer" then R.rim = math.max(q.Size.X, q.Size.Y) / 2 * .93 end end
	for _, q in char:GetDescendants() do if q:IsA("BasePart") then table.insert(R.real, q) end end
	local roof = list.roof - .25
	for _, q in c.model:GetDescendants() do
		if q:IsA("Accessory") then
			local handle = q:FindFirstChild("Handle")
			local w = handle and handle:FindFirstChildWhichIsA("JointInstance")
			local on = w and (w.Part0 == handle and w.Part1 or w.Part0)
			local skull = c.limbs.Head
			if handle and skull and on ~= skull and (handle.Position - skull.Position).Magnitude < skull.Size.Y * 1.1 then on = skull end -- some face items are not joined to the head itself
			if handle and on == c.limbs.Head then
				table.insert(R.head, handle)
				local top = s.eye.Y + (handle.Position.Y - on.Position.Y) + handle.Size.Y / 2
				if s.door and top > roof + .3 then table.insert(R.tall, handle) end -- tall hats do not fit under a roof
			elseif handle and s.door and handle.Size.Magnitude > 2.6 then table.insert(R.tall, handle) end -- wings and capes neither
		end
	end
	for _, name in { "Head", "UpperTorso", "LowerTorso", "LeftUpperArm", "RightUpperArm" } do table.insert(R.head, c.limbs[name]) end -- what would be in front of your own eyes
	-- drawn life size outside and a little smaller in the seat: it changes while they duck in, where nobody sees it
	local full, first = c.model:GetScale(), {}
	for name, j in rig do first[name] = { a = j.a, b = j.b } end
	local base = {}
	for _, key in { "thigh", "leg", "arm", "size", "sole", "back" } do base[key] = R[key] end
	R.scale = 1
	function R.fit(x)
		if math.abs(x - R.scale) < .004 and x ~= SCALE and x ~= 1 or x == R.scale then return end
		R.scale = x
		c.model:ScaleTo(full * x)
		for name, j in rig do local f = first[name] j.a, j.b = f.a.Rotation + f.a.Position * x, f.b.Rotation + f.b.Position * x end
		for key, n in base do R[key] = n * x end
		R.thick = nil
	end
	R.small = s.door and SCALE or 1
	R.fit(R.small)
	People.riders[p] = R
	return R
end
local function finish(R)
	People.riders[R.p] = nil
	api.Visual.stand(R.p, R.v)
	for _, q in R.real do if q.Parent then q.LocalTransparencyModifier = 0 end end
end

function People.start(a)
	api, me = a, a.me
	Visual_sit = a.Visual.sit
	People.remote = RS:WaitForChild("Look")
	-- touch: a few round buttons, only the ones that do something right now
	local gui = Instance.new("ScreenGui")
	gui.Name, gui.ResetOnSpawn, gui.IgnoreGuiInset = "PeopleTouch", false, true
	local list = {}
	for n, d in { { "Door", "Get in" }, { "Swap", "Seat" }, { "Lean", "Lean" }, { "Use", "Fire" } } do
		local b = Instance.new("TextButton")
		b.AnchorPoint, b.Position, b.Size = Vector2.new(1, 1), UDim2.new(1, n < 3 and -190 - n * 0 or -36, 1, n % 2 == 1 and -190 or -120), UDim2.fromOffset(60, 60)
		b.BackgroundColor3, b.BackgroundTransparency, b.TextColor3, b.Text, b.TextSize, b.FontFace = Color3.new(), .62, Color3.fromRGB(245, 246, 247), d[2], 15, Font.fromName("BuilderSans", Enum.FontWeight.Bold)
		local c = Instance.new("UICorner") c.CornerRadius, c.Parent = UDim.new(.5, 0), b
		local bind = a.ctx:WaitForChild(d[1]):WaitForChild("Touch")
		local held
		b.InputBegan:Connect(function(i) if i.UserInputType == Enum.UserInputType.Touch then held = i bind:Fire(true) end end)
		UIS.InputEnded:Connect(function(i) if i == held then held = nil bind:Fire(false) end end)
		b.Parent = gui
		list[d[1]] = b
	end
	gui.Parent = me:WaitForChild("PlayerGui")
	People.touch, People.gui = list, gui
end
function People.help()
	local h = me.Character and me.Character:FindFirstChildOfClass("Humanoid")
	local seat = Seats.of(h)
	if seat and seat:GetAttribute("Kind") ~= "drive" then return "Right mouse lean out   V change seat   C camera   F get out" end
end
function People.mine() return People.riders[me] end

local function draw(R, dt)
	local v, s, T = R.v, R.s, R.T
	R.dt = dt
	local cam = workspace.CurrentCamera
	local mine = R.p == me
	local want = R.p:GetAttribute("Look") or Vector3.zero
	if mine and v.shown then
		local d = v.shown:VectorToObjectSpace(cam.CFrame.LookVector)
		want = V(math.atan2(-d.X, -d.Z), math.asin(math.clamp(d.Y, -1, 1)) + (api.Chase.inside() and 0 or .15), 0)
		if (want - sent).Magnitude > .04 and os.clock() - sentAt > .12 then sent, sentAt = want, os.clock() People.remote:FireServer(want) end
	end
	local near = (cam.CFrame.Position - v.shown.Position).Magnitude < 250
	if near or not R.out.Head then
		R.look += (want - R.look) * (1 - math.exp(-14 * dt))
		if (want - R.look).Magnitude < .002 then R.look = want end
		R.kick = math.max((R.kick or 0) - dt * .35, 0)
		local pose = POSE[s.kind]
		if R.leaving then
			local r = R.char:FindFirstChild("HumanoidRootPart")
			if r then standing(T, R, v.shown:ToObjectSpace(r.CFrame)) end
		else pose(T, R, s, R.look) end
		local lean = not R.leaving and R.char:GetAttribute("Lean") and 1 or 0
		R.lean = math.clamp(R.lean + math.clamp(lean - R.lean, -dt * 4, dt * 4), 0, 1)
		R.gunAt = nil
		if R.lean > 0 then
			local e = smooth(R.lean)
			local a = R.now
			for _, k in KEYS do a[k] = T[k] end
			aiming(T, R, s, R.look)
			for _, k in KEYS do T[k] = a[k]:Lerp(T[k], e) end
		end
		if R.t < 1 then
			R.t = math.min(R.t + dt / (R.time * (workspace:GetAttribute("SlowPeople") or 1)) * (v.root.AssemblyLinearVelocity.Magnitude > 2.5 * S and 3 or 1), 1)
			if R.door then
				local x = R.t + (smooth(R.t) - R.t) * .5
				local A = R.from
				if R.leaving then -- the same steps, backwards
					A = R.stood
					for _, k in KEYS do A[k] = T[k] T[k] = R.from[k] end
					x = 1 - x
				end
				boarding(T, R, A, x)
				R.fit(1 + (R.small - 1) * smooth((x - .5) / .3))
			else
				local e = smooth(R.t)
				for _, k in KEYS do T[k] = R.from[k]:Lerp(T[k], (k == "fl" or k == "fr") and smooth((R.t - (((k == "fl") == (s.side > 0)) and .05 or .35)) / .6) or e) end
				T.hip += V(0, math.sin(R.t * math.pi) * .45, 0)
				T.chest -= V(math.sin(R.t * math.pi) * .35, 0, 0)
			end
			if R.t >= 1 and not R.leaving then R.fit(R.small) end
		end
		solve(R, T)
	end
	for name, p in R.limbs do
		local cf = R.out[name]
		if cf then table.insert(parts, p) table.insert(frames, v.shown * cf) end
	end
	for _, q in R.real do q.LocalTransparencyModifier = 1 end
	local under = R.door == nil or (R.leaving and 1 - R.t or R.t) > .52 -- tall hats and wings go as they duck under the roof
	if under ~= R.under then R.under = under for _, q in R.tall do q.LocalTransparencyModifier = under and 1 or 0 end end
	if next(R.ghost) then -- a sealed body: you see them get in and out, and each other in the kit cabin
		local seen = (R.leaving and R.t > .22 or not R.leaving and R.t < .78) or api.systems.Cockpit ~= nil and api.systems.Cockpit.on(v)
		if seen ~= R.seen then R.seen = seen for q, was in R.ghost do q.Transparency = seen and was or 1 end end
	end
	local hide = mine and R.t > .6 and not R.leaving and api.Chase.inside()
	if R.hide ~= hide then R.hide = hide for _, q in R.head do q.LocalTransparencyModifier = (hide or under and table.find(R.tall, q)) and 1 or 0 end
		R.thick = R.thick or {}
		for _, name in { "LeftLowerArm", "RightLowerArm", "LeftHand", "RightHand" } do -- blocky arms would hide the wheel from your own eyes
			local q = R.limbs[name]
			R.thick[name] = R.thick[name] or q.Size
			q.Size = hide and R.thick[name] * V(.5, 1, .5) or R.thick[name]
		end
	end
	if mine then
		local e
		if R.t < 1 or R.lean > 0 or not s.door then
			e = R.out.Head.Position + V(0, .15, 0)
			if R.t >= 1 and s.kind ~= "drive" and s.door then e = s.eye:Lerp(e, smooth(R.lean)) end
		elseif s.kind ~= "drive" then e = s.eye end
		api.Chase.eye = e
		if R.lean > 0 then api.Chase.idle = 0 end -- the camera must not swing back while you aim
	end
end
local function snapshot(R, time) for _, k in KEYS do R.from[k] = R.T[k] end R.t, R.time = 0, time end

function People.update(dt)
	table.clear(parts) table.clear(frames)
	for _, p in Players:GetPlayers() do
		local char = p.Character
		local h = char and char:FindFirstChildOfClass("Humanoid")
		local seat = Seats.of(h)
		local v = seat and seat:GetAttribute("Index") and api.Visual.cars[seat.Parent:FindFirstChild("Root")]
		local R = People.riders[p]
		if R and (R.char ~= char or not R.model.Parent or v and v ~= R.v or v and R.leaving) then finish(R) R = nil end
		if R and v and R.seat ~= seat and (rowOf(v.car, seat).door == nil) ~= (R.s.door == nil) then finish(R) R = nil end -- people inside are drawn smaller, so make a new copy
		if v and v.shown then
			if not R then
				R = begin(p, char, v, seat)
				local was = foot[p]
				local from = was and v.shown:ToObjectSpace(was)
				if R and from and (from.Position - R.s.hip).Magnitude < 14 then
					standing(R.T, R, from)
					R.door = R.s.door ~= nil
					snapshot(R, (R.door and 1.35 or .75) + math.clamp((from.Position - R.s.hip).Magnitude - 4, 0, 8) * .06)
					if R.door then R.fit(1) standing(R.T, R, from) snapshot(R, R.time) end
				end
			elseif R.seat ~= seat then
				snapshot(R, .5)
				R.seat, R.door = seat, false
				R.s, R.list = rowOf(v.car, seat)
			end
		elseif R and not R.leaving and not char:GetAttribute("Swap") then
			R.leaving, R.door = true, R.s.door ~= nil
			snapshot(R, R.door and 1.05 or .7)
		elseif h and h.RootPart and not R then foot[p] = h.RootPart.CFrame end
		if R then
			if R.leaving and R.t >= 1 or not R.v.shown or not R.v.root.Parent then finish(R) else draw(R, dt) end
		end
	end
	for p, R in People.riders do if not p.Parent then finish(R) end end
	if #parts > 0 then workspace:BulkMoveTo(parts, frames, Enum.BulkMoveMode.FireCFrameChanged) end
	-- riders on the back lean with the car
	for _, v in api.Visual.cars do
		if next(v.riders) then
			local w, vel = v.root.AssemblyAngularVelocity, v.root.AssemblyLinearVelocity / S
			local side = math.clamp(-w.Y * vel:Dot(v.root.CFrame.LookVector) / 9.8, -.8, .8)
			local goal = math.abs(side) > .06 and V(-side * .6, 0, 0) or Vector3.zero
			v.sway = (v.sway or Vector3.zero):Lerp(goal, 1 - math.exp(-4 * dt))
			if goal == Vector3.zero and v.sway.Magnitude < .004 then v.sway = goal end
		end
	end
	local R, now = People.riders[me], os.clock()
	local seated = R and not R.leaving
	api.Hud.passenger = seated and R.s.kind ~= "drive"
	if now - asked > .15 then
		asked = now
		People.near, People.spot = nil, nil
		local r = not R and me.Character and me.Character:FindFirstChild("HumanoidRootPart")
		if r then
			local car, what = Seats.choose(workspace.Cars, api.Sim.specs, r.Position)
			if car then People.spot = { car = car, what = what } end
			if car then People.near = what == "Push" and "Hold F  Push it over" or what == "Boot" and (car:GetAttribute("TrunkOpen") and "F  Close the " or "F  Open the ") .. Config.byId[car:GetAttribute("Look")].trunk.label or what == "DriverSeat" and "F  Drive the " .. car.Name or "F  Get in" end
		end
		local touch = UIS.PreferredInput == Enum.PreferredInput.Touch
		People.gui.Enabled = touch
		People.touch.Door.Text = seated and "Get out" or People.near and (People.near:find("Push") and "Push" or People.near:find("Open") and "Open" or People.near:find("Close") and "Close") or "Get in"
		People.touch.Door.Visible = seated or People.near ~= nil
		People.touch.Swap.Visible = seated == true
		People.touch.Lean.Visible = api.Hud.passenger == true
		People.touch.Use.Visible = seated and R.lean > .5 or false
	end
end
return People
