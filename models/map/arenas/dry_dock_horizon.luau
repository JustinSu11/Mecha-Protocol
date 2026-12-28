-- Dry Dock's own pass over the mesas that wrecks.luau stands around the stadium. Run it after wrecks.landmarks:
--
--   require(folder.dry_dock_horizon)(arena, meshes.HorizonTalus)
--
-- The plain out there has the color of the haze, so it reads as air. The low ridges between the mesas lie on it up to their
-- upper layers only, and what showed of them hung in the sky next to the mesas. They go. Each mesa gets a wide foot of fallen
-- rock from the plain up past its own base, so it stands on something.
local LARGEST = 2048
-- How far under the middle of the arena wrecks.luau starts the plain (PLAIN_LOW) and the mesas (MESA_LOW).
local PLAIN_LOW, MESA_LOW = 700, 225
-- How far the talus reaches up over the base of a mesa.
local OVER = 190

return function(arena: Model, talus: MeshPart): string
	local middle = arena:GetAttribute("Middle") :: Vector3
	local ring = (arena :: any).Landmarks.Horizon
	local gone, stood = 0, 0
	for index, rock in ring:GetChildren() do
		if not rock:IsA("Model") then
			continue
		end
		local low = middle.Y - rock:GetPivot().Position.Y
		local main = rock:GetChildren()[1] :: MeshPart
		if math.abs(low - PLAIN_LOW) < 1 and string.find(main.Name, "^Wall") then
			rock:Destroy()
			gone += 1
		elseif math.abs(low - MESA_LOW) < 1 then
			local box, size = rock:GetBoundingBox()
			local wide = math.max(size.X, size.Z)
			local pick = Random.new(index)
			local turn = pick:NextNumber(0, 2 * math.pi)
			local bottom = middle.Y - PLAIN_LOW - 20
			-- One cone under all of it, and two lower ones to its sides as they are seen from the arena, so the foot is far
			-- wider than the mesa and no two have the same outline. A part is at most LARGEST wide.
			local along = Vector3.new(middle.Z - box.Position.Z, 0, box.Position.X - middle.X).Unit
			for number, share in { { 1.45, 0, 1 }, { 1.15, 0.62, 0.66 }, { 1.0, -0.66, 0.54 } } do
				local across = math.min(wide * share[1], LARGEST)
				local high = (PLAIN_LOW - MESA_LOW + OVER) * share[3] * pick:NextNumber(0.9, 1.1)
				local aside = along * wide * share[2] * pick:NextNumber(0.85, 1.15)
				local part = talus:Clone()
				part.Name = "Talus"
				part.Anchored = true
				part.CanCollide, part.CanQuery, part.CanTouch, part.CastShadow = false, false, false, false
				part.Size = Vector3.new(across, high, across)
				part.CFrame = CFrame.new(box.Position.X + aside.X, bottom + high / 2, box.Position.Z + aside.Z)
					* CFrame.Angles(0, turn * number, 0)
				part.Material = Enum.Material.Rock
				part.MaterialVariant = ""
				part.Color = main.Color:Lerp(Color3.new(), 0.04 + 0.08 * number)
				part.Parent = rock
			end
			stood += 1
		end
	end
	return `{gone} low ridges are gone, {stood} mesas stand on talus`
end
