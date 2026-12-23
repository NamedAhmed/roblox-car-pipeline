"""One block per car for tools/car_make.py. Everything is in metres with the front at -Y, the car's left at +X and the road at z 0 (see art/<car>/raw.txt).
uid      Sketchfab id start of art/src/<uid>.glb (tools/get_cars.py fetches it)      id  name in the game      paint  its colour      tris  wished total
frame    (way it faces in the file, (x, y) of its middle, road height, metres per file unit)
drop     raw meshes to leave out      recolour  {mesh or raw material name: look, first that fits}      loose  meshes that hold several parts in one      mirror  (meshes, better side)
wheel    meshes of the best corner, wheels: of all corners, axles: where the hubs go      steer  meshes of the steering wheel
smooth   shade by this angle instead of keeping the raw normals, for a model whose thinned body shows bright patches
cuts     panels to slice out of a body mesh: (mesh, new name, least distance from the middle, outline as (y, z))
dial_at  dials without a hole: (x, y, z, radius, face)
dials    (meshes at the instrument holes, faces from art/dials.png left to right, lean)      engine  one of ENGINES with place and size
tubs     sheet metal round holes: name: (low corner, high corner, open sides, look)      bars  tubes: name: ([([points], radius)], look)
rules    (mesh or material name, part, role, sheet, optional box its middle must be in). First that fits wins. % becomes L or R. Part None: leave out
         roles: Paint Chrome Glass (never a sheet) Trim Inside Head Tail Steer Under. Inside is not drawn from far away
hinge    changes to the worked out hinges      eye hood seat mate back ride  spots of camera and people (rear seats are `back`, rear is the axle)"""
LOOKS=dict(
 cloth=dict(rgb=(72,70,66),rough=.92,grain=('weave',260,.0012),stain=(52,49,45),patch=5), dash=dict(rgb=(44,43,41),rough=.62,grain=('hide',420,.0007)), liner=dict(rgb=(34,34,35),rough=.8,stain=(84,72,56),patch=5,grain=('cast',160,.002)),
 tyre=dict(rgb=(24,24,25),rough=.88,stain=(58,50,40),patch=14), rim=dict(rgb=(58,58,60),rough=.5,metal=.6,stain=(80,66,50),patch=10), bumper=dict(rgb=(30,30,31),rough=.6,grain=('cast',500,.001),stain=(60,54,46),patch=5), roof=dict(rgb=(150,146,136),rough=.95),
 plastic=dict(rgb=(26,26,27),rough=.6,grain=('cast',900,.0006)), rubber=dict(rgb=(20,20,21),rough=.85), satin=dict(rgb=(30,30,31),rough=.42,metal=.3),
 steel=dict(rgb=(120,120,122),rough=.45,metal=.9,stain=(70,62,54),patch=9), bay=dict(rgb=(38,38,39),rough=.7,metal=.2,stain=(58,52,44),patch=7), silver=dict(rgb=(190,191,194),rough=.28,metal=1),
 lens=dict(rgb=(205,208,210),rough=.12,metal=.4), amber=dict(rgb=(214,104,18),rough=.2), red=dict(rgb=(150,10,8),rough=.18),
 carpet=dict(rgb=(30,29,29),rough=.95,grain=('cast',700,.003)))
N='^$'
ENGINES=dict(
 four=dict(uid='f6f34',scale=.00887,keep='Material.003',drop='Cylinder(.003|.010)?_|NurbsPath.0(01|04)|Plane_|Cylinder_',inside=((-.7,.7),(-1.62,-.95),(.38,2))),
 v8=dict(uid='aa5db',scale=.0102,keep='.',drop='Body|Symmetrical|Below(1_|14|15|16)|Bake3',inside=((-.45,.45),(-2.2,-1),(.7,1.3))))
