--!strict
-- Cuts the model of a leg into a thigh, a shin and a foot, so it can bend at the knee and keep its foot flat.
-- Looks only: the solid block that gets hit stays in one piece.
local LegSkin = {}

LegSkin.JOBS = {
	Leg = true,
	SpiderLeg = true,
	ArchSpiderLeg = true,
	ReverseLeg = true,
	QuadLeg = true,
	SkateLeg = true,
} :: { [string]: boolean }

type Point = { x: number, y: number, z: number }
-- The joints of a leg that stands bent, in studs from the middle of its block: right, up and back. Every model of that
-- type is made standing like this. The knee always bends toward `pole`. Without an ankle, the tip is part of the shin.
-- `step` is how long its steps are, as a share of a plain leg's as tall as this one, and `width` is how wide its foot is.
-- `fan` is how far it spreads away from the legs next to it while it walks, as a share of how far along the side it sits.
-- A leg with `point` stands on one sharp tip instead of a sole.
export type Shape = {
	hip: Point,
	knee: Point,
	ankle: Point?,
	tip: Point,
	pole: Point,
	step: number,
	width: number,
	fan: number,
	point: boolean?,
}

local function point(x: number, y: number, z: number): Point
	return { x = x, y = y, z = z }
end

LegSkin.SHAPES = {
	-- A two-legged mech's leg: the thigh leans forward to the knee, and the shin leans back to the ankle.
	Leg = {
		hip = point(0, 25, 0),
		knee = point(0, 1, -2.6),
		ankle = point(0, -18, 2.6),
		tip = point(0, -25, 0),
		pole = point(0, 0, -1),
		step = 1,
		width = 12,
		fan = 0,
	},
	-- The two spider legs. Justin picked both on 2026-12-22, see docs/references/mech-look. They go up from the side of the
	-- mech over one knee and down to one sharp tip far outside. `models/kit/spiderleg.py` has the same joints.
	-- They fan out when they walk, so the long shins of neighbors stay apart.
	-- This one has a short thigh and a long hooked blade.
	SpiderLeg = {
		hip = point(-15, 0, 0),
		knee = point(-1, 6.6, 0),
		ankle = point(12, -13.2, 0),
		tip = point(14, -20, 0),
		pole = point(0, 1, 0),
		step = 0.8,
		width = 12,
		fan = 0.38,
		point = true,
	},
	-- And this one is a thin, high arch.
	ArchSpiderLeg = {
		hip = point(-15, 0, 0),
		knee = point(1.5, 13.6, 0),
		ankle = point(11.2, -6.5, 0),
		tip = point(14.2, -20, 0),
		pole = point(0, 1, 0),
		step = 0.8,
		width = 12,
		fan = 0.38,
		point = true,
	},
	-- Its knee points backward, like a bird's leg.
	ReverseLeg = {
		hip = point(0, 25, 0),
		knee = point(0, 3, 8),
		ankle = point(0, -17, -4),
		tip = point(0, -25, 0),
		pole = point(0, 0, 1),
		step = 1,
		width = 12,
		fan = 0,
	},
	-- A short thigh goes up from the side of the mech to a high knee. From there a long blade slants down and out to one
	-- sharp point. Justin approved the shape and then asked for the point, see docs/references/mech-look.
	-- `models/kit/quadleg.py` has the same joints.
	QuadLeg = {
		hip = point(-20, 0, 0),
		knee = point(-2.1, 7.9, 0),
		ankle = point(13.1, -13.2, 0),
		tip = point(14.9, -21.5, 0),
		pole = point(0, 1, 0),
		step = 0.8,
		width = 12,
		fan = 0.38,
		point = true,
	},
} :: { [string]: Shape }

-- Where the cuts go, as shares of the leg's height above its sole. A model can set its own with the number
-- attributes `Knee` and `Ankle`.
local KNEE, ANKLE = 0.5, 0.14
-- The knee and the ankle of a model without a shape whose meshes say which piece they belong to, in studs above its middle.
local JOINTS: { [string]: { knee: number, ankle: number } } = {
	ExtinctionSkateLeg = { knee = 3, ankle = -13 },
	GodSkateLeg = { knee = 3, ankle = -13 },
	ForbiddenSkateLeg = { knee = 3, ankle = -13 },
	CataclysmSkateLeg = { knee = 2.4, ankle = -14.6 },
	ColossusSkateLeg = { knee = 4, ankle = -9 },
	JunkSkateLeg = { knee = 2, ankle = -14 },
	SalvageSkateLeg = { knee = 3, ankle = -13 },
	MilitarySkateLeg = { knee = 2, ankle = -13 },
	RiotSkateLeg = { knee = 3.9, ankle = -8.7 },
	StreetSkateLeg = { knee = 2, ankle = -14 },
	SiegeSkateLeg = { knee = 2, ankle = -13 },
	WarlordSkateLeg = { knee = 2.5, ankle = -13 },
}
-- A cap this close to the middle of a joint, in studs, goes with the piece below it.
local ON_JOINT = 0.05
-- The size of the hidden part that carries a shin or a foot, in studs.
local CARRIER = 0.05

-- How far a point is from the straight line between two joints.
local function away(at: Point, from: Point, to: Point): number
	local x, y, z = to.x - from.x, to.y - from.y, to.z - from.z
	local done = ((at.x - from.x) * x + (at.y - from.y) * y + (at.z - from.z) * z) / (x * x + y * y + z * z)
	done = math.clamp(done, 0, 1)
	return math.sqrt((at.x - from.x - x * done) ^ 2 + (at.y - from.y - y * done) ^ 2 + (at.z - from.z - z * done) ^ 2)
