--!nocheck
-- Moves the docks that share a bay with a practice entrance to the far side of that bay, so the entrance can be seen
-- from the walkway (entrances.luau has the rule), and closes the old test track behind Dock01, which could only be
-- reached through that dock. The practice arenas do the same job.
--
-- Run it once in Studio: `require(place)(workspace.SoloYard)`. Nothing is deleted: what goes is in
-- ServerStorage.HangarLeftovers. Export docs/maps/hangar-layout.json again afterwards.

local ServerStorage = game:GetService("ServerStorage")

-- Along the bay, in studs. The doorway is on the right, from 138 to 338.
local DOCK = -210
-- The pilot rig and the builder go to the other side of their dock, or a mech that heads for its airlock walks into
-- them.
local STATION = -196
-- The sign with the bay number stands left of the dock, where the rig goes now.
local SIGN = -24

local STATION_PARTS = { "PilotRig", "BuilderControls", "Rig", "PilotSpawn", "Guide", "Standing zone", "Pad edge" }
local SIGN_PARTS = { "Signpost", "SignLamp", "Bay no", "Wayfinding" }
-- Pieces of the bay that mark its dock.
local WITH_DOCK = { "CellID", "Locator" }

local function shift(item, move)
	if item:IsA("Model") then
		item:PivotTo(item:GetPivot() + move)
	elseif item:IsA("BasePart") then
		item.CFrame += move
	else
		for _, child in item:GetChildren() do
			shift(child, move)
		end
	end
end

local function shiftNamed(parent, names, move)
	for _, child in parent:GetChildren() do
		if table.find(names, child.Name) then
			shift(child, move)
		end
	end
end

return function(yard)
	local ring = yard.HangarRing
	local leftovers = ServerStorage:FindFirstChild("HangarLeftovers") or Instance.new("Folder")
	leftovers.Name = "HangarLeftovers"
	leftovers.Parent = ServerStorage
	local moved = 0
	for _, arena in ring.PracticeArenas:GetChildren() do
		local bay = ring.Concourse[arena:GetAttribute("Bay")]
		local dock = ring.Docks[(string.gsub(bay.Name, "Bay", "Dock"))]
		if dock:GetAttribute("Aside") then
			continue
		end
		local along = dock.MechSpot.CFrame.RightVector
		shift(dock, along * DOCK)
		shiftNamed(dock, STATION_PARTS, along * STATION)
		shiftNamed(bay, SIGN_PARTS, along * SIGN)
		shiftNamed(bay, WITH_DOCK, along * DOCK)
		local reserve = bay:FindFirstChild("Reserve")
		if reserve then
			reserve.Name = `{bay.Name} Reserve`
			reserve.Parent = leftovers
		end
		dock:SetAttribute("Aside", true)
		moved += 1
	end
	return `{moved} docks moved`
end
