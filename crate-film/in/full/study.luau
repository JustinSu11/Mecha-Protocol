--!nocheck
-- Test only: shows single moments of the film with one light at a time, so that the right mix can be worked out from the pictures.
-- list() -> every setup in order. show(film, one, index) puts one on the screen; a row of eight squares at the lower left says which.
local study = {}

local YARD = { 8.6, 10.6, 13.2, 15.4 }
local VOID = { 19, 20.4, 21.8 }

function study.list()
	local all = {}
	local function add(T, name, values)
		local one = { T = T, name = name, glow = 0, amb = 0, out = 0, spec = 0, diff = 0, sunB = 0, exp = 0, hold = 0.6 }
		for key, value in values do one[key] = value end
		table.insert(all, one)
	end
	local function lamp(...) return { lamps = { ... } } end
	for _, T in YARD do
		add(T, "base", { hold = 1.5 })
		add(T, "glow", { glow = 0.05 })
		add(T, "amb", { amb = 0.5 })
		add(T, "out", { out = 0.5 })
		add(T, "sunCold", { sun = { 87, 51, 46 }, sunB = 2 })
		add(T, "sunKey", { sun = { 236, 248, 252 }, sunB = 2 })
		add(T, "sunBack", { sun = { 120, 722, 951 }, sunB = 2 })
		add(T, "spec", { spec = 1, exp = 1, hold = 1.2 })
		add(T, "diff", { diff = 1, exp = 1, hold = 1.2 })
		add(T, "warm", lamp({ -42, 16, -17, 4, 60 }))
		add(T, "warmFar", lamp({ -80, 31, -42, 8, 120 }))
		add(T, "front", lamp({ 7, 34, -38, 3, 60 }))
		add(T, "frontFar", lamp({ 18, 66, -80, 8, 120 }))
		add(T, "cold", lamp({ 38, 38, 20, 5, 60 }))
		add(T, "coldFar", lamp({ 70, 56, 37, 10, 120 }))
		add(T, "red3", lamp({ 0, 5, -20, 1, 60 }, { -20, 5, 10, 1, 60 }, { 20, 5, 10, 1, 60 }))
		add(T, "gems", lamp({ 0, 20, -24, 1.2, 40 }))
		add(T, "inside", lamp({ 0, 20, -1, 1.5, 60 }))
		add(T, "high", lamp({ 0, 40, 0, 3, 60 }))
	end
	for _, T in VOID do
		add(T, "base", { hold = 1.5 })
		add(T, "amb", { amb = 0.5 })
		add(T, "sunKey", { sun = { 60, 70, 20 }, sunB = 2 })
		add(T, "sunRim", { sun = { -30, 30, -80 }, sunB = 2 })
		add(T, "sunLow", { sun = { 10, -60, 40 }, sunB = 2 })
		add(T, "spec", { spec = 1, exp = 1, hold = 1.2 })
		add(T, "diff", { diff = 1, exp = 1, hold = 1.2 })
		add(T, "key", lamp({ 30, 36, 10, 3, 60 }))
		add(T, "rim", lamp({ -16, 16, -43, 3, 60 }))
		add(T, "low", lamp({ 7, -40, 26, 5, 60 }))
		add(T, "keyFar", lamp({ 60, 70, 20, 8, 120 }))
		add(T, "rimFar", lamp({ -30, 30, -80, 8, 120 }))
		add(T, "lowFar", lamp({ 10, -60, 40, 8, 120 }))
		add(T, "vio", lamp({ 0, 0, 9, 1.5, 60 }))
	end
	add(24.1, "base", { hold = 1.5 })
	add(24.1, "glow", { glow = 0.05 })
	add(24.1, "amb", { amb = 0.5 })
	add(24.1, "out", { out = 0.5 })
	add(24.1, "sunBack", { sun = { 120, 722, 951 }, sunB = 2 })
	add(24.1, "sunKey", { sun = { 236, 248, 252 }, sunB = 2 })
	add(24.1, "sunFront", { sun = { 0.55, 0.7, -0.45 }, sunB = 2 })
	add(24.1, "spec", { spec = 1, exp = 1, hold = 1.2 })
	add(24.1, "diff", { diff = 1, exp = 1, hold = 1.2 })
	add(24.1, "gunVio", { from = "show", lamps = { { 11, 93, -165, 5, 120 }, { 111, 108, -209, 5, 120 } } })
	add(24.1, "gunRim", { from = "show", lamps = { { -33, 135, -83, 5, 120 } } })
	add(24.1, "gunFront", { from = "show", lamps = { { -110, 105, -190, 8, 120 } } })
	add(24.1, "gunNear", { from = "show", lamps = { { -73, 74, -144, 4, 120 } } })
	add(24.1, "red", { from = "show", lamps = { { -125, 26, -34, 1.5, 120 }, { 0, 26, -34, 1.5, 120 }, { 125, 26, -34, 1.5, 120 } } })
	add(24.1, "tubes", { tubes = 1 })
	add(2.6, "base", { hold = 1.5 })
	add(2.6, "glow", { glow = 0.05 })
	add(2.6, "amb", { amb = 0.5 })
	add(2.6, "out", { out = 0.5 })
	add(2.6, "sunBack", { sun = { 120, 722, 951 }, sunB = 2 })
	add(2.6, "sunDay", { sun = { 0.50, 0.66, -0.56 }, sunB = 2 })
	add(2.6, "spec", { spec = 1, exp = 1, hold = 1.2 })
	add(2.6, "diff", { diff = 1, exp = 1, hold = 1.2 })
	add(4.4, "base", { hold = 1.5 })
	add(4.4, "amb", { amb = 0.5 })
	add(4.4, "sunRim", { sun = { 0.16, 0.30, 0.94 }, sunB = 2 })
	add(4.4, "spec", { spec = 1, exp = 1, hold = 1.2 })
	add(4.4, "diff", { diff = 1, exp = 1, hold = 1.2 })
	add(4.4, "fire", lamp({ -6, -26, -26, 3, 60 }))
	add(4.4, "warm", lamp({ 34, 30, -34, 3, 60 }))
	add(4.4, "cold", lamp({ -34, 20, -30, 3, 60 }))
	return all
