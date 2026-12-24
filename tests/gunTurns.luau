-- Every gun aims all the way around ("How movement works" in docs/DESIGN.md). While the aim goes around, the model of a gun
-- turns along with it, however the gun is mounted. It never flips over from one moment to the next, and on the roof it
-- stays on its foot.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")
local MechLayout = require("../src/shared/MechLayout")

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
							return false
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

local function modelOf(name: string)
	local model, root, body = Instance.new("Model"), Instance.new("Part"), Instance.new("Part")
	model.Name, root.Name, root.Parent, body.Parent = name, "Root", model, model
	model.PrimaryPart = root
	model.Parent = models
end

-- Guns with a mirror image for the left of a mech, one that is held on both sides, and one that looks the same upside down.
local MIRRORED, ON_BOTH_SIDES, WITHOUT_TOP =
	{ "JunkCannon", "SiegeSeeker", "JunkRepairBeam" }, "JunkRailgun", "ForbiddenCannon"
local all = { ON_BOTH_SIDES, WITHOUT_TOP }
for _, id in MIRRORED do
	modelOf(`{id}Left`)
	table.insert(all, id)
end
for _, id in all do
	modelOf(id)
end

-- How many degrees are between two ways to be turned.
local function between(a: any, b: any): number
	local turn = a:ToObjectSpace(b)
	local size = (turn.RightVector.X + turn.UpVector.Y - turn.LookVector.Z - 1) / 2
	return math.deg(math.acos(math.clamp(size, -1, 1)))
end

-- A mech that turned around and leans on a hill. Its guns lean with it.
local mech = CFrame.new(300, 40, -80) * CFrame.Angles(0, 2, 0) * CFrame.Angles(0.4, 0, 0.3)
local looked = 0
for _, id in all do
	for snap = 1, 6 do
		for turn = 0, 3 do
			local spots = MechLayout.place({ { id = "JunkFrame" }, { id = id, parent = 1, snap = snap, turn = turn } })
			local frame = PartBlock.frame(spots[2])
			local block = PartBlock.create(id, 2, mech * frame, nil, nil, mech)
			local name = `{id} on snap {snap}, turned {turn} times,`
			-- How the model is turned on its mech while it aims `yaw` degrees to the right of ahead and `pitch` degrees up.
			local function drawn(yaw: number, pitch: number): any
				local way = (CFrame.Angles(0, -math.rad(yaw), 0) * CFrame.Angles(math.rad(pitch), 0, 0)).LookVector
				local shown = frame.Rotation * Barrel.facing(block, mech * (frame.Position + way * 700))
				assert(shown.LookVector:Dot(way) > 0.9999, `{name} doesn't point at {yaw}, {pitch}`)
				return shown
			end
			-- The aim goes around in steps of 2 degrees, so the model turns no further than that at once.
			for _, pitch in { -40, 0, 40 } do
				local last = drawn(-180, pitch)
				for yaw = -178, 180, 2 do
					local now = drawn(yaw, pitch)
					local step = between(last, now)
					assert(step < 2.5, `{name} jumps {step} degrees at {yaw} to the side and {pitch} up`)
					last = now
				end
			end
			for yaw = -180, 150, 30 do
				local last = drawn(yaw, -85)
				for pitch = -83, 85, 2 do
					local now = drawn(yaw, pitch)
					local step = between(last, now)
					assert(step < 2.5, `{name} jumps {step} degrees at {pitch} up and {yaw} to the side`)
					last = now
				end
				-- Its left side is its foot. The roof is under it there, and under a mech it hangs from it.
				local level = drawn(yaw, 0)
				local high = frame.Position.Y
				if math.abs(high) > 1 and id ~= ON_BOTH_SIDES then
					local foot = -level.RightVector.Y * math.sign(high)
					assert(foot < -0.99, `{name} left its foot while it aimed {yaw} to the side`)
				elseif id ~= WITHOUT_TOP then
					assert(level.UpVector.Y > 0.99, `{name} isn't upright while it aims {yaw} to the side`)
				end
			end
			-- With nothing to aim at, it rests the way it was put on.
			local rest = Barrel.facing(block, block.CFrame * Vector3.new(0, 0, -100))
			assert(between(rest, block.SkinJoint.C0) < 0.5, `{name} doesn't rest as it was built`)
			looked += 1
		end
	end
end
assert(looked == #all * 24, "Not every way to mount a gun was looked at")
print("ok: guns turn with the aim without flipping over")
