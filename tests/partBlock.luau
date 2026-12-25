-- The solid blocks that a mech is made of, with a stand-in for the game's services and for a few models.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")

local models: any = nil
local storage = {
	FindFirstChild = function()
		return models
	end,
	IsClient = function()
		return false
	end,
}
local modules: { [string]: any } = {}
local function loaded(name: string)
	return luau.load(fs.readFile(`src/shared/{name}.luau`), {
		environment = {
			game = {
				GetService = function()
					return storage
				end,
			},
			-- Only `ArmSkin`, `Barrel` and `Upright` need the stand-ins too. The rest loads as it is.
			require = function(path: string)
				return modules[path] or (require)(string.gsub(path, "^%./", "../src/shared/"))
			end,
			Instance = roblox.Instance,
			Enum = roblox.Enum,
			CFrame = roblox.CFrame,
			Vector3 = roblox.Vector3,
			Color3 = roblox.Color3,
		},
	})()
end
modules["./ArmSkin"] = loaded("ArmSkin")
modules["./Barrel"] = loaded("Barrel")
modules["./Upright"] = loaded("Upright")
local PartBlock = loaded("PartBlock")

-- A wheel is round where it touches the ground, so its corners don't hold a leaning car upright. It rolls around its left
-- to right line, which is also the long way of Roblox's cylinder.
local Parts = require("../src/shared/Parts")
local wheels = 0
for id, job in Parts.jobs do
	if job == "Wheel" and Parts.list[id] then
		local block = PartBlock.create(id, 1, roblox.CFrame.new())
		assert(block.Shape == roblox.Enum.PartType.Cylinder, `{id} is a box`)
		assert(block.Size.Y == block.Size.Z, `{id} isn't as long as it is high`)
		wheels += 1
	end
end
assert(PartBlock.create("JunkTrack", 1, roblox.CFrame.new()).Shape == roblox.Enum.PartType.Block, "A track is a box")
assert(wheels > 0, "No wheel was checked")
print("ok: round wheel blocks")

-- A gun that would hang upside down on the left of a mech shows its mirror image there, which has `Left` after its name. Nothing
-- changes anywhere else, nor for a gun whose mirror image isn't in the game yet. Its block, which gets hit, never turns.
local CFrame, Instance = roblox.CFrame, roblox.Instance
roblox.implementMethod("Model", "PivotTo", function(model, at)
	model.PrimaryPart.CFrame = at
end)
models = Instance.new("Folder")
local function modeled(name: string)
	local model, root = Instance.new("Model"), Instance.new("Part")
	model.Name, root.Parent, model.PrimaryPart, model.Parent = name, model, root, models
end
for _, name in { "MilitaryCannon", "MilitaryCannonLeft", "SiegeFlak", "JunkCannonLeft", "GodCannon", "GodCannonLeft" } do
	modeled(name)
end
local ON_LEFT, ON_ROOF = CFrame.Angles(0, 0, math.pi), CFrame.Angles(0, 0, math.pi / 2)
for _, case in
	{
		{ "MilitaryCannon", ON_LEFT, "MilitaryCannonLeft", 1 },
		{ "MilitaryCannon", CFrame.new(), "MilitaryCannon", 1 },
		{ "MilitaryCannon", ON_ROOF, "MilitaryCannon", 0 },
		{ "SiegeFlak", ON_LEFT, "SiegeFlak", -1 },
		-- This one looks the same upside down.
		{ "GodCannon", ON_LEFT, "GodCannon", -1 },
	}
do
	local id, at, shown, up = table.unpack(case)
	local block = PartBlock.create(id, 1, at)
	local skin = block:FindFirstChild("Skin")
	assert(skin:GetAttribute("Model") == shown, `{id} shows {skin:GetAttribute("Model")}, not {shown}`)
	assert(math.abs(skin.PrimaryPart.CFrame.UpVector.Y - up) < 1e-3, `{shown} doesn't stand the right way up`)
	assert(math.abs(block.CFrame.UpVector.Y - at.UpVector.Y) < 1e-3, `The block of {id} turned`)
end
print("ok: guns on the left of a mech")

-- A wing on each side of a mech: both stand upright with their leading edges ahead (-Z). The left one is the mirror
-- image, `Left` after its name, so both have their roots at the body, and their effects are mirror images too.
local ShowpieceKit = require("../src/shared/ShowpieceKit")
local ShowpieceScenes = require("../src/shared/ShowpieceScenes")
local MechLayout = require("../src/shared/MechLayout")
models = Instance.new("Folder")
local grades = { "Junk", "Warlord", "Colossus", "Cataclysm", "Extinction", "God", "Forbidden" }
for _, grade in grades do
	modeled(`{grade}Wing`)
	modeled(`{grade}WingLeft`)
end
local vector = function(at: { number })
	return roblox.Vector3.new(at[1], at[2], at[3])
end
for _, grade in grades do
	local id = `{grade}Wing`
	local made = {}
	for side, case in { { x = 1, face = 4 }, { x = -1, face = 3 } } do
		local spot = MechLayout.gridSpot(id, { x = case.x, y = 0, z = 0 }, case.face)
		local block = PartBlock.create(id, side, PartBlock.frame(spot))
		local skin = block:FindFirstChild("Skin")
		local at = skin.PrimaryPart.CFrame
		assert(at.UpVector.Y > 0.999, `{id} {side} hangs upside down`)
		assert(at.LookVector.Z < -0.999, `{id} {side} flies backward`)
		made[side] = { at = at, name = skin:GetAttribute("Model") }
	end
	assert(made[1].name == id and made[2].name == `{id}Left`, `{id} shows {made[2].name} on the left`)
	local scene = ShowpieceScenes[id]
	assert((scene ~= nil) == (grade ~= "Junk"), `{id} has the wrong effect`)
	if not scene then
		continue
	end
	local left = ShowpieceKit.mirror(scene)
	local function isMirrored(one: { number }, other: { number }, what: string)
		local a, b = made[1].at * vector(one), made[2].at * vector(other)
		-- The body's middle is at x = 5.
		assert((a - roblox.Vector3.new(10 - b.X, b.Y, b.Z)).Magnitude < 1e-3, `{id}: {what} isn't mirrored`)
	end
	for i, look in scene.air do
		isMirrored(look.at, left.air[i].at, look.name)
		assert(look.to ~= "Left" and look.to ~= "Right", `{id}: {look.name} flies to one side`)
	end
	for i, look in scene.lamps do
		isMirrored(look.at, left.lamps[i].at, "a lamp")
	end
	for i, look in scene.bands or {} do
		isMirrored(look.from, (left.bands :: any)[i].from, look.name)
		isMirrored(look.to, (left.bands :: any)[i].to, look.name)
	end
	for name, bone in scene.bones do
		isMirrored(bone.at, left.bones[name].at, name)
	end
end
-- Without its mirror image, a wing on the left still stands upright with its front ahead.
models = Instance.new("Folder")
modeled("JunkWing")
local spot = MechLayout.gridSpot("JunkWing", { x = -1, y = 0, z = 0 }, 3)
local bare = PartBlock.create("JunkWing", 1, PartBlock.frame(spot)):FindFirstChild("Skin")
assert(bare:GetAttribute("Model") == "JunkWing")
assert(bare.PrimaryPart.CFrame.UpVector.Y > 0.999 and bare.PrimaryPart.CFrame.LookVector.Z < -0.999)
print("ok: wings stand upright and mirrored on both sides")
