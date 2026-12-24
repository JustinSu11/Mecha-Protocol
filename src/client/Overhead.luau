--!strict
-- Takes away what is between a mech in its hangar bay and its pilot's camera: the roof over one that is so tall that the camera
-- doesn't fit below, such as one of 330 studs, and the back of its dock. Only the player who looks at that mech stops seeing
-- them.
local CollectionService = game:GetService("CollectionService")

local Overhead = {}

-- Everything that hangs over a hangar bay carries this tag: the roof, its beams and lamps, and the door while it is up.
local TAG = "Overhead"
-- What stands right behind a mech in its dock carries this one: the spine and the bay number.
local BEHIND = "BehindMech"
-- How far around the mech the roof goes, in studs. The next bay is about 800 away.
local AROUND = 1500
-- Everything in a hangar bay that is this high above the floor is over every mech. The door comes lower when it closes, and
-- then it is a wall again.
local HIGH = 332
-- The camera sees past the back of the dock from this many studs in front of it.
local CLOSE = 20

-- What is away now. The camera doesn't count it as a wall.
Overhead.away = {} :: { [BasePart]: boolean }

-- How high the lowest edge of a part is.
local function underside(part: BasePart): number
	local frame, size = part.CFrame, part.Size
	local half = math.abs(frame.RightVector.Y) * size.X
		+ math.abs(frame.UpVector.Y) * size.Y
		+ math.abs(frame.LookVector.Y) * size.Z
	return frame.Position.Y - half / 2
end

local function set(away: { [BasePart]: boolean })
	for part in Overhead.away do
		if not away[part] then
			part.LocalTransparencyModifier = 0
		end
	end
	for part in away do
		part.LocalTransparencyModifier = 1
	end
	Overhead.away = away
end

function Overhead.clear()
	if next(Overhead.away) then
		set({})
	end
end

-- `middle` is where the mech is, `floor` the height of its feet and `wide` how far it reaches to the side. `back` goes from its
-- middle to where its camera wants to be, and `eye` is how high that is.
function Overhead.update(middle: Vector3, floor: number, wide: number, back: Vector3, eye: number)
	local away: { [BasePart]: boolean } = {}
	local flat = Vector2.new(back.X, back.Z)
	for _, part in CollectionService:GetTagged(BEHIND) do
		if part:IsA("BasePart") and flat.Magnitude > 1 then
			local offset = part.Position - middle
			local at = Vector2.new(offset.X, offset.Z)
			local far, aside = at:Dot(flat.Unit), math.abs(at:Cross(flat.Unit))
			if far > 0 and far < flat.Magnitude + CLOSE and aside < wide + math.max(part.Size.X, part.Size.Z) / 2 then
				away[part] = true
			end
		end
	end
	local over: { [BasePart]: boolean } = {}
	local list: { Instance } = {}
	local lowest = math.huge
	for _, part in CollectionService:GetTagged(TAG) do
		if part:IsA("BasePart") then
			local offset, low = part.Position - middle, underside(part)
			if low > floor + HIGH and Vector2.new(offset.X, offset.Z).Magnitude < AROUND then
				over[part] = true
				table.insert(list, part)
				lowest = math.min(lowest, low)
			end
		end
	end
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Include
	params.FilterDescendantsInstances = list
	-- Out in the yard there is no roof over the mech. Right in front of its gate, the camera is still inside behind it.
	local toCamera = Vector3.new(back.X, eye - middle.Y, back.Z)
	if
		eye > lowest
		and (workspace:Raycast(middle, Vector3.yAxis * AROUND, params) or workspace:Raycast(middle, toCamera, params))
	then
		for part in over do
			away[part] = true
		end
	end
	set(away)
end

return Overhead
