# Models

The ten original cars, as light game meshes split by surface, with shade and dirt as vertex colour. MIT, like the code.

Mesh names are `<car>_<role>_<panel>_<surface><number>`, for example `mirage_Paint_DoorFL_paint0`.

To get a car into Studio with its surfaces:

1. `sh tools/kit_all.sh mirage` builds it in Blender, gives it surfaces and exports it to `art/`.
2. Follow Step 11 in [CAR-MAKING.md](../CAR-MAKING.md) from point 5.

The scripts that made them are in `tools/cars`. Change a number, run it again, and you have a different car.

The files here also went through `tools/cars/refine.py`, which closes gaps and cuts some of the boots. A fresh `kit_all.sh` build comes without that pass.
