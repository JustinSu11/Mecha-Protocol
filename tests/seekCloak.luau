--!strict
-- A seeker or a missile turns onto a mech near its aim, also onto one with a gap in its middle.
-- A cloaked mech isn't given away: a seeker or a missile doesn't turn onto it, and a missile doesn't lock on to it and
-- follow it. A shot aimed straight at it still hits. The server's real firing code runs on mechs that are plain boxes.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")
local CFrame, Vector3 = roblox.CFrame, roblox.Vector3
local function nothing() end

local solids: { any } = {}
local enemy: any = nil
local hits = 0
local now = 100

local function mech(boxes: { { any } }, at: any): any
	local attributes: { [string]: any } = { Armed = true }
	local made: any = { Destroying = { Once = nothing } }
	function made.GetAttribute(_, key: string): any
		return attributes[key]
	end
	function made.SetAttribute(_, key: string, value: any)
		attributes[key] = value
	end
	function made.IsA(_, class: string): boolean
		return class == "Model"
	end
	local blocks = {}
	for index, entry in boxes do
		local block: any = { Name = entry[1], Parent = made, Size = entry[3], Position = at + entry[2] }
		block.CFrame = CFrame.new(block.Position)
		local own: { [string]: any } = { Index = index, Reach = 180 }
		function block.GetAttribute(_, key: string): any
			return own[key]
		end
		function block.SetAttribute(_, key: string, value: any)
			own[key] = value
		end
		function block.IsA(_, class: string): boolean
			return class == "BasePart"
		end
		table.insert(blocks, block)
		table.insert(solids, block)
	end
	function made.GetChildren()
		return blocks
	end
	function made.GetBoundingBox()
		return CFrame.new(at), Vector3.new(40, 40, 40)
	end
	return made
end

-- Where a line enters a box, as a share of the line, or nothing.
local function enters(solid: any, from: any, ray: any): number?
	local start = from - solid.Position
	local first, last = 0, 1
	for _, axis in { "X", "Y", "Z" } do
		local half = solid.Size[axis] / 2
		if math.abs(ray[axis]) < 1e-6 then
			if math.abs(start[axis]) > half then
				return nil
			end
			continue
		end
		local one, other = (-half - start[axis]) / ray[axis], (half - start[axis]) / ray[axis]
		first, last = math.max(first, math.min(one, other)), math.min(last, math.max(one, other))
	end
	return if first <= last then first else nil
end

local environment: { [string]: any } = {
	Vector3 = Vector3,
	CFrame = CFrame,
	workspace = {
		Raycast = function(_, from: any, ray: any, params: any): any
			local best, hit = math.huge, nil
			for _, solid in solids do
				local left = table.find(params.FilterDescendantsInstances, solid.Parent)
				local share = if left then nil else enters(solid, from, ray)
				if share and share < best then
					best, hit = share, solid
				end
			end
			return if hit
				then { Instance = hit, Position = from + ray * best, Distance = ray.Magnitude * best }
				else nil
		end,
		GetServerTimeNow = function()
			return now
		end,
	},
	RaycastParams = {
		new = function()
			return {}
		end,
	},
	Random = {
		new = function()
			return {
				NextNumber = function()
					return 0
				end,
			}
		end,
	},
	Enum = { RaycastFilterType = { Exclude = 1 } },
	os = {
		clock = function()
			return now
		end,
	},
	task = { spawn = nothing, delay = nothing },
	script = { Parent = { MechHealth = "MechHealth", Practice = "Practice" } },
	game = {
		GetService = function()
			return {
				Shared = setmetatable({}, {
					__index = function(_, name: string)
						return `./{name}`
					end,
				}),
			}
		end,
	},
}
local loaded: { [string]: any } = {
	MechHealth = {
		hasPassive = function()
			return false
		end,
		enemiesOf = function()
			return { enemy }
		end,
		hit = function(block: any)
			hits += if block.Parent == enemy then 1 else 0
			return 1, 0
		end,
	},
	Practice = {
		limit = function(_, _, path: any): any
			return path
		end,
	},
}
function environment.require(name: string): any
	if not loaded[name] then
		local path = `src/shared/{string.sub(name, 3)}.luau`
		loaded[name] = luau.load(fs.readFile(path), { environment = environment })()
	end
	return loaded[name]
