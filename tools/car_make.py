"""One command for any car:   python tools/car_make.py <car> look|build|pics|tex|data|up|bring     (or several, in order)
Every car is a block of settings in tools/car_set.py, nothing in here knows a car by name. art/<car>/ holds what is made.
look   pictures of the raw model, and art/<car>/raw.txt: every mesh with its material, middle and size in metres. The settings are written from these
build  Blender: turns, sorts into parts, closes and mirrors, fits the engine and dials, thins, lays out new texture sheets, bakes them, writes <car>.glb and parts.json
pics   pictures of the built car, shut and with everything open
tex    baked sheets to art/skyline/up/<car>_*.png        data   src/kit/Parts<Id>.luau        no Studio needed so far
up     sends the pictures to Roblox        bring   puts the car into ReplicatedStorage.CarBodies.<car>        pack   waits until Roblox has packed its texture sheets. These three need a Studio turn each, Edit mode
Rules of the settings block are at the top of car_set.py."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
try: import bpy
except ImportError: bpy=None
if bpy:
    from car_build import run; run(*sys.argv[sys.argv.index('--')+1:][:2])
else:
    import subprocess
    from car_out import tex,data,up,bring,pack
    n=sys.argv[1]; H=os.path.dirname(os.path.abspath(__file__))
    for step in sys.argv[2:]:
        if step in('look','build','pics'):
            r=subprocess.run(['C:/Program Files/Blender Foundation/Blender 5.2/blender.exe','-b','--python-exit-code','1','--python',H+'/car_make.py','--',n,step],capture_output=True,text=True,errors='ignore')
            print('\n'.join(l for l in (r.stdout+r.stderr).splitlines() if l.startswith(('>','Traceback','  File')) or ('Error' in l and 'Shadow' not in l)))
            if r.returncode: sys.exit(r.returncode)
        else: dict(tex=tex,data=data,up=up,bring=bring,pack=pack)[step](n)
