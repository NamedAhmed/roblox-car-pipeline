-- Little help and always manual gears (E and Q). Keys are smoothed, a stick or trigger goes straight through. Clear warning before grip goes.
return {
	name = "Sim", model = "Classic", behaviour = "Keys",
	scale = { tyres = { grip = 1.14 / 1.3 }, brakes = { hand = .5 }, susp = { spring = 1.3, bar = { 1.4, .5 } } },
	set = {
		gears = { manual = true }, diff = { 0, .2 }, tc = 0,
		brakes = { bias = .70, abs = 0 },
		tyres = { front = 1, rear = 1.02, peakF = .13, peakR = .12, peakX = .2, slide = .74, snap = .26, loadSense = .1 },
		susp = { antiRoll = .15, antiDive = .2 },
		-- no counter-steer help (catch = 0). Key rates are in Sim below, so these are fast.
		steer = { lock = 32, assist = 1, bite = .3, attack = 14, release = 14, cross = 14, speed = 260, catch = 0, catchFrom = 5, curve = 1.3 },
		stability = 0, under = .002, guard = 0,
		heat = { cold = .3, hot = .15, gain = .033, cool = .023 },
		Sim = {
			brakeBuild = 5, brakeSafe = .54 * 5300 / (1.14 * 1020 * 9.81 * .305), brakeCreep = .35, brakeRelease = 14, -- pressure per s up to the safe level, then per s beyond it. brakeSafe: share of what would lock the wheels
			gasBuild = 4, gasCreep = .5, gasLift = 12, gasSafe = .94, -- throttle per s: up to what the driven tyres hold in this gear, beyond it, lifting
			keyAttack = { 4.2, 2.2 }, keyRelease = 7, keyCross = 8, keySpeed = { 15, 55 }, -- steering per s at the slow and fast speed, and which speeds (m/s)
			counterRate = 3, counter = 1, counterAdd = 1, counterFrom = 3, -- counter-steer range: wheel angle up to this x slide angle + this many degrees
		},
		camera = { fov = 68, fovSpeed = 10, lag = 9, slide = .3 },
	},
}