end
local Weapons = luau.load(fs.readFile("src/server/Weapons.luau"), { environment = environment })()

-- Fires one gun along -Z at an enemy `off` degrees beside the aim, 500 studs away. Returns whether the shot hit it, and
-- whether it chases it. The enemy is one block, or the listed ones. `cover` puts a wall in front of it.
local function fire(id: string, off: number, cloaked: boolean, build: { { any } }?, cover: boolean?): (boolean, boolean)
	solids = {}
	local shooter = mech({ { id, Vector3.zero, Vector3.new(4, 4, 8) } }, Vector3.zero)
	local angle = math.rad(off)
	enemy = mech(
		build or { { "JunkFrame", Vector3.zero, Vector3.new(20, 20, 20) } },
		Vector3.new(math.sin(angle), 0, -math.cos(angle)) * 500
	)
	enemy:SetAttribute("Cloaked", if cloaked then true else nil)
	if cover then
		local wall = mech({ { "Wall", Vector3.new(0, 0, -250), Vector3.new(200, 200, 10) } }, Vector3.zero)
		wall.GetChildren()[1]:SetAttribute("Index", nil)
	end
	local target = Vector3.new(0, 0, -1000)
	now += 10
	hits = 0
	local shots = Weapons.fire(shooter, target, 1)
	-- A missile locks for 2.5 seconds before it leaves.
	if #shots == 0 then
		for _ = 1, 30 do
			now += 0.1
			shots = Weapons.fire(shooter, target, 1)
			if #shots > 0 then
				break
			end
		end
	end
	assert(#shots == 1, `{id} didn't fire`)
	return hits > 0, shots[1].chases ~= nil
end

local hit = fire("JunkSeeker", 5, false)
assert(hit, "A seeker turns onto a mech 5 degrees off its aim")
hit = fire("JunkSeeker", 5, true)
assert(not hit, "A seeker turned onto a cloaked mech and gave it away")

local _, chases = fire("JunkMissile", 8, false)
assert(chases, "A missile turns onto a mech 8 degrees off its aim")
_, chases = fire("JunkMissile", 8, true)
assert(not chases, "A missile turned onto a cloaked mech and gave it away")
_, chases = fire("JunkMissile", 0, true)
assert(not chases, "A missile locked on to a cloaked mech, so it would follow it")

hit = fire("JunkSeeker", 0, true)
assert(hit, "A shot aimed straight at a cloaked mech still hits it")

-- A mech with a gap in the middle of its outline, such as between two legs, is a target like any other.
local legs = {
	{ "JunkFrame", Vector3.new(0, 30, 0), Vector3.new(40, 10, 10) },
	{ "JunkLeg", Vector3.new(-15, -5, 0), Vector3.new(10, 60, 10) },
	{ "JunkLeg", Vector3.new(15, -5, 0), Vector3.new(10, 60, 10) },
}
for _, id in { "JunkSeeker", "JunkMissile" } do
	for _, off in { -5, 5 } do
		hit, chases = fire(id, off, false, legs)
		assert(hit or chases, `{id} doesn't turn onto a mech with a gap between its legs, {off} degrees off its aim`)
	end
end
hit = fire("JunkSeeker", 12, false, legs)
assert(not hit, "A seeker turned further than it can, because a mech has a gap")
hit = fire("JunkSeeker", 5, false, legs, true)
assert(not hit, "A seeker turned onto a mech behind cover")
print("ok: seekers and missiles find mechs with a gap in the middle, and don't give a cloaked one away")
