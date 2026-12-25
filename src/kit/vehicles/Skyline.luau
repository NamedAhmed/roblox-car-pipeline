-- The Skyline is the Coupe in its own measurements, so tuning Coupe.luau tunes both.
return require("../Derive")(require("./Coupe"), .298, {
	name = "Skyline", rightHand = true,
	wheels = { base = 2.57, track = { 1.43, 1.43 } },
	engine = { turbo = .45 }, -- share of the power that waits for the turbo. Only the Fury model uses it
	camera = { distance = 5.6, height = 1.5 },
})