end

-- Which part of a bent leg a piece with its middle at this point belongs to.
function LegSkin.pieceAt(shape: Shape, x: number, y: number, z: number): "Thigh" | "Shin" | "Foot"
	local at = point(x, y, z)
	if shape.ankle and y < shape.ankle.y + ON_JOINT then
		return "Foot"
	end
	local low = shape.ankle or shape.tip
	return if away(at, shape.knee, low) < away(at, shape.hip, shape.knee) + ON_JOINT then "Shin" else "Thigh"
end

-- Our own models say in the name of each mesh which piece it belongs to, such as `Body_Accent.Shin`. A guard over the knee can
-- have its middle above the joint and still has to move with the shin.
function LegSkin.pieceOf(name: string): "Thigh" | "Shin" | "Foot" | nil
	local piece = string.match(name, "^Body_%a+%.(%a+)$")
	return if piece == "Thigh" then "Thigh" elseif piece == "Shin" then "Shin" elseif piece == "Foot" then "Foot" else nil
end

local function share(skin: Model, name: string, usual: number): number
	local own = skin:GetAttribute(name)
	return if typeof(own) == "number" and own > 0 and own < 1 then own else usual
end

-- A hidden part that carries one piece of a model. Turning its `joint` turns the piece around the root.
function LegSkin.carrier(block: BasePart, root: BasePart, name: string, joint: string): BasePart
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

-- A model comes welded together as one. This takes it apart, so every piece can be held by its own part.
function LegSkin.loosen(skin: Model)
	for _, item in skin:GetDescendants() do
		if item:IsA("JointInstance") or item:IsA("WeldConstraint") then
			item:Destroy()
		end
	end
end

-- Not a WeldConstraint, so a piece that was taken off a distant mech comes back in the right place.
function LegSkin.hold(base: BasePart, pieces: { BasePart })
	for _, piece in pieces do
		local weld = Instance.new("Weld")
		weld.Name = "Hold"
		weld.Part0 = base
		weld.Part1 = piece
		weld.C0 = base.CFrame:ToObjectSpace(piece.CFrame)
		weld.Parent = piece
	end
end

-- `root` is the part of the model that is joined to the block. Call this before the block goes into the world.
-- Walk bends the leg by turning the `SkinJoint`, `Knee` and `Ankle` joints of the block. The block's `Knee`
-- and `Ankle` attributes say how high above its middle the cuts are, in studs. `job` is the leg's type. One with a
-- shape in `SHAPES` is cut at the joints of that shape instead.
function LegSkin.split(block: BasePart, skin: Model, root: BasePart, job: string)
	local shape: Shape? = LegSkin.SHAPES[job]
	local height = block.Size.Y
	local knee = (share(skin, "Knee", KNEE) - 0.5) * height
	local ankle = math.min((share(skin, "Ankle", ANKLE) - 0.5) * height, knee)
	if shape then
		knee = shape.knee.y
		ankle = if shape.ankle then shape.ankle.y else ankle
	end
	local named = false
	for _, item in skin:GetDescendants() do
		named = named or (item:IsA("BasePart") and LegSkin.pieceOf(item.Name) ~= nil)
	end
	-- A part without its own model wears another one's and bends at that one's joints. The full model of a part has the
	-- same joints as its plain one.
	local whose = skin:GetAttribute("Model")
	local joints = JOINTS[(string.gsub(if typeof(whose) == "string" then whose else block.Name, "Full$", ""))]
	if not shape and named and joints then
		knee, ankle = joints.knee, joints.ankle
	end
	local thigh: { BasePart }, shin: { BasePart }, foot: { BasePart } = {}, {}, {}
	for _, item in skin:GetDescendants() do
		if item:IsA("BasePart") and item ~= root then
			local at = root.CFrame:PointToObjectSpace(item.Position)
			if shape then
				local piece = LegSkin.pieceOf(item.Name) or LegSkin.pieceAt(shape, at.X, at.Y, at.Z)
				table.insert(if piece == "Foot" then foot elseif piece == "Shin" then shin else thigh, item)
			else
				local piece = LegSkin.pieceOf(item.Name)
					or (if at.Y < ankle then "Foot" elseif at.Y < knee then "Shin" else "Thigh")
				table.insert(if piece == "Foot" then foot elseif piece == "Shin" then shin else thigh, item)
			end
		end
	end
	-- A model in one piece can't bend, so Walk moves it whole.
	if #thigh == 0 or #shin == 0 then
		return
	end
	LegSkin.loosen(skin)
	local wheels = 0
	local function hold(base: BasePart, pieces: { BasePart })
		LegSkin.hold(base, pieces)
		for _, piece in pieces do
			-- A wheel in the foot of a skating leg. Walk rolls it around its own left to right line.
			local weld = piece:FindFirstChild("Hold")
			if piece:GetAttribute("Roller") == true and weld and weld:IsA("Weld") then
				wheels += 1
				weld:SetAttribute("Rest", weld.C0)
				local link = Instance.new("ObjectValue")
				link.Name = `Roller{wheels}`
				link.Value = weld
				link.Parent = block
			end
		end
	end
	hold(root, thigh)
	hold(LegSkin.carrier(block, root, "Shin", "Knee"), shin)
	block:SetAttribute("Knee", knee)
	if #foot > 0 then
		hold(LegSkin.carrier(block, root, "Foot", "Ankle"), foot)
		block:SetAttribute("Ankle", ankle)
	end
end

return LegSkin
