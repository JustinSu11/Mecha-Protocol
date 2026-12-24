--!strict
-- Takes away the roof over a mech that is so tall that its camera doesn't fit between the two, such as one of 330 studs in its
-- hangar bay. Only the player who looks at that mech stops seeing the roof.
local CollectionService = game:GetService("CollectionService")

local Overhead = {}

-- Everything that hangs over a hangar bay carries this tag: the roof, its beams and lamps, and the door while it is up.
local TAG = "Overhead"
-- How far around the mech the roof goes, in studs. The next bay is about 800 away.
local AROUND = 1500
-- Everything in a hangar bay that is this high above the floor is over every mech. The door comes lower when it closes, and
-- then it is a wall again.
local HIGH = 332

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

-- `middle` is where the mech is, `floor` the height of its feet and `eye` how high its camera wants to be.
function Overhead.update(middle: Vector3, floor: number, eye: number)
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
	-- In the arena, next to the hangar, there is no roof over the mech.
	if eye > lowest and workspace:Raycast(middle, Vector3.yAxis * AROUND, params) then
		set(over)
	else
		Overhead.clear()
	end
end

return Overhead
