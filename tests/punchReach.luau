-- Throws punches with the server's real code at mechs in plain boxes, as docs/DESIGN.md says under "Arms punch": the fire
-- button throws one when an enemy is within 70 studs of the shoulder and within 45 degrees of straight ahead, also when the
-- crosshair passes over it. It lands 0.3 seconds later on whatever is there by then. Roblox is a stand-in.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")
local CameraFrame = require("../src/shared/CameraFrame")
local Punch = require("../src/shared/Punch")
local CFrame, Vector3 = roblox.CFrame, roblox.Vector3

local mechs = { Name = "Mechs" }
-- Everything solid in the world, and the clock.
local solids: { any } = {}
local now = 0

local function instance(name: string, attributes: { [string]: any }): any
	local made: any = { Name = name, Destroying = { Once = function() end } }
	function made.GetAttribute(_, key)
		return attributes[key]
	end
	function made.SetAttribute(_, key, value)
		attributes[key] = value
	end
	function made.IsA(_, class)
		return class == made.class
	end
	function made.FindFirstChild() end
	return made
end

local function box(name: string, at: any, size: any, attributes: { [string]: any }, parent: any): any
	local made = instance(name, attributes)
	made.class, made.CFrame, made.Position, made.Size, made.Parent = "BasePart", CFrame.new(at), at, size, parent
	table.insert(solids, made)
	return made
end

-- A mech whose middle is at `at`, with these boxes: name, offset, size.
local function mech(at: any, squad: string?, boxes: { { any } }): any
	local made = instance("Mech", { Armed = true, Squad = squad })
	made.class, made.Parent = "Model", mechs
	local blocks = {}
	for index, entry in boxes do
		local reach = if entry[1] == "JunkFist" then 45 else nil
		table.insert(blocks, box(entry[1], at + entry[2], entry[3], { Index = index, Reach = reach }, made))
	end
	function made.GetChildren()
		return blocks
	end
	function made.GetPivot()
		return CFrame.new(at)
	end
	function made.GetBoundingBox()
		return CFrame.new(at), Vector3.new(60, 100, 40)
	end
	return made
end

-- Where a line enters a box, as a share of the line, or nothing.
local function enters(solid: any, from: any, ray: any): number?
	local start, way = solid.CFrame:PointToObjectSpace(from), solid.CFrame:VectorToObjectSpace(ray)
	local first, last = 0, 1
	for _, axis in { "X", "Y", "Z" } do
		local half = solid.Size[axis] / 2
		if math.abs(way[axis]) < 1e-6 then
			if math.abs(start[axis]) > half then
				return nil
			end
			continue
		end
		local one, other = (-half - start[axis]) / way[axis], (half - start[axis]) / way[axis]
		first, last = math.max(first, math.min(one, other)), math.min(last, math.max(one, other))
	end
	return if first <= last then first else nil
end

local function isLeftOut(solid: any, params: any): boolean
	return table.find(params.FilterDescendantsInstances, solid.Parent) ~= nil
end

local world = {}
function world.Raycast(_, from, ray, params)
	local best, hit = math.huge, nil
	for _, solid in solids do
		local share = if isLeftOut(solid, params) then nil else enters(solid, from, ray)
		if share and share < best then
			best, hit = share, solid
		end
	end
	return if hit then { Instance = hit, Position = from + ray * best, Distance = ray.Magnitude * best } else nil
end
function world.GetPartBoundsInRadius(_, at, radius, params)
	local found = {}
	for _, solid in solids do
		local inside, half = solid.CFrame:PointToObjectSpace(at), solid.Size / 2
		local spot = Vector3.new(
			math.clamp(inside.X, -half.X, half.X),
			math.clamp(inside.Y, -half.Y, half.Y),
			math.clamp(inside.Z, -half.Z, half.Z)
		)
		if not isLeftOut(solid, params) and (spot - inside).Magnitude <= radius then
			table.insert(found, solid)
		end
	end
	return found
end
function world.GetServerTimeNow()
	return now
end

