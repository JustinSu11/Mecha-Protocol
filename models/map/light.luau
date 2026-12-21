--!nocheck
-- Relights the hangar ring, to match the arena's skies (PR 705). Justin said on 2026-12-21 that the hangar's lighting
-- needs work, not only the arena's. Every strip glowed at the same strength, so nothing stood out. Now the light
-- sits in pools over the docks, with dark ceiling between them.
--
-- The look follows what Danny's agent wrote in D124: warm work light over the docks, amber only on active machinery,
-- cool white for the way out and the bay numbers, and long ceiling runs dark between stations. The numbers are
-- Claude's choice. References are in docs/maps/hangar.md. The skies set `Ambient` for the whole place, so this script
-- never touches the Lighting service.
--
-- Run it in Studio after dress.luau: `require(light)(workspace.SoloYard.HangarRing, true)` only counts, and without
-- `true` it makes the changes. It can run again.

local COOL = Color3.fromHex("#C9D6DE")
local WARM = Color3.fromHex("#FFD099")
local SOOT = Color3.fromHex("#242628")
local HIGH = 60 -- a strip higher than this above the floor belongs to the ceiling
local STATION = 150 -- ceiling strips this close to a dock's middle stay lit

return function(ring, dry)
	local spots = {}
	for _, dock in ring.Docks:GetChildren() do
		local spot = dock:FindFirstChild("MechSpot", true)
		if spot then
			table.insert(spots, spot.Position)
		end
	end
	local floor = spots[1].Y
	local function atDock(position)
		for _, spot in spots do
			if (Vector3.new(position.X, spot.Y, position.Z) - spot).Magnitude < STATION then
				return true
			end
		end
		return false
	end

	local counts = {}
	local function count(what)
		counts[what] = (counts[what] or 0) + 1
	end

	for i, d in ring:GetDescendants() do
		if d:FindFirstAncestor("Dressing") or d:FindFirstAncestor("Clutter") or d:FindFirstAncestor("PilotRig") then
			continue -- those carry their own light, and the code animates the rig's
		elseif d:IsA("BasePart") and d.Material == Enum.Material.Neon then
			if d.Position.Y - floor > HIGH and d:FindFirstAncestor("Concourse") and not atDock(d.Position) then
				count("ceiling strips switched off")
				if not dry then
					d.Material = Enum.Material.Metal
					d.Color = SOOT
					for _, child in d:GetDescendants() do
						if child:IsA("Light") then
							child.Enabled = false
						end
					end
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
			local host = d:FindFirstAncestorWhichIsA("BasePart")
			local exit = d:FindFirstAncestor("Airlocks") ~= nil
			local off = host
				and host.Position.Y - floor > HIGH
				and d:FindFirstAncestor("Concourse")
				and not atDock(host.Position)
			count(
				if off
					then "ceiling lights switched off"
					elseif exit then "airlock lights turned cool"
					else "lights kept warm"
			)
			if not dry then
				d.Enabled = not off
				d.Color = if exit then COOL else WARM
				d.Shadows = false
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
