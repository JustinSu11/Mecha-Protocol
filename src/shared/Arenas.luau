--!strict
-- Finds the arena that is being played. The yard holds it as `Arena`.
local Arenas = {}

-- A place without the `Middle` attribute has its arena around the yard's pivot.
function Arenas.middle(yard: Instance): Vector3
	local arena = yard:FindFirstChild("Arena")
	local middle = arena and arena:GetAttribute("Middle")
	if typeof(middle) == "Vector3" then
		return middle
	end
	assert(yard:IsA("PVInstance"), `{yard.Name} has no pivot`)
	return yard:GetPivot().Position
end

function Arenas.map(yard: Instance): string?
	local arena = yard:FindFirstChild("Arena")
	local map = arena and arena:GetAttribute("Map")
	return if type(map) == "string" then map else nil
end

-- What places in the arena are measured from: the yard's rotation, at the arena's middle.
function Arenas.frame(yard: Model): CFrame
	return yard:GetPivot().Rotation + Arenas.middle(yard)
end

return Arenas
