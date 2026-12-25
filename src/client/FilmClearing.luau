--!strict
-- Keeps the places where a film plays free: whatever stands there, such as a practice target or someone's mech, can't be
-- seen on this player's device until the film is over.
local FilmKit = require(script.Parent:WaitForChild("FilmKit"))

local FilmClearing = {}

-- A box in the world. Its bottom is the ground.
export type Spot = { place: CFrame, low: Vector3, high: Vector3 }

-- What ends lower than this is the ground itself, in studs.
local GROUND = 12

-- Hides what stands on `spots`. Call the result again to hide mechs that came there since.
function FilmClearing.new(stage: FilmKit.Stage, spots: { Spot }): () -> ()
	local before: { [BasePart]: number } = {}
	table.insert(stage.undo, function()
		for part, was in before do
			part.LocalTransparencyModifier = was
		end
	end)

	local function isIn(position: Vector3, reach: number): boolean
		for _, spot in spots do
			local own = spot.place:PointToObjectSpace(position)
			local isAcross = own.X + reach > spot.low.X and own.X - reach < spot.high.X
			local isAlong = own.Z + reach > spot.low.Z and own.Z - reach < spot.high.Z
			if isAcross and isAlong and own.Y > spot.low.Y - reach and own.Y < spot.high.Y then
				return true
			end
		end
		return false
	end
	local function hide(part: BasePart)
		if before[part] == nil then
			before[part] = part.LocalTransparencyModifier
			part.LocalTransparencyModifier = 1
		end
	end

	local yard = workspace:FindFirstChild("SoloYard")
	local ring = yard and yard:FindFirstChild("HangarRing")
	for _, item in if ring then ring:GetDescendants() else {} do
		if item:IsA("BasePart") and item.Transparency < 1 then
			local size, turn = item.ExtentsSize, item.ExtentsCFrame.Position
			if turn.Y + size.Y / 2 > spots[1].place.Y + GROUND and isIn(turn, 0) then
				hide(item)
			end
		end
	end
	-- The far backdrop for weak phones holds a plain copy of the stage and the targets, all in one piece.
	local look = ring and ring:FindFirstChild("YardLook")
	local copy = look and look:FindFirstChild("YardFarStage")
	if copy and copy:IsA("BasePart") then
		hide(copy)
	end
	-- The chimneys behind the gates: the film's sky goes down to the roof, and the black hole draws the yard without them.
	local foundry = yard and yard:FindFirstChild("Distant foundry")
	for _, item in if foundry then foundry:GetDescendants() else {} do
		if item:IsA("BasePart") then
			hide(item)
		end
	end
	return function()
		local mechs = workspace:FindFirstChild("Mechs")
		for _, mech in if mechs then mechs:GetChildren() else {} do
			if mech:IsA("Model") and isIn(mech:GetPivot().Position, mech:GetExtentsSize().Magnitude / 2) then
				for _, part in mech:GetDescendants() do
					if part:IsA("BasePart") then
						hide(part)
					end
				end
			end
		end
	end
end

return FilmClearing
