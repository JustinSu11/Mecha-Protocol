--!strict
-- Cuts the model of a punching arm into an upper arm, a forearm and a hand, so it can swing. Looks only: the solid block
-- that gets hit stays in one piece. The name of each mesh says which piece it belongs to, such as `Body_Accent.Fore`.
local LegSkin = require("./LegSkin")
local Punch = require("./Punch")

local ArmSkin = {}

-- Which piece carries a mesh that the arm's effect moves (`meshes` in ShowpieceKit).
local LOOSE: { [string]: string } = { HaloA = "Fore", LawA = "Fore", HaloB = "Hand", LawB = "Hand", LampA = "Upper" }

-- Call this before the block goes into the world. `root` is the part of the model that is joined to the block. The arm
-- turns at its shoulder with the `SkinJoint` of the block, and with its `Elbow` and `Wrist` joints. A model without
-- these pieces stays whole and only turns at the shoulder.
function ArmSkin.split(block: BasePart, skin: Model, root: BasePart)
	local pieces: { [string]: { BasePart } } = { Upper = {}, Fore = {}, Hand = {} }
	for _, item in skin:GetDescendants() do
		if item:IsA("BasePart") and item ~= root then
			local piece = string.match(item.Name, "^Body_%a+%.(%a+)$") or "Upper"
			table.insert(pieces[LOOSE[piece] or piece] or pieces.Upper, item)
		end
	end
	if #pieces.Fore == 0 or #pieces.Hand == 0 then
		return
	end
	LegSkin.loosen(skin)
	LegSkin.hold(root, pieces.Upper)
	local fore = LegSkin.carrier(block, root, "Fore", "Elbow")
	LegSkin.hold(fore, pieces.Fore)
	LegSkin.hold(LegSkin.carrier(block, fore, "Hand", "Wrist"), pieces.Hand)
end

local JOINTS = Punch.JOINTS
local SHOULDER = Vector3.new(JOINTS.shoulder.x, JOINTS.shoulder.y, JOINTS.shoulder.z)
local ELBOW = Vector3.new(JOINTS.elbow.x, JOINTS.elbow.y, JOINTS.elbow.z)
local WRIST = Vector3.new(JOINTS.wrist.x, JOINTS.wrist.y, JOINTS.wrist.z)
-- Which way the forearm of a resting arm points.
local FORWARD = (WRIST - ELBOW).Unit

-- Turns a piece around `at` by this many degrees.
local function bend(at: Vector3, degrees: number): CFrame
	return CFrame.new(at) * CFrame.Angles(math.rad(degrees), 0, 0) * CFrame.new(-at)
end

-- How the `SkinJoint`, the `Elbow` and the `Wrist` of an arm are turned in this pose. `upright` is how its model stands in
-- its block, and `way` where the punch goes, seen from the upright model.
function ArmSkin.joints(pose: Punch.Pose, way: Vector3, upright: CFrame): (CFrame, CFrame, CFrame)
	local rest = Punch.REST
	local aimed = CFrame.new():Lerp(CFrame.lookAt(Vector3.zero, way), pose.aim)
	local shoulder = upright * CFrame.new(SHOULDER) * aimed * CFrame.new(-SHOULDER)
	return shoulder * bend(SHOULDER, pose.shoulder - rest.shoulder),
		bend(ELBOW, pose.elbow - rest.elbow),
		CFrame.new(FORWARD * pose.out) * bend(WRIST, pose.wrist - rest.wrist)
end

-- Where the middle of a rod of this length goes that ends in the hand, which has slid `out`, seen from the forearm.
function ArmSkin.rod(out: number, length: number): CFrame
	local middle = WRIST + FORWARD * (out - length / 2)
	return CFrame.lookAt(middle, middle + FORWARD, Vector3.xAxis)
end

return ArmSkin
