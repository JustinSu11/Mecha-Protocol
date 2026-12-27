--!strict
-- Lays a soft dark patch under every mech that is too far away for Roblox's own shadows, on the side away from the sun. Looks only, on
-- this player's device. How big and how dark it is stands in `Shared.FarShadow`.
local Lighting = game:GetService("Lighting")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local EachChild = require(script.Parent:WaitForChild("EachChild"))
local FarShadow = require(Shared:WaitForChild("FarShadow"))
local Footprint = require(Shared:WaitForChild("Footprint"))
local FxImages = require(Shared:WaitForChild("FxImages"))

local FarShadows = {}

-- Seconds between two looks, and how far a mech or the sun has to move before its patch is laid down again, in studs.
local TICK, MOVED = 0.1, 2
-- Black, a little blue, as shade under a blue sky is.
local SHADE = Color3.fromRGB(10, 12, 20)
-- How far the ground is looked for, and how far something can be that keeps the sun off a mech, such as a cliff or the hangar's roof.
local DOWN, UP = 1400, 900
-- Around the patch, the ground is looked for this far above and below its middle.
local BESIDE = 150

type Patch = { part: Part?, picture: Decal?, at: Vector3?, strength: number, above: number }
local patches: { [Instance]: Patch } = {}

local function hide(patch: Patch)
	if patch.part then
		patch.part:Destroy()
		patch.part, patch.picture, patch.at, patch.strength = nil, nil, nil, 0
	end
end

local function made(folder: Instance): (Part, Decal)
	local part = Instance.new("Part")
	part.Name = "FarShadow"
	part.Transparency = 1
	part.Anchored, part.CastShadow = true, false
	part.CanCollide, part.CanTouch, part.CanQuery = false, false, false
	local picture = Instance.new("Decal")
	-- `Footprint.frame` turns the back of a part up.
	picture.Face = Enum.NormalId.Back
	picture.Texture = FxImages.Ember
	picture.Color3 = SHADE
	picture.Transparency = 1
	picture.Parent = part
	part.Parent = folder
	return part, picture
end

-- The box around the mech with the parts it has left, and its middle in the world.
local function boxOf(mech: Instance, root: BasePart): (Vector3?, Vector3)
	local feetLow, feetHigh = mech:GetAttribute("FeetLow"), mech:GetAttribute("FeetHigh")
	local bodyLow, bodyHigh = mech:GetAttribute("BodyLow"), mech:GetAttribute("BodyHigh")
	if
		typeof(feetLow) ~= "Vector3"
		or typeof(feetHigh) ~= "Vector3"
		or typeof(bodyLow) ~= "Vector3"
		or typeof(bodyHigh) ~= "Vector3"
	then
		return nil, root.Position
	end
	local low, high = feetLow:Min(bodyLow), feetHigh:Max(bodyHigh)
	return high - low, root.CFrame * ((low + high) / 2)
end

-- Lays the patch down where the shadow of the mech's middle falls. False where there is nothing to lay it on, or no sun.
local function lay(patch: Patch, size: Vector3, middle: Vector3, params: RaycastParams, folder: Instance): boolean
	local sun = Lighting:GetSunDirection()
	local hit = workspace:Raycast(middle, -sun * DOWN, params)
	if sun.Y < 0.2 or not hit then
		return false
	end
	-- The sun shines through the forcefield (Dome.luau), but it stops rays.
	local roof = workspace:Raycast(middle, sun * UP, params)
	if roof and not roof.Instance:FindFirstAncestor("Dome") then
		return false
	end
	local along = Vector3.new(-sun.X, 0, -sun.Z)
	along = if along.Magnitude > 0.01 then along.Unit else Vector3.zAxis
	local wide, long = FarShadow.size(size, sun)
	local function ground(way: Vector3): Vector3?
		local under =
			workspace:Raycast(hit.Position + way + Vector3.yAxis * BESIDE, Vector3.yAxis * -2 * BESIDE, params)
		return if under then under.Position else nil
	end
	local far, aside = along * long * FarShadow.CORE / 2, along:Cross(Vector3.yAxis) * wide * FarShadow.CORE / 2
	local at, up = FarShadow.lie(hit.Position, hit.Normal, ground(far), ground(-far), ground(aside), ground(-aside))
	if not patch.part then
		patch.part, patch.picture = made(folder)
	end
	local part = assert(patch.part, "a shadow without its part")
	part.Size = Vector3.new(wide, long, 0.1)
	part.CFrame = Footprint.frame(at, up, along)
	patch.above = math.max((middle - hit.Position).Y - size.Y / 2, 0)
	return true
end

function FarShadows.start()
	local mechs = assert(workspace:WaitForChild("Mechs", math.huge))
	local folder = Instance.new("Folder")
	folder.Name = "FarShadows"
	folder.Parent = workspace
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.FilterDescendantsInstances = { mechs, folder }
	params.RespectCanCollide = true
	params.IgnoreWater = true
	EachChild.watch(mechs, function(mech)
		local patch: Patch = { part = nil, picture = nil, at = nil, strength = 0, above = 0 }
		patches[mech] = patch
		return function()
			patches[mech] = nil
			hide(patch)
		end
	end)
	while true do
		task.wait(TICK)
		local camera = workspace.CurrentCamera
		for mech, patch in patches do
			local root = if mech:IsA("Model") then mech.PrimaryPart else nil
			if not camera or not root or mech:GetAttribute("Cloaked") == true then
				hide(patch)
				continue
			end
			local distance = (root.Position - camera.CFrame.Position).Magnitude
			if FarShadow.strength(distance, 0) == 0 then
				hide(patch)
				continue
			end
			local size, middle = boxOf(mech, root)
			local last = patch.at
			if size and (not last or (middle - last).Magnitude > MOVED) then
				if not lay(patch, size, middle, params, folder) then
					hide(patch)
				end
				-- Also where none lies: the rays are only looked at again once the mech moved.
				patch.at = middle
			end
			local strength = FarShadow.strength(distance, patch.above)
			if patch.picture and strength ~= patch.strength then
				patch.strength = strength
				patch.picture.Transparency = 1 - FarShadow.DARK * strength
			end
		end
	end
end

return FarShadows
