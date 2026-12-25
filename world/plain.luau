-- A plain sky and flat light: nothing on the horizon, so only the car catches the eye. Run last, after strip.luau.
local L = game.Lighting
for _, c in { "Sky", "SunRaysEffect", "DepthOfFieldEffect" } do for _, x in L:GetChildren() do if x:IsA(c) then x:Destroy() end end end
local a = L:FindFirstChildOfClass("Atmosphere") or Instance.new("Atmosphere", L)
a.Density, a.Offset, a.Haze, a.Glare, a.Color, a.Decay = .3, 0, 1.4, 0, Color3.fromRGB(196, 206, 218), Color3.fromRGB(150, 164, 182)
local c = workspace.Terrain:FindFirstChildOfClass("Clouds") if c then c:Destroy() end
return "plain"
