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
local function take(hangarMiddle): (any, { any })
	local yard = group("Model", "SoloYard")
	if hangarMiddle then
		yard:SetAttribute("HangarMiddle", hangarMiddle)
	end
	local points, shafts =
		group("Folder", "SpawnPoints", yard), group("Folder", "Shafts", group("Folder", "Arena", yard))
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

-- The ground of the earlier map is made of parts. It isn't cut open where a lift comes up, and has openings where they stood.
yard, lifts = take(nil)
for _, lift in lifts do
	assert(lift.model:FindFirstChild("Shade"), "The ground shows through an open lid")
end
assert(#yard.Foundations:GetChildren() == 2, "An opening in the ground stays open")
print("ok: nothing covers a shaft in the arena of a hangar with a yard, and the earlier map keeps its covers")
