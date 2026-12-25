-- Leaves only what tests cars: pad, road, course, bays, test ground. Takes out the wood, houses, yards, loose props and roadside posts.
-- All of it is kept in archive/place-world/world.rbxm and in the place's version history (version 11).
local W, n = workspace.World, 0
for _, name in { "Yard", "Props" } do local f = W:FindFirstChild(name) if f then n += #f:GetDescendants() f:Destroy() end end
for _, p in W.Lines:GetDescendants() do if p.Name == "Post" or p.Name == "Reflector" then n += 1 p:Destroy() end end
return n .. " removed, " .. #W:GetDescendants() .. " left"
