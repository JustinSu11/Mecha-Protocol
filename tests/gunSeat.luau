-- A gun sits on the block it is mounted on without air under it, on every side of a mech, in a fight and in the builder.
-- Most models of shotguns, railguns and splash launchers are slimmer than their block, and they roll to stand upright.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")
local MechLayout = require("../src/shared/MechLayout")
local Parts = require("../src/shared/Parts")

local CFrame, Instance, Vector3 = roblox.CFrame, roblox.Instance, roblox.Vector3
roblox.implementMethod("Model", "PivotTo", function(model, to)
	local from = model.PrimaryPart.CFrame
	for _, item in model:GetDescendants() do
		if item:IsA("BasePart") then
			item.CFrame = to * from:ToObjectSpace(item.CFrame)
		end
	end
end)

local models = Instance.new("Folder")
local isPlayer = false
local loaded: { [string]: any } = {}
local function load(path: string): any
	if loaded[path] == nil then
		local environment = {
			game = {
				GetService = function()
					return {
						FindFirstChild = function()
							return models
						end,
						IsClient = function()
							return isPlayer
						end,
					}
				end,
			},
			require = function(module: string)
				return load(`src/shared/{string.sub(module, 3)}`)
			end,
		}
		for _, name in { "CFrame", "Vector3", "Color3", "Enum", "Instance" } do
			environment[name] = roblox[name]
		end
		loaded[path] = luau.load(fs.readFile(`{path}.luau`), {
			debugName = path,
			environment = setmetatable(environment, { __index = getfenv() }),
		})()
	end
	return loaded[path]
end
local PartBlock, Barrel = load("src/shared/PartBlock"), load("src/shared/Barrel")

local function put(model: any, name: string, size: any, at: any, clear: number)
	local part = Instance.new("Part")
	part.Name, part.Size, part.CFrame, part.Transparency = name, size, CFrame.new(at), clear
	part.Parent = model
	return part
end

-- A model that is held on both sides, as wide as its block. Upright, it leaves this much air under it and over it.
local function modelOf(name: string, id: string, under: number, over: number)
	local model, size = Instance.new("Model"), Parts.list[id].size
	model.Name = name
	-- Invisible things hold no gun. This one fills the whole block.
	model.PrimaryPart = put(model, "Root", Vector3.new(size[1], size[1], size[3]), Vector3.zero, 1)
	put(model, "Bearing", Vector3.new(size[1], 2, 4), Vector3.zero, 0)
	local high = size[1] - under - over
	put(model, "Body", Vector3.new(size[1] - 4, high, size[3] - 4), Vector3.new(0, (under - over) / 2, 0), 0)
	local muzzle = Instance.new("Attachment")
	muzzle.Name, muzzle.Position, muzzle.Parent = "Muzzle", Vector3.new(0, 1, -size[3] / 2), model.PrimaryPart
	model.Parent = models
end

-- How far the visible model is from the side of the big block in the middle that the gun is on. Less than 0 is inside.
local HALF = Parts.list.JunkFrame.size[1] / 2
local function airOf(block: any, out: any): number
	local closest = math.huge
	for _, item in block.Skin:GetDescendants() do
		if item:IsA("BasePart") and item.Transparency < 1 then
			local at, half = item.CFrame, item.Size / 2
			local reach = math.abs(at.RightVector:Dot(out)) * half.X
				+ math.abs(at.UpVector:Dot(out)) * half.Y
				+ math.abs(at.LookVector:Dot(out)) * half.Z
			closest = math.min(closest, at.Position:Dot(out) - reach - HALF)
		end
	end
	return closest
end

-- The air was measured in Studio on 2026-12-24, on the roof and hanging under a block.
local seen = 0
for id, air in
	{
		SiegeScattergun2 = { 2.7, 1.15 },
		RiotScattergun2 = { 2.56, 1.04 },
		JunkScattergun3 = { 2.13, 1 },
		RiotLauncher3 = { 1.96, 0.06 },
		JunkLauncher2 = { 0, 1.61 },
		SalvageRailgun2 = { 0.1, 0.1 },
	}
