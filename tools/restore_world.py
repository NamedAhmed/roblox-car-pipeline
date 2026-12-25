"""python tools/restore_world.py   (Edit) puts archive/place-world/world.rbxm (test yard, car bodies, props, light, terrain) into an EMPTY open place"""
import base64,sys,os
from studio import Studio
s=Studio(); H=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if 'EMPTY' not in s.lua('return (workspace:FindFirstChild("World") or game.ReplicatedStorage:FindFirstChild("CarBodies")) and "HAS A WORLD" or "EMPTY"'): sys.exit('This place already has a world. Nothing changed.')
b=base64.b64encode(open(H+'/archive/place-world/world.rbxm','rb').read()).decode(); s.lua('_G.load={}'); C=180000
for i in range(0,len(b),C): s.lua('table.insert(_G.load,"'+b[i:i+C]+'")')
print(s.lua('return #table.concat(_G.load)'),len(b))
print(s.lua('''local E,S=game:GetService("EncodingService"),game:GetService("SerializationService")
local list=S:DeserializeInstancesAsync(E:Base64Decode(buffer.fromstring(table.concat(_G.load)))) _G.load=nil local T=workspace.Terrain local n={}
for _,c in workspace:GetChildren() do if c.Name=="Baseplate" or c:IsA("SpawnLocation") then c:Destroy() end end
for _,k in {game.Lighting} do k:ClearAllChildren() end
for _,c in list do if c.Name=="TERRAIN" then local a=c:GetAttribute("__at") T:PasteRegion(c,Vector3int16.new(a.X,a.Y,a.Z),true) table.insert(n,"terrain "..T:CountCells())
 else local w=c:GetAttribute("__from") c:SetAttribute("__from",nil) c.Parent=w=="Workspace" and workspace or w=="Terrain" and T or game:GetService(w) table.insert(n,c.Name) end task.wait() end
return table.concat(n," ")''')[:900])
print(s.lua('''local T,L=workspace.Terrain,game.Lighting T.WaterColor,T.WaterReflectance,T.WaterTransparency,T.WaterWaveSize,T.WaterWaveSpeed=Color3.new(.047,.3294,.3608),1,.3,.15,10
pcall(function() T.Decoration=true end) pcall(function() T.GrassLength=.7 end) T:SetMaterialColor(Enum.Material.Grass,Color3.fromHex("808080")) T:SetMaterialColor(Enum.Material.Ground,Color3.fromHex("808080")) T:SetMaterialColor(Enum.Material.LeafyGrass,Color3.fromHex("6a8640"))
L.ClockTime,L.GeographicLatitude,L.Brightness,L.ExposureCompensation,L.EnvironmentDiffuseScale,L.EnvironmentSpecularScale,L.ShadowSoftness=15.5,32,3.1,.1,.75,1,.1 L.Ambient,L.OutdoorAmbient,L.FogEnd=Color3.fromRGB(60,58,56),Color3.fromRGB(112,110,108),100000
L.ColorShift_Top,L.ColorShift_Bottom=Color3.new(),Color3.new() pcall(function() L.LightingStyle=Enum.LightingStyle.Realistic L.PrioritizeLightingQuality=true end)
workspace.AuthorityMode=Enum.AuthorityMode.Server game:GetService("SoundService").DefaultListenerLocation=Enum.ListenerLocation.Camera workspace.StreamingMinRadius,workspace.StreamingTargetRadius=600,1600
return tostring(workspace.AuthorityMode).." bodies "..#game.ReplicatedStorage.CarBodies:GetChildren()'''))
s.close()
