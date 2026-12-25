import sys; sys.path.insert(0,'tools'); from real_kit import *
# Land Rover Defender 110. The file also holds a covered car, control box and arrow circle beside it (x under .6 or over 2.95).
load('5773e',length=4.6,turn=0)
for o in meshes():
    a,b=box([o]); c=(a.x+b.x)/2
    if a.x<.55 or b.x>2.95:
        print('> drop',o.name,round(a.x,2),round(b.x,2)); bpy.data.objects.remove(o)
fit(4.6)
smooth(35)
paint(['Material.005'],(.022,.06,.036),flake=0,rough=.34,metal=0)
tweak(['Material.005'],Coat_Roughness=.09,Coat_Weight=.7)
glass(['glass'],tint=(.05,.07,.06),clear=.7)
plastic(['matteblack'],(.014,.014,.015),.6)
tweak(['Material.002'],Roughness=.86)
chrome(['mirror'],rough=.02)
chrome(['Material.006','Material.007','Material.009','Material.014'],rough=.14)
lamp(['Material.003'],(.95,.3,.02)); lamp(['redplastic'],(.75,.015,.01))
finish('defender')
