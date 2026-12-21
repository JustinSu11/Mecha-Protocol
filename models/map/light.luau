--!nocheck
-- Relights the hangar ring. Justin said on 2026-12-21 that the hangar's lighting needs work, and later the same day
-- that the garage is too dark overall. So the whole ring gets brighter, and the mech in its dock is the brightest thing
-- in view. That is also how Robocraft's garage looked: white light on the robot, grey surroundings, orange bay markings
-- (docs/maps/hangar.md).
--
-- Danny's agent asked in D124 for dark ceilings between the docks. Justin's words came later and win, so the ceiling
-- strips stay lit. From D124 it keeps amber for machinery, and cool white for the way out and the bay numbers. The
-- numbers are Claude's choice. The skies set `Ambient` for the whole place, so this never touches the Lighting service.
--
-- Run it in Studio after dress.luau: `require(light)(workspace.SoloYard.HangarRing, true)` only counts, and without
-- `true` it makes the changes. It can run again: what it changed keeps an attribute, `Brightened`, and the old values
-- stay in `ColorBefore`, `ColorBrightened` (before pink and pale were corrected) and `BrightnessBefore`.

local COOL = Color3.fromHex("#C9D6DE")
local WHITE = Color3.fromHex("#FFF1DC")
local STRIP = Color3.fromHex("#CFC4B2") -- darker than the lights, because neon renders brighter than its color
local HIGH = 60 -- a strip higher than this above the floor belongs to the ceiling
local LIFT = 1.6 -- how much brighter each plain surface gets
local TOP = 0.6 -- and the brightest it may become
local LAMPS = 1.6 -- how much brighter the Concourse's lights get
-- Brightened red-brown looks salmon pink. These surfaces turn into a dusty tan of the same brightness.
local TAN_HUE, TAN_MOST = 30 / 360, 0.18
-- The floors stay mid grey, or they outshine the mech.
local FLOORS = { Deck = Color3.fromHex("#47494A"), ["Hangar slab"] = Color3.fromHex("#4C4C4C") }
-- The practice arenas' plain surfaces, by the color they had. The targets keep theirs, so they stand out.
local PRACTICE = {
	["414243"] = "7C7C79",
	["424343"] = "5A5B5A",
	["545250"] = "7C7974",
	["47494a"] = "7C7C79",
	["505152"] = "8E8F8F",
	["1e1f20"] = "2E3031",
	["3e3e3e"] = "565656",
	["303132"] = "484A4B",
	["323233"] = "484A4B",
}
local TRACK = Color3.fromHex("#2A2B2A") -- the open test track's floor: dark asphalt, but not black without the sun
-- Lights that tell the player something keep their own color: the airlock's ready lamp, the energized edge of its
-- viewing frame and the safety bar, the pilot's walkway and the builder's key light. The practice arenas keep theirs
-- too, because the targets and exits there are lit for play. They only get brighter, further down.
local KEEP = {
	LockReady = true,
	["Energized edge"] = true,
	SafetyBar = true,
	["Walk light"] = true,
	["Key light"] = true,
	PracticeArenas = true,
}
local function kept(d)
	local at = d
	while at and at ~= workspace do
		if KEEP[at.Name] then
			return true
		end
		at = at.Parent
	end
	return false
end

local function recolor(d, color, before)
	if not d:GetAttribute(before) then
		d:SetAttribute(before, d.Color) -- so the change can be undone
		d.Color = color
	end
end

-- What a brightened surface should be instead, or nil when it is fine.
local function corrected(d)
	local before = d:GetAttribute("ColorBefore")
	if not before or d:GetAttribute("ColorBrightened") then
		return nil
	end
	local hue, saturation = before:ToHSV()
	if FLOORS[d.Name] then
		return FLOORS[d.Name]
	elseif saturation > 0 and (hue < 45 / 360 or hue > 340 / 360) then
		local _, s, v = d.Color:ToHSV()
		return Color3.fromHSV(TAN_HUE, math.min(s, TAN_MOST), v)
	end
	return nil
end

-- A plain plate behind walls whose corners are cut off, where the sky showed through.
local function plate(name, size, frame, like)
	local part = Instance.new("Part")
	part.Name = name
	part.Anchored = true
	part.Size = size
	part.CFrame = frame
	part.Color = like.Color
	part.Material = like.Material
	part.Parent = like.Parent
end

