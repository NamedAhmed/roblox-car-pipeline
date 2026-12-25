-- The switches a game changes. Everything here holds for every car. One car changes its own numbers in kit/cars.
return {
	flip = "hand", -- "hand": get out and push it over. "key": R puts it back on its wheels
	push = 1, -- how strong one person is. Two people push twice as hard
	damage = 1, -- 0 = cars never break, 2 = they are made of paper
	dirt = 1, -- how fast cars get dirty, 0 = never
	trunk = true, -- boots can be opened and hold things
	starter = { "Repair kit" }, -- what lies in every boot at first (kit/Items)
}
