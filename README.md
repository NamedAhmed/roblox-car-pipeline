# Car Pipeline

[![tests](https://github.com/NamedAhmed/roblox-car-pipeline/actions/workflows/tests.yml/badge.svg)](https://github.com/NamedAhmed/roblox-car-pipeline/actions/workflows/tests.yml)

Drivable cars for Roblox that you describe in one small file. The kit does the physics, sound, interior, damage, customising, animation, dirt and controls.

![Ten cars on the test ground](docs/img/lineup.jpg)

```lua
-- src/kit/cars/Mirage.luau
return {
	order = 3,
	style = "Simcade",
	paint = Color3.fromRGB(176, 74, 16),
	seats = 2,
	trunk = { slots = 4 },
	cabin = "sport",
	sound = { cylinders = 12, exhaust = .7 },
}
```

That is a whole car, next to its mesh and a facts file with weight, engine and gears.

## What you get

- **Driving.** Five styles (Fury, Simcade, Arcade, Sim, Cinematic) that work on every car. Runs on Server Authority, so the server owns the car and the driver still feels no delay.
- **Bodies that open and break.** Doors, bonnet, boot and windows on real hinges. Panels dent, hang loose and come off.
- **Boots that hold things.** Any Tool goes in. You set the lid, where it is and how many slots.
- **Interiors in one word.** `cabin = "race"` gives seats, dash, wheel, pedals and working dials. Five styles.
- **Engine sound from the numbers.** Cylinders, torque, redline, weight and exhaust shape it. No two cars in the garage sound the same.
- **36 things to customise.** Rims, spoilers, stripes, exhaust tips, backfire flames, underglow, stance, power, cabins and more.
- **Weather.** Rain, storm and snow change the grip. Mud and snow build up on the bodywork, rain washes them off.
- **People.** They walk to the door, open it, duck in and sit. Cars on their roof have to be pushed over by hand.
- **Working vehicles.** Joints, turrets, tracks and tools for tanks and diggers. The system is there, no such vehicle ships yet.

Keyboard, touch and gamepad share one set of actions. [docs/STATUS.md](docs/STATUS.md) says what has been tested and what has not.

## Start

You need [Rojo](https://rojo.space) 7 and Roblox Studio.

```
git clone https://github.com/NamedAhmed/roblox-car-pipeline
cd roblox-car-pipeline
rojo serve
```

1. Connect from the Rojo plugin.
2. Put car bodies in `ReplicatedStorage.CarBodies`. Rojo brings the code, not the meshes. The ten bodies in the picture are in [`models/`](models/README.md), and [docs/USAGE.md](docs/USAGE.md) covers what your own has to look like. A car without a body is left out, the rest still work.
3. Turn on Server Authority in Workspace.
4. Press Play. The cars stand in a row at the origin. F gets in, C changes camera, M customises, N changes the driving style.

## Where things are

| Folder | What is in it |
|---|---|
| `src/kit/cars` | One file per car. Start here |
| `src/kit/vehicles` | Weight, engine, gears and tyres per car |
| `src/kit/styles` | One file per driving style |
| `src/client/systems`, `src/server/systems` | One file per feature. Drop a file in and it loads |
| `tools` | Blender scripts, Studio scripts and tests |
| `docs` | How to use it, how to make a car |

## More

- [Use it in your game](docs/USAGE.md)
- [Make a car in Blender](CAR-MAKING.md)
- [What is done and what is next](docs/STATUS.md)
- [Contributing](CONTRIBUTING.md)
- [Changes](CHANGELOG.md)

## Licence

Code and the ten original cars: [MIT](LICENSE). The five older test cars were built on CC BY 4.0 models by other people. Those files are not in this repo; the authors are listed in [docs/credits.md](docs/credits.md).
