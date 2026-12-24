--!strict
-- Finds the middle of the arena, which the yard holds as `Arena`. It can stand beside the hangar.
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

-- What places in the arena are measured from: the yard's rotation, at the arena's middle.
function Arenas.frame(yard: Model): CFrame
	return yard:GetPivot().Rotation + Arenas.middle(yard)
end

return Arenas
