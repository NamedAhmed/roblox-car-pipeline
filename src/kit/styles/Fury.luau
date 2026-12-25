-- Luke's chassis: weight thrown across in one move, small taps glide the car over, slides build over several flicks and shrink with speed.
-- Rated "super close" on the Fury One. Grip and brakes multiply the car's own. Downforce, rolling drag and diff preload are per kilogram.
return {
	name = "Fury", model = "Fury",
	set = {
		gears = { manual = false }, tc = .85,
		camera = { fov = 74, fovSpeed = 0, lag = 6.5, slide = .55, steady = true }, -- steady: no zoom, tilt or push from braking
		fury = {
			lowGearCut = .25, spoolUp = .22, spoolDown = 1.6, shift = .75, clutch = 2600 / 1276, launch = 3000 / 4200, -- share of power held back in 1st and 2nd (only for cars that can waste it), seconds to build and lose boost
			lockPower = .55, lockCoast = .35, lockPreload = 90 / 1600, lockCentre = .4,
			-- springs in Hz, dampers as a share of critical
			springFront = 1.75, springRear = 1.7, dampBump = .45, dampRebound = .75, barFront = .2, barRear = .08, rollCentreFront = .05, rollCentreRear = .08, antiPitch = .45, maxPush = 2.6,
			-- tyres: grip next to the car's own, degrees where it peaks, wheelspin where it peaks
			gripFront = 1.55 / 1.3, gripRear = 1.69 / 1.3, peakFront = 5.6, peakRear = 4.6, peakSlip = .11,
			gripTown = .05, townSlide = 1.2, gripFade = 220, launchSlip = .2, -- extra rear grip at walking pace, the wider limit there, the km/h where both are gone, how much a standing start loses
			slideGrip = .83, breakaway = 3.2, loadLoss = .10, onset = 1.1, relax = 1.5, -- how sharply grip starts from straight (1.5 is sharp), metres a tyre rolls before it pushes
			steerMax = 36, steerReach = .95, steerIn = 7, steerBack = 8.5, steerCross = 14, steerSmooth = .13, smallSteer = 1.1, catch = .65, catchFrom = 3, rearSteer = .28, nudge = .7,
			brake = 5200 / 6420, brakeFront = .62, brakeSlide = .35, handbrake = .5,
			downFront = .55 / 1600, downRear = .85 / 1600, roll = 190 / 1600,
			abs = 1, tc = .85, tipGuard = 1, tcSpeed = 7, tcRoll = .5, tcLoose = 1,
		},
	},
}