CARS=dict(
 muscle=dict(id='Muscle',uid='fd8d3',frame=('+X',(75.845,74.33),60.0,.658),paint=(196,84,14),paint_raw=(34,85,133),tris=150000,wheel_tris=6000,
  drop='Logo|Mach_1|Cube_high|Radio_Antenna|Turn_Breaker|Wheel_Axis|Front_Axel',
  recolour={'Glass_Font':'lens','Red_Plastic':'red','Reflective_orange':'amber'},
  mirror=('^(Door_(?!Rill_B.*x)|Mirror|Window_Crank|Keyhole|Inside_Door_Light|Underneath_door)','L'),
  wheel='^(Tire.003|Rim.001|Outer_Rims.003)_',wheels='^(Tire|Rim|Outer_Rims|Break_|Front_Drive|Back_Drive)',tyre='Tire',axles=dict(front=-1.378,rear=1.372,track=.765),
  steer='^(Torus.001|Steering_Wheel_Cylinder.001)',dials=('^Dashboard_Console_Glass',[2,0,1,3,5],.12),engine=dict(kind='v8',at=(0,-1.33,.60),size=(.86,.86,.42)),
  rules=[
   ('^Hood_List','Bonnet','Trim','trim'),('^(Air_Input|Grill_Air)','Bonnet','Trim','trim'),('^Hood_high','Bonnet','Paint',''),
   ('^Trunk_Cover','Boot','Paint',''),('^(Plane_|Spoiler)','Boot','Trim','trim'),('^Locker_Top','Boot','Chrome',''),
   ('^Mirror_Holder','Mirror%','Paint',''),('^Mirror','Mirror%','Chrome',''),
   ('^Door_Glass_Glass|^Door_Glass.001_Gl','WindowF%','Glass',''),('^Door_Glass_Bevel','DoorF%','Trim','trim'),('^(Door__L|Door_R_)','DoorF%','Paint',''),('^(Door_Handle|Door_Button|Keyhole[._](001_)?high_C)','DoorF%','Chrome',''),
   ('^Door_Rill','DoorF%','Trim','trim'),('^(Door_Frame|Window_Crank|Inside_Door)','DoorF%','Inside','cabin'),('^Underneath_door','DoorF%','Paint',''),
   ('^Back_Door_glass','WindowR%','Glass',''),('^Glass_Back','WindowBack','Glass',''),('^Front_Window_Glass','Windscreen','Glass',''),('^Wiper1','WiperR','Trim','trim'),('^Wiper2','WiperL','Trim','trim'),
   ('^(Light_Plastic|Front_Small_Light_Glass)','Head%','Head','trim'),('^(Light_Cylinder|Light_Glass_F|Light_Glass_B|Front_Small)','Head%','Trim','trim'),('^Light_Glass_Red','Tail%','Tail','trim'),('^Side_Lights_Glass','','Tail','trim'),('^(Light_Inside|Light_Bevel|Light_Box)','Tail%','Trim','trim'),
   ('^(Frame_Front_Bumper)','BumperF','Chrome',''),('^Front_Low_Bumper','BumperF','Trim','trim'),('^Bumper_high','BumperR','Chrome',''),
   ('^Dashboard_Console_Glass',None,'',''),
   ('^(Dashboard|Radio|Center_Air|Automatic|Gear|Cassette|Pedals|Ignition|Rear_Mirror|Steering_Wheel|Inside_Console|Underneath_C)','','Inside','dash'),
   ('^(Seat|Backseat)','','Inside','seat'),('Leather|^Indoor|^Inside_Roof|Floor_Mat','','Inside','cabin'),
   ('^Bottom','','Under','under'),('^engine_|^Radiator|^Indoors_Hide','','Under','under'),('^(Exaust_high)','','Trim','trim'),('^(Exaust|Axel|Back_Axel|Back_Pipes|Gas_Tank|Gearbox|Torque|Turn_high|Oil|Reim|Red_Hub|Holder|Under_Door|Frame_Tire)','','Under','under'),
   ('Metal_Finish','','Paint',''),('Chrome_Material','','Chrome',''),('.','','Trim','trim')],
  eye=(.38,.28,1.13),hood=(0,-.75,1.12),seat=(.38,.36,.1),mate=(-.38,.36,.1),back=((.36,1.1,.33),(-.36,1.1,.33)),ride=((.4,1.95,.95),(-.4,1.95,.95))),
 hatch=dict(id='Hatch',uid='f4eae',frame=('-Y',(0,-.075),-2.07,.3715),paint=(22,80,46),paint_raw=(0,0,0),tris=125000,wheel_tris=6000,boot='down',
  smooth=35,dense={'Roof':5,'^Seat':2.5,'^Body_Body_0#0':1.6},
  loose=['^Body_Body_0','^Body_DoorPanels'],recolour={'Glass':'lens'},
  wheel='^WheelFL_',wheels='^WheelFL',tyre='Tire',axles=dict(front=-1.016,rear=1.016,track=.625),
  steer='^steeringWheel_',engine=dict(kind='four',at=(0,-1.05,.55),size=(.8,.5,.36)),dials=('^Dashboard_DashboardC',[2,0,3],0,(.02,.055)),
  tubs=dict(bay=((-.47,-1.36,.3),(.47,-.76,.72),'+Z','bay'),bootbox=((-.46,1.05,.36),(.46,1.35,.8),'+Y','carpet')),
  rules=[('^bay','','Under','under'),('^engine_','','Under','under'),('^bootbox','','Under','under'),
   ('^Body_Body_0#','Bonnet','Paint','',((-.05,.05),(-1.2,-1),(.6,.8))),('^Body_Body_0#','Boot','Paint','',((-.05,.05),(1.38,1.44),(.5,.7))),
   (r'^Body_Body_0.001#[12]\|','DoorF%','Paint',''),
   ('^Body_DoorPanels_0#','DoorF%','Inside','cabin',((-1,1),(-.3,0),(0,2))),('^Body_DoorPanels','','Inside','cabin'),
   ('^(DoorHandle)','DoorF%','Chrome',''),('^(Ru4ka)','DoorF%','Inside','dash'),('^windows_GlassS','WindowF%','Glass',''),('^windows_GlassRS','WindowR%','Glass',''),('^windows_GlassRR','WindowBack','Glass',''),('^windows_GlassF','Windscreen','Glass',''),
   ('^BackdoorHandle','Boot','Chrome',''),('^BumperFront','BumperF','Chrome',''),('^BumperRear','BumperR','Chrome',''),
   ('^Headlight_Headlight_','Head%','Head','trim'),('^Headlight','Head%','Chrome',''),('^RearLights_StopL','Tail%','Tail','trim'),('^RearLights','Tail%','Trim','trim'),('^RearLamps','Boot','Trim','trim'),
   ('^Body_Roof','','Trim','cabin'),('^Mirrors','','Chrome',''),('Chrome','','Chrome','',((-2,2),(-3,-1.3),(0,2))),('^(BodyKit|GasCaps)','','Chrome',''),
   ('^(Dashboard|Kpp|Pedal|.*dial)','','Inside','dash'),('^Seat','','Inside','seat'),('^Body_Floor','','Inside','cabin'),
   ('^Body_Body','','Paint',''),('.','','Trim','trim')],
  eye=(-.3,.12,1.08),hood=(0,-.55,1.08),seat=(-.3,.1,.2),mate=(.3,.1,.2),back=((.28,.75,.34),(-.28,.75,.34)),ride=((.3,1.55,.5),(-.3,1.55,.5))),
 truck=dict(id='Truck',uid='9641b',frame=('+X',(.56,-.008),4.345,1.0),paint=(150,134,100),paint_raw=(0,0,0),tris=135000,wheel_tris=9500,boot='down',
  drop='^Cubo.197_|^Cilindro.040',
  recolour={'^Cilindro.031_':'satin','^Cubo.(039|15[5-9]|18[345])_':'dash','Material.045$':'tyre','Material.046$':'rim','Material$':'bay','Material.08[56]':'satin','Material.0(2[89]|30)$':'bumper','Material.0(51|67)$':'cloth','Material.0(43|89)$':'lens','Material.044':'amber','Material.041':'red','Material.0(31|24|97|25|3[2-9]|47|48|21|87|88)$':'liner','Material.0(15|42|2[236]|83|14|16|19|9[1-5]|02|40|27)$':'bumper'},
  wheel='^Cilindro.00[14567]_|^Cubo.(09[3-9]|100)_',wheels='Material.04[56]_|^Cilindro.0(07|10|11|23)_',tyre='Cilindro.001_',axles=dict(front=-1.495,rear=1.495,track=.715),wheel_scale=(1.08,1.1),
  steer='^Cilindro.031_',engine=dict(kind='four',at=(0,-1.62,.72),size=(.8,.78,.4)),dial_at=[(.475,-.752,1.13,.045,1),(.37,-.752,1.13,.052,0),(.28,-.752,1.13,.033,2)],
  tubs=dict(bay=((-.46,-2.02,.4),(.46,-1.18,.95),'+Z','bay')),
  bars=dict(rack=([([(.66,.98,.98),(.66,1.02,1.72),(.58,1.02,1.8),(-.58,1.02,1.8),(-.66,1.02,1.72),(-.66,.98,.98)],.028),([(.66,1.02,1.42),(-.66,1.02,1.42)],.018),([(.64,1.02,1.66),(.68,1.75,1.0)],.022),([(-.64,1.02,1.66),(-.68,1.75,1.0)],.022)],'satin')),
  rules=[('^bay|^engine_','','Under','under'),('^rack','','Trim','trim'),('dial','','Inside','dash'),
   ('^Cube_Mat','Bonnet','Paint',''),('^Cubo.0(52|53)_','Boot','Paint',''),('^Cubo.(194|202)_','Boot','Trim','trim'),('^Cubo.005_','BumperF','Trim','trim'),('^Cubo.0(1[5-9]|20|29|7[01])_','BumperF','Trim','trim'),('^Cubo.054_','BumperR','Trim','trim'),
   ('^Cubo.0(86|89)_','Head%','Head','trim'),('^Cubo.0(87|88|01|02)_','Head%','Trim','trim'),('^Cubo.0(83|84)_','Tail%','Tail','trim'),('^Cubo.0(81|82)_','Tail%','Trim','trim'),
   ('^Cubo.0(44|75|45|74)_','DoorF%','Paint',''),('^Cubo.0(36|79|21|80)_','DoorR%','Paint',''),('^Cubo.20[45]_','WindowF%','Glass',''),('^Cubo.20[67]_','WindowR%','Glass',''),('^Cubo.208_','WindowBack','Glass',''),('^Cubo.024_','Windscreen','Glass',''),
   ('^Cubo.(198|201)_','DoorF%','Trim','trim'),('^Cubo.(199|200)_','DoorR%','Trim','trim'),
   ('^Cubo.(16[0-9])_|^Cilindro.03[2-5]_','DoorF%','Inside','cabin',((-1,1),(-.9,.1),(0,2))),('^Cubo.1(6[0-9]|7[0-4])_|^Cilindro.03[6-9]_','DoorR%','Inside','cabin'),
   ('^Cubo.(039|15[5-9]|203|18[1-5])_','','Inside','dash'),('^Cubo.(048|139|14|15[0-4])','','Inside','seat'),('^Cilindro.0(1[6-9]|2[089]|30)_','','Inside','seat'),('^Cubo.(176|178|179|180)_','','Inside','cabin'),
   ('^Cubo.0(04|72|28|31|42|77|43|76|46|03|85|47|73|23|37|78)_','','Paint',''),('^Cubo.(06[23])_|^Plano.002|^Plano_','','Under','under'),('.','','Trim','trim')],
  eye=(.38,.02,1.42),hood=(0,-.75,1.4),seat=(.34,-.05,.44),mate=(-.34,-.05,.44),back=((.36,.68,.62),(-.36,.68,.62)),ride=((.38,1.45,.72),(-.38,1.45,.72))),
)