-- What was hit, and what waits for its moment.
local hits: { { mech: any, at: any, damage: number } } = {}
local waiting: { { at: number, run: () -> () } } = {}
local health = {
	hasPassive = function()
		return false
	end,
	hit = function(target, at, damage)
		table.insert(hits, { mech = target.Parent, at = at, damage = damage })
		return damage, 0
	end,
}

local environment: { [string]: any } = {
	Vector3 = Vector3,
	CFrame = CFrame,
	workspace = world,
	RaycastParams = {
		new = function()
			return {}
		end,
	},
	OverlapParams = {
		new = function()
			return {}
		end,
	},
	Random = { new = function() end },
	Enum = { RaycastFilterType = { Exclude = 1 } },
	os = {
		clock = function()
			return now
		end,
	},
	task = {
		delay = function(seconds, run, ...)
			local all = table.pack(...)
			table.insert(waiting, {
				at = now + seconds,
				run = function()
					run(table.unpack(all, 1, all.n))
				end,
			})
		end,
	},
	script = { Parent = { MechHealth = "MechHealth", Practice = "Practice" } },
	game = {
		GetService = function()
			return { Shared = setmetatable({}, {
				__index = function(_, name)
					return `./{name}`
				end,
			}) }
		end,
	},
}
local loaded: { [string]: any } = {
	MechHealth = health,
	Practice = {
		limit = function(_, _, path)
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

-- A mech of 100 studs that stands on the ground at the origin and looks along -Z, with an arm on its right side.
local MIDDLE, HEIGHT = 50, 100
local function fighter(squad: string?): any
	return mech(Vector3.new(0, MIDDLE, 0), squad, {
		{ "ScrapFrame", Vector3.zero, Vector3.new(36, 100, 30) },
		{ "JunkFist", Vector3.new(30, 0, 0), Vector3.new(24, 76, 30) },
	})
end
local shoulder = Vector3.new(30 + Punch.JOINTS.shoulder.x, MIDDLE + Punch.JOINTS.shoulder.y, Punch.JOINTS.shoulder.z)
-- The front of the other mech that is `gap` studs from the shoulder, and `off` to the side.
local function other(gap: number, off: number?, squad: string?, height: number?): any
	local tall = height or HEIGHT
	local at = Vector3.new(30 + (off or 0), tall / 2, shoulder.Z - gap - 15)
	return mech(at, squad, { { "ScrapFrame", Vector3.zero, Vector3.new(36, tall, 30) } })
end

-- What the crosshair points at with the camera where a fight starts: over the top of the mech and 12 degrees down.
local away = CameraFrame.start(HEIGHT, 140, 1000)
local above = MIDDLE + CameraFrame.lift(HEIGHT / 2, away)
local over = Vector3.new(0, 0, -above / math.tan(CameraFrame.TILT))

local function begin()
	table.clear(solids)
	table.clear(hits)
	table.clear(waiting)
	now += 100
end
local press = 0
-- Pulls the trigger once, waits until the punch lands, and returns what it hit. `meanwhile` runs before that.
local function pull(mine: any, target: any, meanwhile: (() -> ())?): any
	press += 1
	Weapons.fire(mine, target, press)
	if meanwhile then
		meanwhile()
	end
	for _, entry in waiting do
		assert(math.abs(entry.at - now - 0.3) < 1e-6, "A punch lands after 0.3 seconds")
	end
	now += 0.3
	for _, entry in waiting do
		entry.run()
	end
	return hits[1]
end

-- The crosshair passes over a mech right in front. The punch still starts, and lands on it with its full damage.
for _, height in { 100, 60 } do
	for _, gap in { 5, 20, 40, 60 } do
		begin()
		local mine, enemy = fighter(), other(gap, 0, nil, height)
		local hit = pull(mine, over)
		assert(hit and hit.mech == enemy, `No punch at a mech of {height} studs that is {gap} studs away`)
		assert(
			hit.damage == 150 and (hit.at - shoulder).Magnitude <= 70,
			"A Junk punch deals 150 damage up to 70 studs away"
		)
		local way = (hit.at - shoulder).Unit
		assert(math.deg(math.acos(-way.Z)) <= 45.1, "An arm aims 45 degrees to each side")
	end
end

-- A long, low mech right in front: its front is too far down for the arm, and its middle too far away, but the top of it in
-- between is in reach.
begin()
do
	local mine, size = fighter(), Vector3.new(36, 48, 120)
	local enemy = mech(Vector3.new(30, 24, shoulder.Z - 5 - 60), nil, { { "ScrapFrame", Vector3.zero, size } })
	local hit = pull(mine, over)
	assert(hit and hit.mech == enemy, "No punch at a long, low mech")
end

-- Further away, or too far to the side, it stays down.
begin()
other(72)
assert(not pull(fighter(), over) and #waiting == 0, "An arm punches at a mech out of its reach")
begin()
other(5, 60)
assert(not pull(fighter(), over) and #waiting == 0, "An arm punches at a mech beside it")
-- So it does when the pilot looks away from the mech in front, or nobody is there.
for _, target in { Vector3.new(0, 0, 600), Vector3.new(600, 0, 0), Vector3.new(-600, 0, -100) } do
	begin()
	other(20)
	assert(not pull(fighter(), target) and #waiting == 0, `A pilot who aims at {target} punches a mech in front`)
end
begin()
assert(not pull(fighter(), over) and #waiting == 0, "An arm swings at thin air")

-- With the crosshair on the mech, the punch goes there. A spot too steep for the arm still gets the mech punched.
begin()
other(30)
local aimed = Vector3.new(38, 60, shoulder.Z - 30)
local hit = pull(fighter(), aimed)
assert(hit and (hit.at - aimed).Magnitude < 0.1, "The punch goes where the crosshair is")
for _, low in { Vector3.new(20, 3, shoulder.Z - 20), Vector3.new(0, 0, -25) } do
	begin()
	local mine, enemy = fighter(), other(20)
	hit = pull(mine, low)
	assert(hit and hit.mech == enemy, `No punch while the pilot looks down at {low}`)
end

-- A wall stops the fist, but one that leaves the top of the mech free doesn't.
for _, wall in { { height = 200, lands = false }, { height = 60, lands = true } } do
	begin()
	other(40)
	local at = Vector3.new(30, wall.height / 2, shoulder.Z - 20)
	box("Wall", at, Vector3.new(200, wall.height, 4), {}, world)
	assert((pull(fighter(), over) ~= nil) == wall.lands, `A wall of {wall.height} studs in front`)
end

-- It never goes for a squadmate by itself, only for one under the crosshair, and picks the enemy next to them.
begin()
other(30, 0, "Red", 60)
assert(not pull(fighter("Red"), over), "An arm goes for a squadmate that the crosshair isn't on")
begin()
other(30, 0, "Red")
assert(pull(fighter("Red"), aimed), "A squadmate under the crosshair can be punched")
begin()
local mine, enemy = fighter("Red"), other(30, 40, "Blue", 60)
other(35, -10, "Red", 60)
hit = pull(mine, over)
assert(hit and hit.mech == enemy, "The enemy next to a squadmate gets the punch")
-- It doesn't give away a mech that is cloaked.
begin()
other(30, 0, nil, 60):SetAttribute("Cloaked", true)
assert(not pull(fighter(), over), "An arm finds a cloaked mech")
begin()
other(30):SetAttribute("Cloaked", true)
assert(not pull(fighter(), aimed) and #waiting == 0, "An arm punches at a cloaked mech under the crosshair")

-- It leaves another new player's first target alone, and punches their own.
for _, entry in { { name = "7", punches = true }, { name = "8", punches = false } } do
	begin()
	local mine = fighter()
	mine.Name = entry.name
	other(30, 0, nil, 60):SetAttribute("TargetOf", 7)
	assert((pull(mine, over) ~= nil) == entry.punches, `The arm of player {entry.name} and the target of player 7`)
end

-- A mech that gets away during the wind-up isn't hit.
begin()
enemy = other(40)
hit = pull(fighter(), over, function()
	local block = enemy:GetChildren()[1]
	block.Position -= Vector3.new(0, 0, 40)
	block.CFrame = CFrame.new(block.Position)
end)
assert(not hit and #waiting == 1, "A punch hits a mech that got away")
print("ok: a punch starts at a mech in reach, wherever the crosshair passes over it")
