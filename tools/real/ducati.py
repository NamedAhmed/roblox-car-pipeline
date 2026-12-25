import sys; sys.path.insert(0,'tools'); from real_kit import *
# Ducati SuperSport. Keeps the tyre, brake, seat and decal textures.
load('ee644',length=2.07,turn=0)
paint(['carpaint_red'],(.42,.004,.006),flake=0,rough=.3,metal=0)
paint(['paintRed.001'],(.40,.004,.006),flake=0,rough=.36,metal=0)
glass(['glass_clear.001'],tint=(.08,.08,.085),clear=.8)
lamp(['glass_red.001'],(.75,.01,.01)); lamp(['glass_orange.001'],(1,.32,.02))
chrome(['chrome.001'],(.7,.71,.73),.13)
metal(['metal_rough_plus.001'],(.42,.42,.43),.36); metal(['metal_black.001'],(.05,.05,.053),.42)
metal(['paintGoldSemi.001','goldChrome.001'],(.62,.42,.15),.25)
plastic(['plastic_rough_grey.001','plastic_rough_black_plus.001'],(.018,.018,.019),.5)
paint(['plasticOrange.001'],(.8,.5,.03),flake=0,rough=.35,metal=0)
tweak(['tire_sw.001'],Roughness=.85); tweak(['leather_black.001'],Roughness=.62)
finish('ducati')