do
	modelOf(id, id, air[1], air[2])
	-- The full model of a showpiece, which the builder shows, isn't exactly as big.
	modelOf(`{id}Full`, id, air[1] + 0.3, air[2] + 0.2)
	for snap = 1, 6 do
		for turn = 0, 3 do
			local spot =
				MechLayout.place({ { id = "JunkFrame" }, { id = id, parent = 1, snap = snap, turn = turn } })[2]
			local frame, where = PartBlock.frame(spot), `{id} on snap {snap}, turned {turn} times`
			-- It is mounted by its left side.
			local out = frame.RightVector
			isPlayer = false
			local block = PartBlock.create(id, 2, frame)
			local left = airOf(block, out)
			assert(math.abs(left) < 0.01, `{where}: {left} studs of air`)
			assert(block.CFrame == frame, `{where}: the block that gets hit moved`)
			local joint = block.SkinJoint
			assert(
				(block.CFrame * joint.C0).Position:FuzzyEq(block.Skin.PrimaryPart.CFrame.Position, 1e-3),
				`{where}: the joint pulls the model off its place`
			)

			-- The builder shows the full model in the very same spot, so nothing jumps between the two.
			isPlayer = true
			local shown = PartBlock.create(id, 2, frame)
			assert(shown.Skin:GetAttribute("Model") == `{id}Full`, `{where}: the builder doesn't show the full model`)
			assert(
				shown.SkinJoint.C0.Position:FuzzyEq(joint.C0.Position, 1e-3),
				`{where}: the builder shows it elsewhere`
			)

			-- While it aims, it stays on its mount, and the line of a shot starts at the muzzle that players see. That is
			-- as far from where the server starts the shot as the model moved, and no further.
			local moved = joint.C0.Position.Magnitude
			for _, side in { Vector3.zero, out * 0.4, frame.UpVector * 0.9, frame.UpVector * -0.9 } do
				local target = frame.Position + (frame.LookVector + side).Unit * 400
				joint.C0 = Barrel.pose(block, target, 1)
				assert(math.abs(joint.C0.Position.Magnitude - moved) < 1e-3, `{where}: it leaves its mount to aim`)
				local tip = Barrel.tip(block, target, frame.Position, 1)
				assert(tip:FuzzyEq(Barrel.live(block), 1e-3), `{where}: shots start beside the barrel`)
				local aimed = frame.Position + (target - frame.Position).Unit * block.Size.Z / 2
				-- The mark in these models is one stud over the middle.
				assert((tip - aimed).Magnitude <= moved + 1.001, `{where}: the shot starts too far from the barrel`)
			end
			seen += 1
		end
	end
end
assert(seen == 6 * 6 * 4, "Not every side was looked at")

-- A gun without a model is a plain block, and one that borrows a model is measured by that one.
isPlayer = false
local roof = CFrame.new(0, 0, 0) * CFrame.Angles(0, 0, math.rad(90))
local wide = Parts.list.GodScattergun.size[1]
modelOf("JunkScattergun", "JunkScattergun", 1.41, 1.02)
local borrowed = PartBlock.create("GodScattergun", 1, roof)
assert(borrowed.Skin:GetAttribute("Model") == "JunkScattergun", "It doesn't borrow the Junk model")
assert(math.abs(borrowed.SkinJoint.C0.Position.Magnitude - 1.41 - (wide - 12) / 2) < 0.01, "A borrowed model floats")
models:ClearAllChildren()
local plain = PartBlock.create("GodScattergun", 1, roof)
assert(plain.Transparency == 0 and not plain:FindFirstChild("SkinJoint"), "A gun without a model isn't a plain block")
print("ok: guns touch what they sit on")
