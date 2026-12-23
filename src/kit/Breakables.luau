-- Every kind of thing that can break. One row is one kind. Tag any part or model "Breakable", give it the attribute Kind, and it works in any map.
-- mass: kg, how hard it is to throw aside. snap: push (N s) needed to break it off or knock it over. A 1450 kg car needs snap / 1450 m/s; below that it just stops there.
-- hp: bullets it takes (a 50 km/h crash is 10). bend: a slow hit only leans it over. heavy: never breaks, a real physics body that shoves and slides.
-- dust, sound, chips: rows of the tables below. light: brightness at night until it breaks.
-- Its model and broken pieces are ReplicatedStorage.Breakables[model or kind] (made by world/props.luau): "Whole", pieces "1" "2".., a trailing s stays in the ground. No model: the thing itself flies.
local B = {}
B.kinds = {
	-- light: flies, hardly slows a car
	cone = { mass = 4, snap = 0, hp = 1, sound = "plastic" },
	box = { mass = 6, snap = 0, hp = 1, sound = "card", dust = "paper" },
	bin = { mass = 16, snap = 30, hp = 1, sound = "can" },
	barrel = { mass = 28, snap = 60, hp = 2, sound = "drum" },
	-- medium: bends, snaps or falls apart
	crate = { mass = 45, snap = 300, hp = 4, sound = "crate", dust = "wood", chips = { "chipwood", 4 } },
	fence = { mass = 40, snap = 450, hp = 3, sound = "wood", dust = "wood", chips = { "chipwood", 4 } },
	mailbox = { mass = 18, snap = 500, hp = 3, bend = true, sound = "can", dust = "dirt", chips = { "chipwood", 2 } },
	sign = { mass = 16, snap = 650, hp = 5, bend = true, sound = "pole", dust = "dirt" },
	lamp = { mass = 110, snap = 2900, hp = 10, bend = true, sound = "pole", dust = "dirt", light = 2 },
	-- big: takes real speed out of you
	wall = { mass = 480, snap = 5200, hp = 9, sound = "brick", dust = "brick", chips = { "chipbrick", 5 } },
	jersey = { mass = 1100, heavy = true, sound = "stone" },
}
B.fallback = { mass = 25, snap = 200, hp = 3, sound = "wood", dust = "dirt" } -- a Breakable whose Kind has no row
-- colour, size in studs at the end, how thick
B.dust = {
	wood = { Color3.fromRGB(150, 132, 108), 7, .62 }, brick = { Color3.fromRGB(168, 138, 124), 11, .45 }, dirt = { Color3.fromRGB(112, 98, 78), 5, .6 }, paper = { Color3.fromRGB(170, 162, 150), 3.5, .8 },
}
-- ids to pick from, loudness, pitch
B.sounds = {
	plastic = { { 9117568545, 9117583934 }, .8, 1 }, card = { { 9113721413, 9113720176 }, .9, 1 }, soft = { { 9113480915, 9113469292 }, .8, .9 }, can = { { 9116537007, 9116546067, 9120255677 }, .8, 1 }, rubber = { { 9125606953, 9118171786 }, .7, .7 },
	drum = { { 9120389038, 9120388733 }, 1, .8 }, crate = { { 9126242477, 9125993215 }, .9, 1 }, wood = { { 9120805470, 9126242477 }, 1, 1 }, snap = { { 9120962910, 9120962912 }, .8, 1 }, smash = { { 9120805690, 9120873997 }, 1.3, .85 },
	pole = { { 9116673678, 9116764001 }, 1, .85 }, sheet = { { 9119068619, 9120389038 }, 1.1, .9 }, brick = { { 9125869505, 9125869804 }, 1.3, .9 }, stone = { { 9125869505 }, .8, .7 }, body = { { 9113480915, 9113481839 }, 1, 1 },
}
B.pieces = 90 -- loose pieces at most, on one screen
B.back = { after = 45, away = 130 } -- a broken prop stands again after this many seconds, once nobody is this many studs away
-- people. Speeds in km/h of the car at the person
B.people = {
	on = true, -- false: cars never hurt anyone
	safe = 14, -- studs round every SpawnLocation (or part tagged Safe) where nobody can be hit
	stumble = 8, down = 20, fly = 45, out = 115, -- what happens from which speed. Only "out" can knock someone out
	hurt = { 6, 14, 45 }, -- health lost by stumble, down, and at most by fly
	grace = 2.5, -- seconds after getting up in which nothing can hit you
}
return B
