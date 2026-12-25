# Making a car in Blender

Follow the steps in order. Each step ends in a check. If the check fails, fix it before moving on.

You need: `tools/car_kit.py` (shapes, wheels, worn metal, pictures), `tools/bl.sh` (runs Blender without a window). Example of a full car: `tools/basalt_model.py`.

## Rules
- One script per car: `tools/cars/<name>.py`. Pictures and the .blend land in `art/<name>/`.
- Never edit `car_kit.py`, another car's files or `src/` while making a car. If the kit lacks something, write the helper in your own script and mention it in your notes.
- Metres. Front is -Y, the car's left is +X, the road is z 0.
- Original design only: own name, outline, details and colours. A genre or mood may inspire it. A car, prop or badge from a film, game, comic or real brand may not be copied, even with changes.
- Never make a car from boxes. If it reads as a box with wheels, the outline is wrong.

## Step 1. Write the brief (5 lines, top of the script)
Mood, three words. Length, width, height. Wheelbase and tyre sizes. The one feature people will remember. Triangle budget.

| Effort | Triangles, whole car | What it gets |
|---|---|---|
| Low | 8,000 to 15,000 | Strong outline, clean colours, simple wheels |
| Medium | 20,000 to 35,000 | Layered panels, real lamps, proper wheels, some mechanics |
| High | 40,000 to 60,000 | All of that, plus visible suspension, engine or interior, worn metal |

Roblox limit: 20,000 triangles in one mesh, one material per mesh.

## Step 2. Outline first
1. Write the side outline as 10 to 16 (y, z) points before any detail.
2. Place wheels. Tyre height is usually 50 to 65% of the car's height on something fast. On a chopped or very low car it can reach 75%. On a tall microcar 35 to 45% is right.
3. The body narrows at the nose, tail and roof when seen from above. No parallel slabs.

**Check:** filled in black, would you still know what kind of car it is?

## Step 3. Dark core
`core('Core', [(y, half width low, half width high, z low, z high), ...])`. It sits 3 to 8 cm inside the panels so gaps look like depth, not holes. Keep it clear of the tyres.

## Step 4. Panels
Make each panel with `loft(name, rows)`. A row is a list of (x, y, z) points, and all rows have the same number of points. `mode='mid'` starts on the centre line and mirrors into one panel. `mode='pair'` makes left and right copies.

1. Order: bonnet, nose, front wings, doors, sills, cabin, roof, rear wings, tail.
2. Give every side panel at least three rows, so it has a shoulder, a middle and a tuck underneath.
3. Neighbouring panels share the same edge points, pulled 1 to 2 cm apart.
4. Wheel arches follow a circle 4 to 7 cm bigger than the tyre.
5. Smooth cars need more rows and `smooth` shading. Hard-edged cars need fewer rows and a bevel.

Names the damage system can use: Bonnet, Boot, Roof, Splitter, Diffuser, WingF, Haunch, Door, Sill, Windscreen, SideGlass, Lamp, TailLamp. Pairs end in L and R. Extra panels get their own plain name.

**Check:** no floating plates, no see-through gaps, no panel cutting through a tyre.

Smooth cars: write each shared edge once as a list of points and use that same list as the last row of one panel and the first row of the next. Pull them apart only after the shapes line up.

Egg and bubble shapes: do not patch them from panel lofts. Make rings of points around the whole body, from nose to tail, join them into one smooth skin, then split it into panels along the door and bonnet lines.

Round hulls and boilers: use `lathe` or rings of points, not `loft`. Open cockpits: leave the opening out of the skin, then add a rim, inner walls, floor, seat, wheel and dash. An empty cockpit always gets noticed.

## Step 5. Glass, lamps, wheels, mechanics
- Glass sits 1 to 2 cm inside its frame. Kit glass is solid black. To see inside, make your own glass material with Transmission Weight at 1, and model what is behind it.
- Lamps sit in a dark recess. A glowing strip stuck on the surface looks fake.
- `wheel(name, centre, radius, width, rim)`. Name them WheelF and WheelR. Design the spokes to suit the car.
- Show some mechanics where the body is open: suspension arms, springs, exhaust, engine.

## Step 6. Materials
Nothing is baked into one big picture. A car stretched over one 2048 sheet gets about 3 pixels per centimetre and looks soft from close up. Every car shares the same tiled scans instead, at true size, and the colour comes from the part.

1. Name every material `surface_anything`: `paint_body`, `steel_brushed`, `leather_tan`. The word before the `_` picks the scan. The colour of the Blender material picks the tint.
2. `paint_body` is the paint a player can change. Only one material gets that name.
3. Surfaces: `paint scuff peel plate satin steel iron rust brass cast rubber plastic leather fabric carpet wood solar carbon`. `scuff` is old paint with scratches, `peel` is flaking paint over rust, `plate` is raw armour. `rust` and `solar` keep their own colour.
4. Glass is `glass_...` or `canopy_...`. Lamps have `lamp` in the name, tail lamps `tail`.
5. Shade in the corners, dirt low down and bare metal on worn edges are added by `tools/kit_skin.py`. For more or less of them, add a row for the car to `CARS` there: `wear`, `bare`, `dirt`.
6. A new surface is one row in `tools/surfaces.py`: a CC0 scan, its size in metres and how rough it is. Then `make`, `python tools/up_images.py "surf_*"` and `put`.

## Step 7. Look, then fix
1. Quick pass from the CarPipeline folder: `FAST=1 sh tools/bl.sh tools/cars/<name>.py 2>&1 | grep -E '^>|Error|Traceback|File '`
2. Open `art/<name>/sheet.png`. Write down the three worst things.
3. Fix them, worst first. Do this at least twice.
4. For a close-up, pass your own cameras: `finish('<name>', shots=(('front34',(4.6,-6.6,1.6),56), ...))`. Give exactly four, each (name, camera position, lens). A longer lens gets closer. Remove it for the final pass.
5. Final pass: the same command without `FAST=1`.

