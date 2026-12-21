--!nocheck
-- Swaps the hangar ring's plain blocks and cylinders for the same modeled pieces as the arena (see swap.luau), but
-- leaves alone every part the game's code finds, moves or welds: doors, platforms, rigs, seats, zones and the like.
--
-- Run it in Studio after pieces.luau has uploaded the pieces: `require(hangar)(swap, roots)`, where `swap` is the
-- required swap.luau and `roots` are the folders to swap, such as { workspace.SoloYard.HangarRing.Docks:Dock01 }.
-- Try one dock first and look at it before running it on the whole ring.

-- Names the code looks up in the hangar (src/server/Docks, Match, Practice, Spectators, HangarStops, ArenaLaunch,
-- Elevator and src/client/WindowCovers). Their size and axes must stay as they are.
local USED = {
	Airlock = true,
	BoardingZone = true,
	BuildHere = true,
	Face = true,
	Forcefield = true,
	HangarDoor = true,
	Hatch = true,
	Head = true,
	Headset = true,
	LeftDoor = true,
	LiftCover = true,
	MechSpot = true,
	Panel = true,
	Platform = true,
	Rib = true,
	RightDoor = true,
	Rig = true,
	Seat = true,
	Shade = true,
	WindowCover = true,
	Zone = true,
}

return function(swap, roots)
	-- Parts held by a weld or motor move with something, so swapping them would break the joint.
	local held = {}
	for _, root in roots do
		for _, d in root:GetDescendants() do
			if d:IsA("JointInstance") or d:IsA("WeldConstraint") then
				if d.Part0 then
					held[d.Part0] = true
				end
				if d.Part1 then
					held[d.Part1] = true
				end
			end
		end
	end
	return swap(roots, function(part)
		return USED[part.Name]
			or held[part]
			or part.Parent.Name == "TravelStops"
			or part:FindFirstChildWhichIsA("ProximityPrompt") ~= nil
			or part:FindFirstChildWhichIsA("Attachment") ~= nil
			or next(part:GetAttributes()) ~= nil
			-- Text, decals and lights sit on a face of the part, and the swap turns the part's axes.
			or part:FindFirstChildWhichIsA("SurfaceGui") ~= nil
			or part:FindFirstChildWhichIsA("Decal") ~= nil
			or part:FindFirstChildWhichIsA("Light") ~= nil
			-- The Disc piece has too few sides for a turntable: wide cylinders stay round plain parts.
			or (part.Shape == Enum.PartType.Cylinder and math.max(part.Size.Y, part.Size.Z) > 40)
	end)
end
