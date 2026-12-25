--!nocheck
-- What the lifts leave on the map, and what players see when a lid slides away. In the hangar with a yard, the pilot of a mech of
-- 330 studs looks at the lift from above the ground: the camera is up to 944 studs behind the mech, and the shaft is 352 deep. So
-- nothing may cover the shaft there, or the pilot sees a black square until the mech is through it (Studio, 2026-12-24).
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")
local CFrame, Enum, Instance, Vector3 = roblox.CFrame, roblox.Enum, roblox.Instance, roblox.Vector3

-- Lune's models don't have it. The shafts here are even, so their middle is the average of their walls.
roblox.implementMethod("Model", "GetBoundingBox", function(model)
	local walls, middle = model:GetChildren(), Vector3.zero
	for _, wall in walls do
		middle += wall.CFrame.Position / #walls
	end
	return CFrame.new(middle)
end)

local function part(name: string, size, at, parent)
	local made = Instance.new("Part")
	made.Name, made.Size, made.CFrame, made.Anchored, made.Parent = name, size, CFrame.new(at), true, parent
	return made
end
local function group(class: string, name: string, parent)
	local made = Instance.new(class)
	made.Name, made.Parent = name, parent
	return made
end

-- Takes two lifts off a map and returns its yard and them.
local function take(hangarMiddle, arenaMiddle): (any, { any })
	local yard = group("Model", "SoloYard")
	if hangarMiddle then
		yard:SetAttribute("HangarMiddle", hangarMiddle)
	end
	local arena = group("Folder", "Arena", yard)
	if arenaMiddle then
		arena:SetAttribute("Middle", arenaMiddle)
	end
	local points, shafts = group("Folder", "SpawnPoints", yard), group("Folder", "Shafts", arena)
	group("Folder", "Foundations", yard)
	for index = 1, 2 do
		local at = Vector3.new(index * 900, 0, 0)
		local lift = group("Model", `Lift{index}`, points)
		part("Platform", Vector3.new(360, 6, 360), at - Vector3.new(0, 3, 0), lift)
		part("Hatch", Vector3.new(360, 4, 360), at - Vector3.new(0, 2, 0), lift)
		local shaft = group("Model", "Shaft", shafts)
		part("Wall", Vector3.new(6, 352, 360), at + Vector3.new(183, -176, 0), shaft)
		part("Wall", Vector3.new(6, 352, 360), at + Vector3.new(-183, -176, 0), shaft)
	end
	-- Lune's parts have no Position.
	local source = string.gsub(fs.readFile("src/server/Lifts.luau"), "platform%.Position", "platform.CFrame.Position")
	local Lifts = luau.load(source, {
		environment = {
			CFrame = CFrame,
			Color3 = roblox.Color3,
			Enum = setmetatable({ RaycastFilterType = { Include = "Include" } }, { __index = Enum }),
			Instance = Instance,
			RaycastParams = {
				new = function()
					return {}
				end,
			},
			typeof = roblox.typeof or typeof,
			Vector3 = Vector3,
			workspace = {
				Raycast = function() end,
			},
		},
	})()
	return yard, Lifts.take(yard)
end

local yard, lifts = take(Vector3.new(0, 0, 0))
assert(#lifts == 2 and #yard.SpawnPoints:GetChildren() == 0, "The lifts are still on the map")
for _, lift in lifts do
	assert(not lift.model:FindFirstChild("Shade"), "A black sheet covers the shaft, so the mech under it can't be seen")
	assert(lift.model:FindFirstChild("Shaft"), "The lift lost its shaft")
end
assert(
	#yard.Foundations:GetChildren() == 0,
	"Covers lie on the ground where the lifts stood, though it has no openings"
)

-- An arena that stands beside the hangar is all terrain too, also before the hangar gets its yard. The covers lay 0.05 studs under
-- its ground and showed as white patches in every lift (Studio, 2026-12-25).
yard = take(nil, Vector3.new(16200, 0, 0))
assert(#yard.Foundations:GetChildren() == 0, "White covers lie in the ground of the new arena")

-- The ground of the earlier map has openings where the lifts stood. Nothing covers a shaft there either, since 2026-12-24.
yard, lifts = take(nil)
for _, lift in lifts do
	assert(not lift.model:FindFirstChild("Shade"), "A black sheet covers a shaft on the earlier map")
end
assert(#yard.Foundations:GetChildren() == 2, "An opening in the ground stays open")
print("ok: nothing covers a shaft, and the openings of the earlier map get closed")
