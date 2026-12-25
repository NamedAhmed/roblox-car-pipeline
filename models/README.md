# Models

The ten original cars, as light game meshes with UVs and no textures. MIT, like the code.

Mesh names are `<car>_<material>_<piece>_<number>`, for example `mirage_Paint_DoorFL_0`.

To get a car into Studio with its textures:

1. `sh tools/kit_all.sh mirage` builds it in Blender, bakes the sheets and exports it to `art/`.
2. Follow Step 11 in [CAR-MAKING.md](../CAR-MAKING.md) from point 5.

The scripts that made them are in `tools/cars`. Change a number, run it again, and you have a different car.

The files here also went through `tools/cars/refine.py`, which closes gaps and cuts some of the boots. A fresh `kit_all.sh` build comes without that pass.
