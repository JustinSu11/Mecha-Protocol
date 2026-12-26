--!strict
-- The two piers beside the gate where a crate lands. Roblox lights a large piece in another way from a certain distance on, so a
-- pier jumped from bright to dark in one frame as the film's camera flew in, and back as it flew out (seen in Studio on
-- 2026-12-25). So from a moment when the fire hides it, a pier keeps closer to the camera than that, along the line of sight,
-- until it is out of the picture.
local FilmKit = require(script.Parent:WaitForChild("FilmKit"))
local KingpinShots = require(script.Parent:WaitForChild("KingpinShots"))

local FilmPiers = {}

-- A piece belongs to a pier if it stands less than this from the pier's place, in studs.
local NEAR = 60
-- How long a pier takes to get back to its place, in seconds.
local BACK = 0.2

-- Where a piece that stands at `own` stands at this second.
function FilmPiers.at(pier: KingpinShots.Pier, own: Vector3, camera: Vector3, seconds: number): Vector3
	local way = Vector3.new(camera.X - own.X, 0, camera.Z - own.Z)
	local tooFar = way.Magnitude - pier.reach
	if tooFar <= 0 or seconds < pier.from then
		return own
	end
	return own + way.Unit * tooFar * FilmKit.clamp((pier.to + BACK - seconds) / BACK)
end

-- `place` is where the crate lands. Call the result in every frame.
function FilmPiers.new(stage: FilmKit.Stage, place: CFrame): (camera: Vector3, seconds: number) -> ()
	local yard = workspace:FindFirstChild("SoloYard")
	local ring = yard and yard:FindFirstChild("HangarRing")
	local look = ring and ring:FindFirstChild("YardLook")
	local pieces: { { part: BasePart, own: CFrame, pier: KingpinShots.Pier } } = {}
	for _, part in if look then look:GetChildren() else {} do
		for _, pier in KingpinShots.PIERS do
			if part:IsA("BasePart") and table.find(pier.pieces, part.Name) then
				local off = part.Position - place * pier.at
				if Vector3.new(off.X, 0, off.Z).Magnitude < NEAR then
					table.insert(pieces, { part = part, own = part.CFrame, pier = pier })
				end
			end
		end
	end
	table.insert(stage.undo, function()
		for _, piece in pieces do
			piece.part.CFrame = piece.own
		end
	end)
	return function(camera, seconds)
		for _, piece in pieces do
			local to = piece.own.Rotation + FilmPiers.at(piece.pier, piece.own.Position, camera, seconds)
			if piece.part.CFrame ~= to then
				piece.part.CFrame = to
			end
		end
	end
end

return FilmPiers
