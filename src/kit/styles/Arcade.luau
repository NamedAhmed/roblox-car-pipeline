-- Long easy drifts and boost. Tap the handbrake and steer to start a drift, hold it as long as you like.
return {
	name = "Arcade", model = "Classic", behaviour = "Drift",
	scale = { tyres = { grip = 1.58 / 1.3 }, brakes = { torque = 1.6, hand = .45 }, susp = { spring = 1.5 }, gears = { time = .5 } },
	perKg = { boost = { push = 4000 / 1200 } },
	set = {
		power = 1.25, gears = { manual = false }, diff = { 0, .9 }, tc = .8,
		brakes = { bias = .6, abs = 1 },
		tyres = { front = 1, rear = 1.15, peakF = .16, peakR = .14, peakX = .12, slide = .88, snap = .4, loadSense = .03 },
		susp = { antiRoll = .5, antiDive = .6 },
		steer = { lock = 38, assist = .85, bite = 1.2, attack = 6, release = 8, cross = 11, speed = 420, catch = 1, catchFrom = 4, curve = 1 },
		stability = 1, under = .0018, guard = 1,
		boost = { start = .5, use = .35, refill = .02, push = 0, torque = 1.2 },
		-- the drift (angles in degrees, rates per second)
		Arcade = {
			minSpeed = 12.5, minHold = 8, tap = .3, window = .4, enter = .2, dead = .12, grace = .18, flick = 1, handBrake = .25, reverse = 11,
			amin = 20, amax = 52, lift = .7, hard = 58, curve = .9, fastFrom = 40, fastTo = 78, fastCut = .2, -- angle range, shrinks a little at very high speed
			wn = 9, wnIn = 11, wnSwing = 5.5, wnOut = 11, zeta = .85, flickTime = .3, maxRate = 2.4, -- how the angle moves
			gLo = .35, gHi = 1.8, gCurve = .8, gSpeed = .3, vFloor = 10, maxTurn = 1.6, -- sideways g: more angle, tighter arc
			kp = 10, yawK = 60, velK = 30, maxYaw = 4,
			keep = .92, coast = .8, floor = .88, floorRate = 6, -- speed kept in a drift
			exit = .6, pop = 2.4, launchT = 1.5, launch = 2.6, -- how long straightening takes, extra shove on letting go
			shove = 7, shoveTop = 93, shoveRamp = .25, -- extra boost push (m/s^2), where it fades out, seconds to build
			fill = .18, fillFrom = 8, fillSpan = 30, fillSpeed = 30, boostSave = .5,
			airK = 3.5, airD = 8, airMax = 2.5,
		},
		camera = { fov = 74, fovSpeed = 22, lag = 6, slide = .6 },
	},
}
