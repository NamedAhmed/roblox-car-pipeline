-- Every gun is one row. parts: size, middle, colour, shape. Gun space in studs: barrel along -Z, the hand at 0, 0, 0.
local V, C = Vector3.new, Color3.fromRGB
local STEEL, BLACK = C(38, 39, 42), C(22, 22, 24)
return {
	{ name = "Pistol", auto = false, gap = .15, mag = 12, reload = 1.5, damage = 20, strength = 1, spread = .005, kick = .014, range = 900,
		sound = 140323511940486, volume = .3, reloadSound = 127374386997069, muzzle = V(0, .2, -.62),
		parts = {
			{ V(.13, .15, .92), V(0, .2, -.14), STEEL }, -- slide
			{ V(.11, .09, .78), V(0, .09, -.16), BLACK }, -- frame
			{ V(.12, .42, .2), V(0, -.13, .14), BLACK }, -- grip
			{ V(.04, .04, .2), V(0, -.02, -.1), BLACK }, -- trigger guard
			{ V(.05, .05, .06), V(0, .2, -.62), BLACK, "Cylinder" }, -- barrel
			{ V(.03, .04, .04), V(0, .29, -.55), BLACK }, { V(.08, .04, .04), V(0, .29, .26), BLACK }, -- sights
		} },
}
