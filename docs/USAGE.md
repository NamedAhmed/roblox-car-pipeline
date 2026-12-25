# Using the kit

## Add a car

1. Put the body in `ReplicatedStorage.CarBodies`, named in lower case after the car.
2. Write `src/kit/vehicles/<Id>.luau`: weight, wheels, engine, gears.
3. Write `src/kit/cars/<Id>.luau`. `return {}` is enough to drive it.

Then run `tools/bin/lune.exe run tools/matrix.luau <Id>`.

### The facts file

```lua
return { name = "Kiri", mass = 1100, wheels = { radius = .30, base = 2.40 },
	engine = { redline = 6800, curve = { { 900, 120 }, { 4000, 190 }, { 6800, 150 } } }, -- revs, newton metres
	gears = { ratio = { 3.4, 2, 1.4, 1.05, .85 }, final = 4.1 },
	drive = 1 } -- 0 rear, 1 front, between is all four
```

Metres and kilograms. The rest is worked out. Add `cg` (height of the centre of mass), `wheels.track` and `wheels.front` (share of the weight in front) when you know them.

### The car file

Every field is optional once the axles are known.

| Field | Values | What it does |
|---|---|---|
| `order` | number | Place in the garage row |
| `style` | `"Fury"` `"Simcade"` `"Arcade"` `"Sim"` `"Cinematic"` | How it drives at first |
| `paint` | Color3 | Starting colour |
| `scale` | number, 1 | Size of the whole car, physics included |
| `seats` | 1, 2, 3, 4 or a list of points | 1 is driver only |
| `middle` | `true` | A single driver sits in the middle |
| `trunk` | `false` or `{ lid, at, slots, label }` | `lid` is a part name such as `"Boot"` or `"Bonnet"`. No lid means you reach in. `at` is `"rear"`, `"front"` or a point |
| `doors` | `"swing"` `"gull"` `"scissor"` `"slide"` `false` | How the door meshes move |
| `cabin` | `"race"` `"sport"` `"classic"` `"lounge"` `"utility"` | Interior. A table changes a style: `{ "sport", seats = Color3, wheel = "Classic" }` |
| `sound` | `{ cylinders, turbo, supercharger, diesel, electric, exhaust, pitch, pops, horn }` | Left out, it is guessed from the engine |
| `front`, `rear`, `r` | studs | Axles ahead of and behind the middle, wheel radius. The Blender tools measure these |
| `eye`, `steer`, `dials` | points | Only when the guess is wrong |
| `damage` | `{ Door = { off = 40 } }` | Stronger or weaker panels |
| `rig` | see below | Arms, turrets, tools |

### The body

A Model whose meshes are direct children. Front at -Z, tyres on y = 0, 3.57 studs to a metre.

- Mesh names say the material: `Paint`, `Glass`, `Head`, `Tail`, `Turn`, `Inside`, `Steer`, `Trim`, and `Wheel_FL` `Wheel_FR` `Wheel_RL` `Wheel_RR`, which are required.
- The attribute `Part` says which piece it belongs to: `Bonnet`, `Boot`, `DoorFL`, `BumperF`, `Windscreen` and so on. No attribute means fixed.
- `moving` in the Parts file holds the hinges.

[CAR-MAKING.md](../CAR-MAKING.md) goes through it from an empty Blender file.

Two optional steps for a new body, in Edit mode: `python tools/skins.py <body>` makes its mud, snow and stripes. Without them it only gets dusty.

## Change the rules

`src/kit/Rules.luau` holds the switches for the whole game: `flip`, `push`, `damage`, `dirt`, `trunk`, `starter`.

## Weather

```lua
local Weather = require(game.ServerScriptService.CarSystems.Weather)
Weather.set("rain") -- "storm", "snow", or nil for dry
```

A part tagged `CarWash` cleans any car that drives over it.

## Customising

Everything a car can wear is a row in `src/kit/ModList.luau`. The server checks it, the client draws it and the panel shows it, all from that row.

```lua
{ key = "Hook", tab = "Parts", label = "Tow hook", kind = "choice", slot = "Hook",
	choices = { { "None" }, { "Fitted", part = "Hook" } } },
```

From a server script, `Mods.get(car)` returns a small table you can save, and `Mods.apply(car, table)` puts it back.

## Items in the boot

Any Tool can go in. The kit makes a repair kit and a wash bucket. Add your own in `src/kit/Items.luau`.

## Working vehicles

```lua
rig = {
	work = true, -- R switches between driving and working
	joints = {
		Boom = { pivot = V(0, 4, 2), axis = V(1, 0, 0), range = { -10, 65 }, speed = 22, stick = "Lift" },
		Arm = { on = "Boom", pivot = V(0, 9, -6), axis = V(1, 0, 0), range = { -120, 0 }, stick = "Reach" },
	},
	tools = { { kind = "dig", on = "Arm", at = V(0, 4, -12) } },
},
```

A joint moves the meshes whose `Part` has its name. `aim = "yaw"` or `"pitch"` follows where the driver looks, for turrets. Tools are `cannon`, `dig` and `grab`. Add a function to `Server.tools` in `src/server/systems/Rigs.luau` for a new one. `tracks = {}` in the facts file makes it steer like a tank.

## Write a feature

`src/client/systems/Example.luau` is an empty one. A file in that folder may have `start(api)`, `add(v)`, `remove(v)`, `enter(v)`, `leave(v)`, `update(dt, v, out)`. `v` is a drawn car, `out` is what its physics did this frame.
