-- Interiors. A car file says one word: cabin = "race" | "sport" | "classic" | "lounge" | "utility". Everything else is worked out from its seats and width.
-- A new style is one row here. A new seat, dash or wheel is one block in tools/cabin_parts.py, then: python tools/bring_mods.py cabins
-- A car can bend its style: cabin = { "sport", seats = Color3, accent = Color3, wheel = "Classic", bar = true }.
local C, M = Color3.fromRGB, Enum.Material
local Kit = {}
-- seat, dash, wheel: the part names in ReplicatedStorage.CarCabins. dials: needles or digital
Kit.styles = {
	race = { seat = "Race", dash = "Race", wheel = "Race", dials = "digital", seats = C(30, 31, 34), side = C(22, 23, 25), accent = C(170, 24, 20), dash_ = C(24, 25, 27), lining = C(28, 29, 31), cloth = M.Fabric },
	sport = { seat = "Sport", dash = "Sport", wheel = "Sport", dials = "needle", seats = C(58, 36, 26), side = C(34, 33, 34), accent = C(120, 122, 126), dash_ = C(30, 30, 32), lining = C(62, 60, 58), cloth = M.Leather },
	classic = { seat = "Classic", dash = "Classic", wheel = "Classic", dials = "cream", seats = C(120, 44, 34), side = C(120, 44, 34), accent = C(112, 66, 34), dash_ = C(44, 34, 28), lining = C(176, 164, 142), cloth = M.Leather, wood = true },
	lounge = { seat = "Classic", dash = "Sport", wheel = "Classic", dials = "needle", seats = C(70, 20, 40), side = C(50, 16, 30), accent = C(150, 116, 62), dash_ = C(26, 20, 26), lining = C(58, 44, 54), cloth = M.Fabric },
	utility = { seat = "Sport", dash = "Classic", wheel = "Sport", dials = "needle", seats = C(92, 88, 78), side = C(70, 68, 62), accent = C(96, 98, 92), dash_ = C(52, 54, 52), lining = C(112, 112, 106), cloth = M.Fabric },
}
function Kit.style(look, chosen)
	local own = look.cabin
	local name = chosen and chosen:lower() or type(own) == "table" and own[1] or own or "sport"
	local s = Kit.styles[name] or Kit.styles.sport
	if type(own) == "table" and not chosen then s = table.clone(s) for k, v in own do if k ~= 1 then s[k] = v end end end
	return s
end
-- what each mesh of a part is made of
function Kit.paint(p, s, seats)
	local n = p.Name
	local c, m, shine = s.lining, s.cloth, 0
	if n == "Seat" then c = seats or s.seats
	elseif n == "Side" then c = seats and seats:Lerp(Color3.new(), .35) or s.side
	elseif n == "Shell" then c, m, shine = C(26, 27, 29), M.SmoothPlastic, .06
	elseif n == "Belt" then c, m = s.accent, M.Fabric
	elseif n == "Dash" or n == "Cowl" then c, m = s.dash_, M.Leather
	elseif n == "Accent" then c, m, shine = s.accent, s.wood and M.Wood or M.Metal, s.wood and 0 or .08
	elseif n == "Steel" or n == "Bar" then c, m, shine = C(150, 152, 156), M.Metal, .12
	elseif n == "Mark" then c, m = s.accent, M.SmoothPlastic
	elseif n == "Grip" then c, m = C(24, 24, 26), M.Leather
	elseif n == "Floor" then c, m = C(26, 26, 27), M.Carpet
	elseif n == "Door" then c, m = s.dash_:Lerp(s.lining, .3), M.Leather
	elseif n == "Glass" then c, m, shine = C(120, 128, 134), M.Metal, .55
	elseif n == "Dark" or n == "Face" then c, m = C(18, 18, 20), M.SmoothPlastic end
	p.Color, p.Material, p.Reflectance = c, m, shine
end
return Kit
