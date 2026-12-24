--!strict
-- Whether a mech is off the ground, and what that does to a railgun: in the air its shots stray, as in Robocraft, so a
-- flyer can't snipe from far away with nobody able to answer. The server asks to fire, and the crosshair to show it.
-- The numbers are Claude's choice, to tune in playtests.
local Flak = require("./Flak")
local Parts = require("./Parts")

local Airborne = {}

-- The kind of gun that is inaccurate in the air.
Airborne.JOB = "Railgun"
-- In degrees off the aim, the most a shot strays.
Airborne.DEGREES = 3

-- Whether nothing is close under a mech: it flies, or it is high up in a jump. Only the blocks of its parts count,
-- because every device has those where the server has them. Models and effects differ from one device to the next.
function Airborne.is(mech: Model): boolean
	local low, high = Vector3.one * math.huge, Vector3.one * -math.huge
	for _, block in mech:GetChildren() do
		if block:IsA("BasePart") and Parts.list[block.Name] then
			-- How far the block reaches from its middle along the world's axes, however it is turned.
			local frame, half = block.CFrame, block.Size / 2
			local reach = frame.RightVector:Abs() * half.X
				+ frame.UpVector:Abs() * half.Y
				+ frame.LookVector:Abs() * half.Z
			low = low:Min(frame.Position - reach)
			high = high:Max(frame.Position + reach)
		end
	end
	local middle = (low + high) / 2
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.FilterDescendantsInstances = { mech }
	local down = Vector3.yAxis * -(middle.Y - low.Y + Flak.CLEARANCE)
	return workspace:Raycast(middle, down, params) == nil
end

return Airborne
