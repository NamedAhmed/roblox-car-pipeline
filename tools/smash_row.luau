-- In Play, on the server, sitting in the Skyline: drives through a row of every kind at KMH and says what each one cost.
local KMH = ... or 100
local RS, CS = game.ReplicatedStorage, game:GetService("CollectionService")
local root = workspace.Cars.Skyline.Root
local old = workspace:FindFirstChild("TestRow") if old then old:Destroy() end
local F = Instance.new("Folder") F.Name = "TestRow" F.Parent = workspace
local row = { "cone", "box", "bin", "barrel", "crate", "fence", "mailbox", "sign", "lamp", "wall", "jersey" }
local props = {}
for i, k in row do local p = RS.Breakables[k].Whole:Clone() p.Name = k p:PivotTo(CFrame.new(i % 2 == 0 and .8 or -.8, 0, 200 - i * 38)) p.Parent = F props[i] = p end
task.wait(1)
local o = {}
local u = KMH / 3.6 * 3.57
root.Anchored = false
root.CFrame = CFrame.new(0, 1.8, 215) root.AssemblyAngularVelocity = Vector3.zero
root.AssemblyLinearVelocity = Vector3.new(0, 0, -u)
for i, p in props do
	local z = 200 - i * 38
	local t = os.clock()
	while root.Position.Z > z + 14 and os.clock() - t < 4 do task.wait() end
	root.CFrame = CFrame.new(0, root.Position.Y, z + 14) root.AssemblyLinearVelocity = Vector3.new(0, 0, -u) root.AssemblyAngularVelocity = Vector3.zero
	local home = p.Position
	task.wait(.05)
	local a = root.AssemblyLinearVelocity.Magnitude
	t = os.clock()
	while root.Position.Z > z - 6 and os.clock() - t < 2 do task.wait() end
	local yaw = math.deg(root.AssemblyAngularVelocity.Y)
	table.insert(o, ("%s -%.1f km/h%s%s"):format(p.Name, (a - root.AssemblyLinearVelocity.Magnitude) / 3.57 * 3.6, p:GetAttribute("Down") and (p:GetAttribute("Lean") and " leaned" or " broke") or (p.Position - home).Magnitude > .3 and " shoved" or " STANDS", math.abs(yaw) > 15 and (" turn %.0f"):format(yaw) or ""))
end
return KMH .. ": " .. table.concat(o, ", ")
