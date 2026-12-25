-- Interiors. A car file says one word: cabin = "race" | "sport" | "classic" | "lounge" | "utility". Everything else is worked out from its seats and width.
-- A new style is one row here. A new seat, dash or wheel is one block in tools/cabin_parts2.py, then: python tools/bring_mods.py cabins
-- A car can bend its style: cabin = { "sport", seats = Color3, accent = Color3, wheel = "Classic", bar = true }.
local C, M = Color3.fromRGB, Enum.Material
local Kit = {}
-- seat, dash, wheel: the part names in ReplicatedStorage.CarCabins. dials: needles or digital
Kit.styles = {
	race = { seat = "Race", dash = "Race", wheel = "Race", dials = "digital", seats = C(30, 31, 34), side = C(22, 23, 25), accent = C(170, 24, 20), dash_ = C(24, 25, 27), lining = C(28, 29, 31), cloth = M.Fabric },
	sport = { seat = "Sport", dash = "Sport", wheel = "Sport", dials = "needle", seats = C(58, 36, 26), side = C(34, 33, 34), accent = C(120, 122, 126), dash_ = C(30, 30, 32), lining = C(62, 60, 58), cloth = M.Leather },
	classic = { seat = "Classic", dash = "Classic", wheel = "Classic", dials = "cream", seats = C(120, 44, 34), side = C(120, 44, 34), accent = C(112, 66, 34), dash_ = C(44, 34, 28), lining = C(176, 164, 142), cloth = M.Leather, wood = true },
	lounge = { seat = "Lounge", dash = "Lounge", wheel = "Lounge", dials = "needle", seats = C(70, 20, 40), side = C(50, 16, 30), accent = C(150, 116, 62), dash_ = C(26, 20, 26), lining = C(58, 44, 54), cloth = M.Fabric },
	utility = { seat = "Utility", dash = "Utility", wheel = "Utility", dials = "needle", seats = C(92, 88, 78), side = C(70, 68, 62), accent = C(96, 98, 92), dash_ = C(52, 54, 52), lining = C(112, 112, 106), cloth = M.Fabric },
}
function Kit.style(look, chosen)
	local own = look.cabin
	local name = chosen and chosen:lower() or type(own) == "table" and own[1] or own or "sport"
	local s = Kit.styles[name] or Kit.styles.sport
	if type(own) == "table" and not chosen then s = table.clone(s) for k, v in own do if k ~= 1 then s[k] = v end end end
	return s
end
-- what each mesh of a part is made of: a surface from MaterialService.CarSurfaces (tools/surfaces.py) and a colour
local SURFACES = game:GetService("MaterialService"):FindFirstChild("CarSurfaces")
local INK, SOFT, METAL = C(30, 31, 34), C(44, 45, 48), C(176, 177, 180)
function Kit.paint(p, s, seats)
	local n = p.Name
	local cloth = s.cloth == M.Fabric and "fabric" or "leather"
	local c, on, shine = s.lining, "leather", 0
	if n == "Seat" then c, on = seats or s.seats, cloth
	elseif n == "Side" then c = seats and seats:Lerp(Color3.new(), .35) or s.side
	elseif n == "Stitch" then c, on = s.stitch or C(206, 190, 160), "fabric"
	elseif n == "Belt" then c, on = s.belt or C(34, 34, 37), "fabric"
	elseif n == "Dash" or n == "Cowl" then c = s.dash_
	elseif n == "Door" then c = s.dash_:Lerp(s.lining, .3)
	elseif n == "Lining" then on = "fabric"
	elseif n == "Floor" or n == "Carpet" then c, on = s.carpet or s.dash_:Lerp(Color3.new(), .15), "carpet"
	elseif n == "Grip" then c = INK
	elseif n == "Wood" then c, on, shine = C(150, 92, 52), "wood", .04
	elseif n == "Accent" then c, on, shine = s.accent, s.wood and "wood" or "satin", .03
	elseif n == "Mark" then c, on = s.mark or C(214, 44, 28), "plastic"
	elseif n == "Steel" or n == "Bar" then c, on, shine = METAL, "steel", .1
	elseif n == "Trim" then c, on, shine = C(120, 121, 125), "satin", .05
	elseif n == "Button" or n == "Vent" then c, on = SOFT, "plastic"
	elseif n == "Glass" then c, on, shine = C(120, 128, 134), nil, .55
	elseif n == "Screen" then c, on, shine = C(8, 9, 11), nil, .03
	else c, on = INK, "plastic" end -- Shell, Dark, Face
	local v = on and SURFACES and SURFACES:FindFirstChild("Car_" .. on)
	p.Color, p.Material, p.MaterialVariant, p.Reflectance = c, v and v.BaseMaterial or M.SmoothPlastic, v and v.Name or "", shine
end
return Kit
