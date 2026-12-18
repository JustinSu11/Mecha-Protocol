--!strict
-- Cuts the model of a leg into a thigh, a shin and a foot, so it can bend at the knee and keep its foot flat.
-- Looks only: the solid block that gets hit stays in one piece.
local LegSkin = {}

LegSkin.JOBS = { Leg = true, SpiderLeg = true } :: { [string]: boolean }

-- Where the cuts go, as shares of the leg's height above its sole. A model can set its own with the number
-- attributes `Knee` and `Ankle`.
local KNEE, ANKLE = 0.5, 0.14
-- The size of the hidden part that carries a shin or a foot, in studs.
local CARRIER = 0.05

local function share(skin: Model, name: string, usual: number): number
	local own = skin:GetAttribute(name)
	return if typeof(own) == "number" and own > 0 and own < 1 then own else usual
end

local function carrier(block: BasePart, root: BasePart, name: string, joint: string): BasePart
	local part = Instance.new("Part")
	part.Name = name
	part.Size = Vector3.one * CARRIER
	part.Transparency = 1
	part.Massless = true
	part.CanCollide = false
	part.CanTouch = false
	part.CanQuery = false
	part.CFrame = root.CFrame
	local weld = Instance.new("Weld")
	weld.Name = joint
	weld.Part0 = root
	weld.Part1 = part
	weld.Parent = block
	-- Next to the model, not inside it, so it is never taken off as a small piece of a distant mech.
	part.Parent = block
	return part
end

-- `root` is the part of the model that is joined to the block. Call this before the block goes into the world.
-- Walk bends the leg by turning the `SkinJoint`, `Knee` and `Ankle` joints of the block. The block's `Knee` and
-- `Ankle` attributes say how high above its middle the cuts are, in studs.
function LegSkin.split(block: BasePart, skin: Model, root: BasePart)
	local height = block.Size.Y
	local knee = (share(skin, "Knee", KNEE) - 0.5) * height
	local ankle = math.min((share(skin, "Ankle", ANKLE) - 0.5) * height, knee)
	local thigh: { BasePart }, shin: { BasePart }, foot: { BasePart } = {}, {}, {}
	for _, item in skin:GetDescendants() do
		if item:IsA("BasePart") and item ~= root then
			local up = root.CFrame:PointToObjectSpace(item.Position).Y
			table.insert(if up < ankle then foot elseif up < knee then shin else thigh, item)
		end
	end
	-- A model in one piece can't bend, so Walk moves it whole.
	if #thigh == 0 or #shin == 0 then
		return
	end
	-- The model came welded together as one. Every piece gets held by its own part of the leg instead.
	for _, item in skin:GetDescendants() do
		if item:IsA("JointInstance") or item:IsA("WeldConstraint") then
			item:Destroy()
		end
	end
	local function hold(base: BasePart, pieces: { BasePart })
		for _, piece in pieces do
			-- Not a WeldConstraint, so a piece that was taken off a distant mech comes back in the right place.
			local weld = Instance.new("Weld")
			weld.Name = "Hold"
			weld.Part0 = base
			weld.Part1 = piece
			weld.C0 = base.CFrame:ToObjectSpace(piece.CFrame)
			weld.Parent = piece
		end
	end
	hold(root, thigh)
	hold(carrier(block, root, "Shin", "Knee"), shin)
	block:SetAttribute("Knee", knee)
	if #foot > 0 then
		hold(carrier(block, root, "Foot", "Ankle"), foot)
		block:SetAttribute("Ankle", ankle)
	end
end

return LegSkin