-- Brightens a practice arena, and closes the gap above its exit that the sky showed through.
local function practice(arena, count, dry)
	for _, d in arena:GetDescendants() do
		local hex = d:IsA("BasePart") and d.Name ~= "Target" and PRACTICE[d.Color:ToHex()]
		if hex and not d:GetAttribute("ColorBefore") then
			count("practice arena surfaces brightened")
			if not dry then
				recolor(d, Color3.fromHex(hex), "ColorBefore")
			end
		elseif d:IsA("Light") and not d:GetAttribute("BrightnessBefore") then
			count("practice arena lights brightened")
			if not dry then
				d:SetAttribute("BrightnessBefore", d.Brightness)
				d.Brightness *= LAMPS
			end
		end
	end
	local lintel = arena:FindFirstChild("Lintel", true)
	if lintel and not arena:FindFirstChild("Lintel cap", true) then
		count("gaps above practice arena exits closed")
		if not dry then
			local pivot = arena:GetPivot()
			local x = pivot:PointToObjectSpace(lintel.Position).X
			plate("Lintel cap", Vector3.new(260, 22, 8), pivot * CFrame.new(x, 103, -385.2), lintel)
		end
	end
end

return function(ring, dry)
	local floor = ring.Docks:FindFirstChild("MechSpot", true).Position.Y
	local counts = {}
	local function count(what)
		counts[what] = (counts[what] or 0) + 1
	end

	for i, d in ring:GetDescendants() do
		if
			d:FindFirstAncestor("Dressing")
			or d:FindFirstAncestor("Clutter")
			or d:FindFirstAncestor("PilotRig")
			or kept(d)
		then
			continue -- those carry their own light, and the code animates the rig's
		elseif d:IsA("BasePart") and d.Material == Enum.Material.Neon then
			if d.Position.Y - floor > HIGH and d:FindFirstAncestor("Concourse") then
				count("ceiling strips turned white")
				if not dry then
					d.Color = STRIP
				end
			elseif d:FindFirstAncestor("Airlocks") and d.Color.B < 0.5 and d.Color.R < 0.8 then
				-- The strips palette.luau turned orange. The status lamp and the hazard yellow are brighter.
				count("airlock strips turned cool white")
				if not dry then
					d.Color = COOL
				end
			end
		elseif d:IsA("TextLabel") and (string.find(d.Text, "%d") or string.find(d.Text, "LIFT")) then
			count("bay numbers turned cool white")
			if not dry then
				d.TextColor3 = COOL
			end
		elseif d:IsA("Light") and d.Enabled then
			local exit = d:FindFirstAncestor("Airlocks") ~= nil
			count(if exit then "airlock lights turned cool" else "lights turned white, and big ones reach twice as far")
			if not dry then
				d.Color = if exit then COOL else WHITE
				if d.Range >= 40 and not d:GetAttribute("Brightened") then
					d.Range = math.min(d.Range * 2, 120)
					d:SetAttribute("Brightened", true)
				end
				d.Shadows = false
			end
			if d:FindFirstAncestor("Concourse") and not d:GetAttribute("BrightnessBefore") then
				count("Concourse lights brightened")
				if not dry then
					d:SetAttribute("BrightnessBefore", d.Brightness)
					d.Brightness *= LAMPS
				end
			end
		elseif d:IsA("BasePart") and d.Transparency < 1 and not d:GetAttribute("Brightened") then
			local h, s, v = d.Color:ToHSV()
			if v < TOP and s < 0.5 then
				count("surfaces brightened")
				if not dry then
					d:SetAttribute("ColorBefore", d.Color) -- so the change can be undone
					d.Color = Color3.fromHSV(h, s, math.min(v * LIFT, TOP))
					d:SetAttribute("Brightened", true)
				end
			end
		end
		local color = d:IsA("BasePart") and corrected(d)
		if color then
			count("pink walls and pale floors corrected")
			if not dry then
				recolor(d, color, "ColorBrightened")
			end
		end
		if i % 2000 == 0 then
			task.wait()
		end
	end
	for _, arena in ring.PracticeArenas:GetChildren() do
		practice(arena, count, dry)
		task.wait()
	end
	-- The dock in front of the test track, at the top of its gate.
	local span = ring:FindFirstChild("PracticeSpan", true)
	if span and not span.Parent:FindFirstChild("PracticeSpan backing") then
		count("gaps above the test track's gate closed")
		if not dry then
			plate(
				"PracticeSpan backing",
				Vector3.new(220, 84, 4),
				CFrame.new(span.Position + Vector3.new(0, 8, 8)),
				span
			)
		end
	end
	local track = ring.Parent:FindFirstChild("Practice")
	local slab = track and track:FindFirstChild("Slab", true)
	if slab and not slab:GetAttribute("ColorBefore") then
		count("test track floor lifted from black")
		if not dry then
			recolor(slab, TRACK, "ColorBefore")
		end
	end
	local report = {}
	for what, n in counts do
		table.insert(report, `{n} {what}`)
	end
	table.sort(report)
	return (if dry then "Would change: " else "") .. table.concat(report, ", ")
end
