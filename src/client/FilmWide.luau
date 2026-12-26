--!strict
-- Roblox lights a mesh in another way once the camera is farther from it than about 1.08 times the diagonal of its box: the sun
-- then falls on all its sides. So a gate or a piece of the ground jumped from dark to bright in one frame while the film's camera
-- moved (tried out in Studio on 2026-12-26). In a film those pieces are copies of the same shape with two tiny specks far outside,
-- which make their box so large that the camera never gets that far away.
local FilmKit = require(script.Parent:WaitForChild("FilmKit"))
local KingpinShots = require(script.Parent:WaitForChild("KingpinShots"))

local FilmWide = {}

-- Pieces farther than this from where the crate lands stay as they are, in studs.
local REACH = 2400
-- How large the digits over the gates are.
local DIGIT = Vector3.new(49.2, 73.8, 0.05)

type Swap = { part: BasePart, copy: BasePart, was: number }
export type Wide = {
	-- Call it when a shot starts: it swaps the pieces that matter there.
	enter: (shot: KingpinShots.Shot) -> (),
	-- How bright the lamps on the pieces around the crate shine, from 0 to 1.
	dim: (share: number) -> (),
}

-- The digit over a gate as one of those that are painted in the bays, whose light never changes: its box is small.
local function digit(look: Instance, part: BasePart): BasePart?
	local own = look:FindFirstChild((string.gsub(part.Name, "YardFar", "Mark")))
	if not own or not own:IsA("MeshPart") then
		return nil
	end
	local copy = own:Clone()
	copy.Size = DIGIT
	copy.CFrame = part.CFrame * CFrame.Angles(0, math.pi, 0)
	return copy
end

local function wide(kit: FilmKit.Kit, part: BasePart): BasePart
	local copy = kit.mesh(`{part.Name}Wide`)
	copy.Color, copy.Material, copy.CastShadow = part.Color, part.Material, part.CastShadow
	copy.CFrame = part.CFrame
	for _, item in part:GetChildren() do
		if item:IsA("SurfaceAppearance") then
			item:Clone().Parent = copy
		end
	end
	return copy
end

-- `place` is where the crate lands.
function FilmWide.new(stage: FilmKit.Stage, place: CFrame): Wide
	local yard = workspace:FindFirstChild("SoloYard")
	local ring = yard and yard:FindFirstChild("HangarRing")
	local look = ring and ring:FindFirstChild("YardLook")
	local sets: { [string]: { group: Folder, swaps: { Swap } } } = {}
	local shining: { { skin: SurfaceAppearance, own: number } } = {}
	for name, pieces in KingpinShots.WIDE do
		local group, swaps = FilmKit.group(stage, `Wide-{name}`), {}
		for _, part in if look then look:GetChildren() else {} do
			if part:IsA("BasePart") and (part.Position - place.Position).Magnitude < REACH then
				local isDigit = name == "out" and string.match(part.Name, "^YardFar%d$") ~= nil
				local copy = if isDigit and look
					then digit(look, part)
					elseif table.find(pieces, part.Name) then wide(stage.kit, part)
					else nil
				if copy then
					copy.Anchored, copy.CanCollide, copy.CanQuery, copy.CanTouch = true, false, false, false
					copy.Parent = group
					table.insert(swaps, { part = part, copy = copy, was = part.LocalTransparencyModifier })
					local skin = copy:FindFirstChildOfClass("SurfaceAppearance")
					if skin and name == "yard" then
						table.insert(shining, { skin = skin, own = skin.EmissiveStrength })
					end
				end
			end
		end
		sets[name] = { group = group, swaps = swaps }
	end

	local now: string? = nil
	local function to(name: string?)
		if name == now then
			return
		end
		for key, set in sets do
			if key == now or key == name then
				FilmKit.show(stage, set.group, key == name)
				for _, swap in set.swaps do
					swap.part.LocalTransparencyModifier = if key == name then 1 else swap.was
				end
			end
		end
		now = name
	end
	table.insert(stage.undo, function()
		to(nil)
	end)
	local bright = 1
	return {
		enter = function(shot)
			-- The gun hides the yard, so that is when the pieces for the last shot come.
			to(if shot.place == "sky" or shot.place == "yard" then "yard" else "out")
		end,
		dim = function(share)
			if share ~= bright then
				bright = share
				for _, one in shining do
					one.skin.EmissiveStrength = one.own * share
				end
			end
		end,
	}
end

return FilmWide
