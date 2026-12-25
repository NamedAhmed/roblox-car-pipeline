-- Things that can lie in a boot. Any Tool of yours can go in too, this list is only for the ones the kit makes itself.
-- use(player, car, api): car is the nearest one within reach. Return true when it was used up.
local C = Color3.fromRGB
return {
	["Repair kit"] = { size = Vector3.new(1.4, .7, .8), colour = C(168, 30, 24), tip = "Click next to a car to mend it",
		use = function(_, car, api) if car:GetAttribute("Dents") or car:GetAttribute("Wreck") then api.systems.Damage.repair(car) return true end end },
	["Wash bucket"] = { size = Vector3.new(.9, 1, .9), colour = C(40, 96, 160), tip = "Click next to a car to wash it",
		use = function(_, car) for _, n in { "Dirt", "Mud", "Snow" } do car:SetAttribute(n, nil) end end },
}
