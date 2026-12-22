--!strict
-- Showpiece parts carry a whole scene on a foot, and it has to look right on every side of a mech. Justin asked for that on
-- 2026-12-22. The foot stays flat on the side it is on, and this turns the scene. Claude's choices: the two ways below, and that
-- a scene on a wall looks away from the mech.
local Upright = {}

-- "Stand" keeps the whole scene upright, for things that float over their foot. "Spin" only turns it around the way it sticks
-- out, so that its back (+Z) is up on a wall, for things that grow out of their foot.
type Way = "Stand" | "Spin"
Upright.WAYS = {
	ForbiddenBlink2 = "Spin",
	ForbiddenEmp2 = "Stand",
	ForbiddenShield2 = "Spin",
} :: { [string]: Way }

-- On the block: how its scene is turned and moved, seen from the block.
Upright.ATTRIBUTE = "Scene"
-- On a mesh without bones: it belongs to the scene and not to the foot.
Upright.MARK = "InScene"
-- What comes after the name of a part for its full model with bones, in PartModels next to the light one.
Upright.FULL = "Full"
-- The bone that holds the foot.
local FOOT = "Root"

-- How a standing scene sits on a wall and underneath, in studs and radians. Measured on the lightning dragon: this way it touches
-- its foot least and stays within a third of a stud of its block.
local WALL = { out = 1.5, up = -0.5, turn = math.rad(15) }
local UNDER = { out = 3 }

-- The axis of the block that points up the most, seen from the block.
local function upIn(frame: CFrame): Vector3
	local up = frame:VectorToObjectSpace(Vector3.new(0, 1, 0))
	local x, y, z = math.abs(up.X), math.abs(up.Y), math.abs(up.Z)
	if y >= x and y >= z then
		return Vector3.new(0, math.sign(up.Y), 0)
	elseif x >= z then
		return Vector3.new(math.sign(up.X), 0, 0)
	end
	return Vector3.new(0, 0, math.sign(up.Z))
end

-- How the scene of this part is turned and moved, seen from its block. Nothing for a part without a scene, and for one that
-- already sits right.
function Upright.of(id: string, frame: CFrame): CFrame?
	local way = Upright.WAYS[id]
	local up, out = upIn(frame), Vector3.new(0, 1, 0)
	if not way or up.Y > 0.5 or (way == "Spin" and up.Y < -0.5) then
		return nil
	end
	if way == "Spin" then
		return CFrame.fromMatrix(Vector3.new(), out:Cross(up), out, up)
	end
	if up.Y < -0.5 then
		local back = Vector3.new(0, 0, 1)
		return CFrame.fromMatrix(out * UNDER.out, up:Cross(back), up, back)
	end
	return CFrame.fromMatrix(out * WALL.out + up * WALL.up, up:Cross(-out), up, -out) * CFrame.Angles(0, WALL.turn, 0)
end

-- Turns the scene of a model that was just put at `frame`. The bones rest in their new places, so whatever moves them afterward
-- doesn't need to know.
function Upright.turn(skin: Model, frame: CFrame, scene: CFrame)
	for _, item in skin:GetDescendants() do
		if item:IsA("Bone") and item.Name ~= FOOT then
			-- Its mesh has its own middle.
			local mesh = item:FindFirstAncestorWhichIsA("BasePart")
			local from = if mesh then frame:ToObjectSpace(mesh.CFrame) else CFrame.new()
			item.CFrame = from:Inverse() * scene * from * item.CFrame
		elseif item:IsA("BasePart") and item:GetAttribute(Upright.MARK) == true then
			item.CFrame = frame * scene * frame:ToObjectSpace(item.CFrame)
		end
	end
end

return Upright
