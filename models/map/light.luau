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
-- `true` it makes the changes. It can run again: what it brightened keeps an attribute, `Brightened`.

local COOL = Color3.fromHex("#C9D6DE")
local WHITE = Color3.fromHex("#FFF1DC")
local STRIP = Color3.fromHex("#CFC4B2") -- darker than the lights, because neon renders brighter than its color
local HIGH = 60 -- a strip higher than this above the floor belongs to the ceiling
local LIFT = 1.6 -- how much brighter each plain surface gets
local TOP = 0.6 -- and the brightest it may become

return function(ring, dry)
	local floor = ring.Docks:FindFirstChild("MechSpot", true).Position.Y
	local counts = {}
	local function count(what)
		counts[what] = (counts[what] or 0) + 1
	end

	for i, d in ring:GetDescendants() do
		if d:FindFirstAncestor("Dressing") or d:FindFirstAncestor("Clutter") or d:FindFirstAncestor("PilotRig") then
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
		elseif d:IsA("BasePart") and d.Transparency < 1 and not d:GetAttribute("Brightened") then
			local h, s, v = d.Color:ToHSV()
			if v < TOP and s < 0.5 then
				count("surfaces brightened")
				if not dry then
					d.Color = Color3.fromHSV(h, s, math.min(v * LIFT, TOP))
					d:SetAttribute("Brightened", true)
				end
			end
		end
		if i % 2000 == 0 then
			task.wait()
		end
	end
	local report = {}
	for what, n in counts do
		table.insert(report, `{n} {what}`)
	end
	table.sort(report)
	return (if dry then "Would change: " else "") .. table.concat(report, ", ")
end
