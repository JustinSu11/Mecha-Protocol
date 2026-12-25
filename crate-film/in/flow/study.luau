--!nocheck
-- Test only: single moments of the film with one light at a time, so that the right mix can be worked out from the pictures.
-- It uses the film's own table of lights, so what is measured is what the game does. A row of eight squares says which setup shows.
local Lighting = game:GetService("Lighting")
local study = {}

local WHITE = "FFFFFF"
function study.list()
	local all = {}
	local function add(T, name, values)
		local one = { T = T, name = name, yard = 0, amb = 0, spec = 0, sun = 0, exp = 0, hold = 0.5 }
		for key, value in values do one[key] = value end
		table.insert(all, one)
	end
	local function lamp(...) return { lamps = { ... } } end
	local function each(T, setups)
		add(T, "base", { hold = 1.3 })
		add(T, "amb", { amb = 0.5 })
		add(T, "spec", { spec = 1, exp = 1, hold = 1 })
		for _, one in setups do add(T, one[1], one[2]) end
	end
	local YARD = {
		{ "yard", { yard = 0.125, hold = 0.7 } },
		{ "sunKey", { from = { 236, 248, 252 }, sun = 2 } },
		{ "sunBack", { from = { 120, 722, 951 }, sun = 2 } },
		{ "warm", lamp({ -42, 16, -17, 4, 60 }) },
		{ "warmFar", lamp({ -80, 31, -42, 8, 120 }) },
		{ "front", lamp({ 7, 34, -38, 3, 60 }) },
		{ "frontFar", lamp({ 18, 66, -80, 8, 120 }) },
		{ "cold", lamp({ 38, 38, 20, 5, 60 }) },
		{ "coldFar", lamp({ 70, 56, 37, 10, 120 }) },
		{ "red3", lamp({ 0, 5, -20, 1, 60 }, { -20, 5, 10, 1, 60 }, { 20, 5, 10, 1, 60 }) },
		{ "inside", lamp({ 0, 20, -1, 1.5, 60 }) },
		{ "high", lamp({ 0, 40, 0, 3, 60 }) },
	}
	for _, T in { 5.9, 7.2, 8.6, 10.6, 12.2, 13.2, 15.2, 16.4 } do
		each(T, YARD)
		if T == 10.6 or T == 12.2 then add(T, "gems", lamp({ 0, 20, -24, 1.2, 40 })) end
	end
	for _, T in { 18.8, 20.4, 21.8 } do
		each(T, {
			{ "sunKey", { from = { 60, 70, 20 }, sun = 2 } },
			{ "sunRim", { from = { -30, 30, -80 }, sun = 2 } },
			{ "sunLow", { from = { 10, -60, 40 }, sun = 2 } },
			{ "key", lamp({ 30, 36, 10, 3, 60 }) },
			{ "rim", lamp({ -16, 16, -43, 3, 60 }) },
			{ "low", lamp({ 7, -40, 26, 5, 60 }) },
			{ "keyFar", lamp({ 60, 70, 20, 8, 120 }) },
			{ "rimFar", lamp({ -30, 30, -80, 8, 120 }) },
			{ "lowFar", lamp({ 10, -60, 40, 8, 120 }) },
			{ "vio", lamp({ 0, 0, 9, 1.5, 60 }) },
		})
	end
	for _, T in { 23.2, 24.2, 26 } do
		each(T, {
			{ "yard", { yard = 0.25, hold = 0.7 } },
			{ "sunBack", { from = { 120, 722, 951 }, sun = 2 } },
			{ "sunKey", { from = { 236, 248, 252 }, sun = 2 } },
			{ "sunFront", { from = { 0.55, 0.7, -0.45 }, sun = 2 } },
			{ "gunVio", lamp({ 64.3, 10, -28.3, 5, 120 }, { 164.3, 25, -72.3, 5, 120 }) },
			{ "gunRim", lamp({ 20.3, 52, 53.7, 5, 120 }) },
			{ "gunFront", lamp({ -56.7, 22, -53.3, 8, 120 }) },
			{ "gunNear", lamp({ -19.7, -9, -7.3, 4, 120 }) },
			{ "red", { lamps = { { -125, 26, -34, 1.5, 120 }, { 0, 26, -34, 1.5, 120 }, { 125, 26, -34, 1.5, 120 } }, stays = true } },
		})
	end
	for _, T in { 3.3, 4.4 } do
		each(T, {
			{ "sunRim", { from = { 0.16, 0.30, 0.94 }, sun = 2 } },
			{ "sunBack", { from = { 120, 722, 951 }, sun = 2 } },
			{ "fire", lamp({ -6, -26, -26, 3, 60 }) },
			{ "warm", lamp({ 34, 30, -34, 3, 60 }) },
			{ "cold", lamp({ -34, 20, -30, 3, 60 }) },
		})
	end
	return all
end

local marks
local kept
function study.show(film, looks, one, index)
	if not marks then
		marks = Instance.new("ScreenGui")
		marks.Name, marks.IgnoreGuiInset, marks.DisplayOrder = "KingpinMarks", true, 3000
		for i = 0, 7 do
			local square = Instance.new("Frame")
			square.Name, square.BorderSizePixel, square.Size, square.AnchorPoint, square.Position, square.Parent = tostring(i), 0, UDim2.fromOffset(24, 24), Vector2.new(0, 1), UDim2.new(0, 24 * i, 1, 0), marks
		end
		marks.Parent = film.gui.Parent
		kept = table.clone(looks)
	end
	local gray = Color3.new(one.amb, one.amb, one.amb):ToHex()
	local from = one.from or { 0, 1, 0 }
	local look = { ambient = gray, sun = one.sun, tint = "000000", from = Vector3.new(from[1], from[2], from[3]), specular = one.spec, exposure = 0, yard = if one.yard > 0 then one.yard else 1e-3, lamps = {} }
	for i, lamp in one.lamps or {} do
		look.lamps[i] = { at = Vector3.new(lamp[1], lamp[2], lamp[3]), color = WHITE, brightness = lamp[4], range = lamp[5], stays = one.stays }
	end
	for name in kept do looks[name] = look end
	film.draw(one.T)
	-- only the solid things, as the light alone shows them
	film.gui.Enabled = false
	local folder = workspace:FindFirstChild("CrateFilm")
	for _, item in folder:GetChildren() do if item.Name:find("^Sky%-") then item.Parent = nil end end
	for _, item in Lighting:GetChildren() do
		if item:IsA("ColorCorrectionEffect") then item.Enabled = false elseif item:IsA("BloomEffect") then item.Intensity = 0 end
	end
	Lighting.ExposureCompensation = one.exp
	for i = 0, 7 do
		local on = index // 2 ^ i % 2
		marks[tostring(i)].BackgroundColor3 = Color3.new(on, on, on)
	end
	return `STUDY {index} {one.T} {one.name} sun {Lighting.Brightness} ambient {Lighting.Ambient} specular {Lighting.EnvironmentSpecularScale}`
end
function study.over(film, looks)
	if marks then marks:Destroy(); marks = nil end
	for name, look in kept or {} do looks[name] = look end
	kept = nil
	film.gui.Enabled = true
end
return study
