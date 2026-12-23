-- Marks on the ground: Beams laid end to end, each bent along the path so curves have no corners. What a surface keeps is in Ground.luau.
-- Measured on the owner's PC: a Beam costs by its segments in view, 1200 of them .9 ms a frame. EditableMesh is switched off for this game,
-- and a Trail has one darkness along its whole length and at most 20 seconds of life. So: Beams, long where the path is straight, and a hard cap.
local Ground = require(script.Parent:WaitForChild("Ground"))
local Skids = { MOST = 240, LIFE = 50, FADE = 18 } -- pieces on the ground, seconds until gone, seconds of that spent fading
local clamp = math.clamp
local holder
local laid, first, last, spare = {}, 1, 0, {} -- a queue: oldest at `first`

local function piece()
	local p = table.remove(spare)
	if p then return p end
	if not holder then
		holder = Instance.new("Part")
		holder.Name, holder.Anchored, holder.CanCollide, holder.CanQuery, holder.CanTouch, holder.Transparency, holder.Size, holder.CFrame = "CarMarks", true, false, false, false, 1, Vector3.one * .1, CFrame.identity
		holder.Parent = workspace
	end
	p = { a = Instance.new("Attachment"), b = Instance.new("Attachment"), beams = {}, from = { 0, 0 }, to = { 0, 0 }, drawn = {} }
	p.a.Parent, p.b.Parent = holder, holder
	for k = 1, 2 do
		local b = Instance.new("Beam")
		b.FaceCamera, b.LightInfluence, b.TextureMode, b.TextureSpeed, b.Attachment0, b.Attachment1, b.Enabled = false, 1, Enum.TextureMode.Static, 0, p.a, p.b, false
		b.Parent = holder
		p.beams[k] = b
	end
	return p
end
local function shade(p, fade) -- darkness at both ends of each stroke, written only when it can be seen to change
	for k = 1, 2 do
		local b = p.beams[k]
		local x, y = p.from[k] * fade, p.to[k] * fade
		local on = p.marks[k] ~= nil and math.max(x, y) > .02
		local key = on and math.floor(x * 40 + .5) * 100 + math.floor(y * 40 + .5) or -1
		if p.drawn[k] ~= key then
			p.drawn[k] = key
			b.Enabled = on
			if on then b.Transparency = NumberSequence.new(1 - x, 1 - y) end
		end
	end
end
local function frame(at, dir, normal) -- X along the path, Y across it
	local x = (dir - normal * dir:Dot(normal)).Unit
	return CFrame.fromMatrix(at, x, normal:Cross(x))
end
local function start(w, at, dir, marks, wide, from)
	local p = piece()
	p.marks, p.at, p.dir, p.normal, p.born = marks, at, dir, w.normal, os.clock()
	p.a.CFrame = frame(at, dir, w.normal)
	p.b.CFrame = p.a.CFrame
	for k = 1, 2 do
		local m, b = Ground.MARKS[marks[k]], p.beams[k]
		p.from[k], p.to[k], p.drawn[k] = from and from[k] or 0, 0, -2
		if m then b.Texture, b.TextureLength, b.Color, b.Width0, b.Width1, b.ZOffset = m.texture, m.length, ColorSequence.new(m.color), wide * m.wide, wide * m.wide, .04 * k end
		if p.beams[k].Enabled then b.Enabled = false end
	end
	last += 1
	laid[last] = p
	return p
end

local now = { 0, 0 }
-- finish: let go of the ground here, fading out
local function finish(w)
	local p = w.strip
	if not p then return end
	w.strip = nil
	p.to[1], p.to[2] = 0, 0
	p.live = false
	shade(p, 1)
end
function Skids.wheel(dt, v, t, w, much)
	local marks = Ground.of(w.surf).marks
	local p = w.strip
	if p and (p.marks ~= marks or not w.on) then finish(w) p = nil end
	if not w.on or w.speed < .4 then if p then finish(w) end return end
	local ease = 1 - math.exp(-14 * dt)
	local dark = w.dark
	if not dark then dark = { 0, 0 } w.dark = dark end
	local lift, seen = .05, 0
	for k = 1, 2 do
		local m = Ground.MARKS[marks[k]]
		local want = m and clamp(m.amount(w) * much, 0, .95) or 0
		dark[k] += (want - dark[k]) * ease
		if not p and want < .06 then dark[k] = 0 end
		if m then lift = math.max(lift, m.lift or 0) end
		seen = math.max(seen, dark[k], want)
	end
	if seen < .05 then if p then finish(w) end return end
	local at, dir = w.at + w.normal * lift, w.vel.Unit
	-- a tyre sliding sideways drags its length across the road as well as its width
	local along = math.abs(dir:Dot(v.shown.LookVector))
	local wide = t.wide * math.max(along + (1 - along) * .85, .6)
	if p and (at - p.b.Position).Magnitude > 8 then finish(w) p = nil end -- the car was moved
	if not p then p = start(w, at, dir, marks, wide) p.live = true w.strip = p return end
	local d = (at - p.at).Magnitude
	local bend = math.acos(clamp(dir:Dot(p.dir), -1, 1))
	for k = 1, 2 do p.to[k] = dark[k] now[k] = dark[k] end
	if d > .3 then
		local c = d / 3 * (1 + bend * bend * .12) -- a cubic this long follows a circle
		local segs = bend < .04 and 1 or bend < .2 and 2 or 5
		p.b.CFrame = frame(at, dir, w.normal)
		for k = 1, 2 do
			local m, b = Ground.MARKS[marks[k]], p.beams[k]
			if m then
				b.CurveSize0, b.CurveSize1, b.Width1 = c, c, wide * m.wide
				if b.Segments ~= segs then b.Segments = segs end
			end
		end
		shade(p, 1)
	end
	if d > 3 + w.speed * .45 or bend > .5 then
		if d < .3 then finish(w) return end -- turned on the spot: begin again next frame
		p.live = false
		w.strip = start(w, at, dir, marks, wide, now)
		w.strip.live = true
	end
end
Skids.finish = finish

local turn = 0
function Skids.age() -- a few pieces a frame
	local clock, count = os.clock(), last - first + 1
	while count > 0 do -- drop the oldest when too many or too old
		local p = laid[first]
		if p.live or count <= Skids.MOST and clock - p.born < Skids.LIFE then break end
		for k = 1, 2 do p.beams[k].Enabled = false end
		laid[first] = nil
		table.insert(spare, p)
		first += 1
		count -= 1
	end
	Skids.count = count
	for _ = 1, math.min(count, math.ceil(count / 40)) do
		turn += 1
		if turn > last or turn < first then turn = first end
		local p = laid[turn]
		if not p.live then
			local old = clamp((Skids.LIFE - (clock - p.born)) / Skids.FADE, 0, 1)
			local crowd = clamp((turn - first + (Skids.MOST - count)) / (Skids.MOST * .2), 0, 1) -- the next to be dropped is already faint
			shade(p, math.min(old, crowd))
		end
	end
end
return Skids