end

-- how Roblox turns the values of colors into light: the same light in white, gray and orange
function study.colors()
	local all = {}
	local gray_, orange = { 0.5, 0.5, 0.5 }, { 1, 0.5, 0.25 }
	local function add(name, values)
		local one = { T = 13.2, name = name, glow = 0, amb = 0, out = 0, spec = 0, diff = 0, sunB = 0, exp = 0, hold = 0.8 }
		for key, value in values do one[key] = value end
		table.insert(all, one)
	end
	local sun = { 120, 722, 951 }
	add("base", { hold = 1.5 })
	add("amb1", { amb = 0.8 })
	add("amb2", { amb = 0.4 })
	add("ambC", { ambC = orange })
	add("out1", { out = 0.8 })
	add("out2", { out = 0.4 })
	add("both", { amb = 0.4, out = 0.4 })
	add("lamp1", { lamps = { { 7, 34, -38, 2, 60 } } })
	add("lamp2", { lamps = { { 7, 34, -38, 4, 60 } } })
	add("lampG", { lamps = { { 7, 34, -38, 2, 60, gray_ } } })
	add("lampC", { lamps = { { 7, 34, -38, 2, 60, orange } } })
	add("sun1", { sun = sun, sunB = 1 })
	add("sun2", { sun = sun, sunB = 2 })
	add("sunG", { sun = sun, sunB = 1, shift = gray_ })
	add("sunC", { sun = sun, sunB = 1, shift = orange })
	add("sunC2", { sun = sun, sunB = 2, shift = orange })
	add("spec1", { spec = 1, hold = 1.2 })
	add("spec05", { spec = 0.5, hold = 1.2 })
	add("specAmb", { spec = 1, amb = 0.4, hold = 1.2 })
	add("glowC", { glow = 0.1 })
	return all
end

local marks, held = nil, {}
local V = Vector3 and Vector3.new
local function gray(x) return Color3.new(x, x, x) end
function study.show(film, one, index)
	local Lighting = game:GetService("Lighting")
	if not marks then
		marks = Instance.new("ScreenGui")
		marks.Name, marks.IgnoreGuiInset, marks.DisplayOrder, marks.Parent = "KingpinMarks", true, 3000, film.gui.Parent
		for i = 0, 7 do
			local square = Instance.new("Frame")
			square.Name, square.BorderSizePixel, square.Size, square.AnchorPoint, square.Position, square.Parent = tostring(i), 0, UDim2.fromOffset(24, 24), Vector2.new(0, 1), UDim2.new(0, 24 * i, 1, 0), marks
		end
	end
	if study.at ~= one.T then
		study.at = one.T
		film.relight()
		film.draw(one.T)
		film.lampsOff()
		film.gui.Enabled = false
		film.paint.Enabled, film.bloom.Enabled, film.bloom.Intensity = false, true, 0 -- without any BloomEffect Roblox adds its own
		for _, pane in film.panes do for _, card in pane.cards do card[1].Parent = nil end end
		local face = film.wall:FindFirstChildOfClass("SurfaceGui")
		for _, item in face:GetChildren() do if item:IsA("ImageLabel") then item.Visible = false end end
	end
	for _, item in held do item:Destroy() end
	table.clear(held)
	film.glowSet(one.glow)
	for _, tube in film.tubeLamps do tube.Brightness = one.tubes or 0 end
	Lighting.Ambient, Lighting.OutdoorAmbient = gray(one.amb), gray(one.out)
	Lighting.EnvironmentSpecularScale, Lighting.EnvironmentDiffuseScale = one.spec, one.diff
	if one.ambC then Lighting.Ambient = Color3.new(table.unpack(one.ambC)) end
	Lighting.Brightness, Lighting.ColorShift_Top, Lighting.ExposureCompensation = one.sunB, if one.shift then Color3.new(table.unpack(one.shift)) else Color3.new(), one.exp
	local around = film.center(one.T)
	if one.sun then film.sunFrom(around:VectorToWorldSpace(V(table.unpack(one.sun)).Unit)) end
	if one.from == "show" then around = film.show_ end
	local ranges = {}
	for i, lamp in one.lamps or {} do
		local holder = Instance.new("Part")
		holder.Anchored, holder.CanCollide, holder.CanQuery, holder.CanTouch, holder.Locked, holder.Transparency, holder.Size = true, false, false, false, true, 1, V(1, 1, 1)
		holder.CFrame = around * CFrame.new(lamp[1], lamp[2], lamp[3])
		local light = Instance.new("PointLight")
		light.Brightness, light.Range, light.Color, light.Parent = lamp[4], lamp[5], if lamp[6] then Color3.new(table.unpack(lamp[6])) else Color3.new(1, 1, 1), holder
		holder.Parent = film.folder
		held[i], ranges[i] = holder, `{light.Range} at {light.Brightness}`
	end
	for i = 0, 7 do marks[tostring(i)].BackgroundColor3 = gray(index // 2 ^ i % 2) end
	return `STUDY {index} {one.T} {one.name} {table.concat(ranges, ", ")}`
end
function study.over(film)
	for _, item in held do item:Destroy() end
	table.clear(held)
	if marks then marks:Destroy(); marks = nil end
	study.at = nil
end
return study