Things that usually look wrong the first time:
| You see | Fix |
|---|---|
| Looks like a toy | Wheels too small or cabin too tall. Lower the roof, enlarge the tyres |
| Black holes beside the doors | Fill with a vent, post or intake piece |
| Flat grey side | Add a crease row and a tuck under the shoulder |
| Glass dominates | Raise the door line, add a brow over the windscreen |
| Plate floating on a panel | Sink its edges into the panel below |
| Nose reads as a number plate | Use bars or an opening, never one small rectangle |

Long vehicles come out small in the picture. Pass your own `shots` with a longer lens so the car fills about 80% of the width.

**Check:** compare the last sheet with the first. If a stranger would not pick the last one, keep going.

## Step 8. Hand over
Write `art/<name>/notes.md` in under 120 words: brief, triangles, materials, memorable feature, weakest part, and any step in this guide that was unclear.

## Step 9. Review
Show the pictures to somebody before you spend time on import. Ask for a score out of 10, what they like, what they do not, and keep, fix or drop. Turn a repeated complaint into a new row in the Step 7 table.

## Step 10. Making it light
`tools/kit_out.py` does all of this by itself for every car. It prints one `LIGHT` line with the triangle count after each step and how much the pictures changed. Before and after pictures land in `art/_cmp/`.

| Step | What it does | Why it looks the same |
|---|---|---|
| Cheaper bevels | Every bevel goes from two steps to one | The normals are hardened, so the edge still catches a smooth line of light. Biggest saving: Basalt went from 40,016 to 24,500 |
| Hidden faces | Deletes faces no ray from outside can reach | Panels only hide themselves, and only the fixed body hides the fixed body. So nothing is missing when a door or wing tears off |
| Small round parts | Bolts, pipes and caps under 35 cm lose sides | Normals are copied from the original |
| Dent points | Adds points inside big flat panels | This one costs triangles. Without it a flat door cannot dent |
| Fewer meshes | Joins parts by panel and material | Basalt: about 150 pieces became 26 meshes |
| Shared surfaces | `kit_skin.py` splits each panel by surface. 18 scans serve every car | One set of pictures in memory for the whole car park |

**Pass mark:** under 2% of the car's pixels changed. Over that, open `art/_cmp/` and find the step that did it before going on.

Traps already found:
- **Twisted panels.** The middle of a four-sided face that is not flat sits inside the metal, so a hidden-face test deletes panels you can see. Test the drawn triangles, never the face centre. This changed 13% of Basalt's pixels before it was fixed, and 0.3% after.
- **Normals after deleting.** Store them as plain directions on the mesh first (`pin()` in `tools/kit_light.py`).
- **Vertex colour and SurfaceAppearance.** A `SurfaceAppearance` throws vertex colour away. A `MaterialVariant` keeps it and multiplies it with the part's colour. That is why the shade lives in the vertices.
- **Tint masks.** `AlphaMode.TintMask` had no effect on a `MaterialVariant` (25 December 2026). Anything that must keep its own colour is its own mesh.
- **Many small meshes.** Splitting by surface doubles the mesh count. Meshes under half a metre are hidden from 110 studs away.
- **Smooth cars save little.** Glasswing only went from 30,466 to 28,532. Its triangles are in curves you can see, so leave them alone.

## Step 11. Into Roblox
1. Add one line for the car in `N` in `tools/kit_in.py`: weight, height of the centre of mass, power, starting style. Add its name to `ORDER`, which also sets its number key.
2. `sh tools/kit_all.sh <car>` lightens, gives the panels their surfaces and exports. Watch `art/_out.log`.
3. `python tools/kit_in.py facts` writes its driving facts, hinges and a first car file. Axles and wheels are measured from the model. An existing car file is left alone.
4. `tools/bin/lune.exe run tools/matrix.luau <Id> all` drives it in every style without Studio. Every line must end in `ok`.
5. In Studio, Edit mode: start `python -m http.server 8792` in `art/skyline/up`, then `sh tools/kit_ship.sh <car>`. The log must say nothing is missing, unexpected or off.
6. Open `src/kit/cars/<Id>.luau` and set seats, `trunk`, `cabin` and `sound`. Every field is in [docs/USAGE.md](docs/USAGE.md). Run `python tools/skins.py <car>` for its mud, snow and stripes.
7. `python tools/push.py` sends the code, `python tools/kit_in.py ground` lays out one parking bay per car.
8. Press Play. Look at every side from five studs away, open every door and lid, sit inside, drive it, crash it, read the console. A car nobody looked at from close up is not done.

- Part names decide what breaks. `RULES` in `tools/kit_out.py` turns names from Step 4 into game parts. Wings, sills, splitters and roofs become `Plate...`: they bend, hang and fall off.
- Colours in `kit_skin.py` are the colours you see in daylight. Judge them in Play from five studs away, not in Blender.
- A car with no cabin gets `closed=1`: dark windows, the driver is not drawn, and the inside camera sits over the bonnet.
- Extra wheels are named `WheelM...`. They turn, but the physics only knows four wheels.
- If Studio pictures come out blank, its window is minimised.

After `kit_in.py bring`, in Edit mode, run `python tools/pack.py <car>` for each car. Until Roblox has packed the lamp sheets, they look chrome or flat and the console fills with "No asset content representation". Then Play and look: `python tools/look.py shots/x.jpg "x,y,z>x,y,z"` (camera, then target).
A `SurfaceGui` on the Top face of a part runs along the part's Z axis. For floor text, swap width and depth and turn the part a quarter.
