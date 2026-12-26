-- The yard's practice targets, as docs/DESIGN.md says under "The yard": everybody can hurt them, they never move or
-- shoot, pay nothing, and are whole again 8 seconds after they are destroyed or after 20 seconds without a hit, but never
-- inside a mech that stands in their place. The server's real code runs, Roblox is a stand-in and mechs are plain boxes.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")
local CFrame, Vector3 = roblox.CFrame, roblox.Vector3

local now = 100
-- Everything solid in the world, and what waits for its moment.
local solids: { any } = {}
local threads: { { at: number, thread: thread } } = {}

local function resume(thread: thread, ...)
	local ok, waits = coroutine.resume(thread, ...)
	assert(ok, waits)
	if coroutine.status(thread) == "suspended" then
		table.insert(threads, { at = now + (waits or 0), thread = thread })
	end
end

local function advance(seconds: number)
	for _ = 1, math.ceil(seconds / 0.05) do
		now += 0.05
		local due = threads
		threads = {}
		for _, entry in due do
			if entry.at <= now + 1e-6 then
				resume(entry.thread, 0.05)
			else
				table.insert(threads, entry)
			end
		end
	end
end

local task = {
	spawn = function(run, ...)
		resume(coroutine.create(run), ...)
	end,
	delay = function(seconds, run, ...)
		local all = table.pack(...)
		local thread = coroutine.create(function()
			coroutine.yield(seconds)
			run(table.unpack(all, 1, all.n))
		end)
		resume(thread)
	end,
	defer = function(run, ...)
		resume(coroutine.create(run), ...)
	end,
	wait = function(seconds)
		return coroutine.yield(seconds or 0.05)
	end,
}

local function signal(): any
	local made: any = { runs = {} }
	function made.Connect(_, run)
		table.insert(made.runs, run)
		return { Disconnect = function() end }
	end
	made.Once = made.Connect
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

-- Whether a thing is in the world, and whether `folder` holds it.
local world: any = { Name = "Workspace" }
local function isIn(thing: any, folder: any): boolean
	while thing do
		if thing == folder then
			return true
		end
		thing = thing.Parent
	end
	return false
end

local function counts(solid: any, params: any): boolean
	if not isIn(solid, world) or solid.CanQuery == false then
		return false
	end
	for _, folder in if params then params.FilterDescendantsInstances else {} do
		if isIn(solid, folder) then
			return params.FilterType == "Include"
		end
	end
	return not params or params.FilterType ~= "Include"
end

function world.Raycast(_, from, ray, params)
	local best, hit = math.huge, nil
	for _, solid in solids do
		local share = if counts(solid, params) then enters(solid, from, ray) else nil
		if share and share < best then
			best, hit = share, solid
		end
	end
	return if hit then { Instance = hit, Position = from + ray * best, Distance = ray.Magnitude * best } else nil
end
-- Boxes here never turn further than a quarter, so comparing them axis by axis is enough.
function world.GetPartBoundsInBox(_, frame, size, params)
	local found = {}
	for _, solid in solids do
		local apart, room = frame.Position - solid.Position, (size + solid.Size) / 2
		local overlaps = math.abs(apart.X) < room.X and math.abs(apart.Y) < room.Y and math.abs(apart.Z) < room.Z
		if overlaps and counts(solid, params) then
			table.insert(found, solid)
		end
	end
	return found
end
function world.GetPartBoundsInRadius()
	return {}
end
function world.GetServerTimeNow()
	return now
end
function world.IsA()
	return false
end

local mechs: any = { Name = "Mechs", Parent = world }
function world.FindFirstChild(_, name)
	return if name == "Mechs" then mechs else nil
end

local players: { any } = {}
local mechOfPlayer: { [any]: any } = {}
-- Every mech that was ever built.
local built: { any } = {}
local wreckNotices = 0

local services: { [string]: any } = {
	ReplicatedStorage = {
		Shared = setmetatable({}, {
			__index = function(_, name)
				return `./{name}`
			end,
		}),
	},
	Players = {
		GetPlayers = function()
			return players
		end,
		GetPlayerByUserId = function() end,
	},
	RunService = {
		PreSimulation = signal(),
		Heartbeat = {
			Wait = function()
				return coroutine.yield(0.05)
			end,
		},
	},
	Debris = { AddItem = function() end },
}

local environment: { [string]: any } = {
	Vector3 = Vector3,
	CFrame = CFrame,
	workspace = world,
	task = task,
	warn = function() end,
	typeof = function(value)
		return if type(value) == "userdata" then "Vector3" else type(value)
	end,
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
	Instance = {
		new = function()
			return {
				FireClient = function()
					wreckNotices += 1
				end,
				FireAllClients = function() end,
			}
		end,
	},
	Random = {
		new = function()
			return {
				NextNumber = function()
					return 0.5
				end,
				NextUnitVector = function()
					return Vector3.xAxis
				end,
			}
		end,
	},
	Enum = { RaycastFilterType = { Exclude = "Exclude", Include = "Include" } },
	os = {
		clock = function()
			return now
		end,
	},
	game = {
		GetService = function(_, name)
			return services[name]
		end,
	},
}

local function thing(name: string, attributes: { [string]: any }): any
	local made: any = { Name = name, Destroying = signal(), ChildAdded = signal() }
	function made.GetAttribute(_, key)
		return attributes[key]
	end
	function made.SetAttribute(_, key, value)
		attributes[key] = value
	end
	function made.IsA(_, class)
		return class == made.class or (class == "BasePart" and made.class == "Part")
	end
	function made.FindFirstChild() end
	function made.FindFirstChildOfClass() end
	function made.GetPropertyChangedSignal()
		return signal()
	end
	function made.CanSetNetworkOwnership()
		return false
	end
	function made.Destroy()
		made.Parent = nil
		for _, run in made.Destroying.runs do
			run()
		end
	end
	return made
end

local function box(name: string, at: any, size: any, attributes: { [string]: any }, parent: any): any
	local made = thing(name, attributes)
	made.class, made.CFrame, made.Position, made.Size, made.Parent = "BasePart", CFrame.new(at), at, size, parent
	made.AssemblyLinearVelocity, made.AssemblyAngularVelocity = Vector3.zero, Vector3.zero
	made.Touched = signal()
	table.insert(solids, made)
	return made
end

-- A mech on the ground at `ground`: its parts as a wall of cubes, four to a row. It isn't in the world yet.
local function create(build: any, ground: any): any
	local mech = thing("Mech", {})
	mech.class = "Model"
	local blocks = {}
	for index, placed in build do
		local column, row = (index - 1) % 4, (index - 1) // 4
		local offset = Vector3.new(column * 20 - 30, row * 20 + 10, 0)
		local at = ground * offset
		table.insert(blocks, box(placed.id, at, Vector3.one * 20, { Index = index, Reach = 180 }, mech))
	end
	mech.PrimaryPart, mech.blocks, mech.ground, mech.build = blocks[2], blocks, ground, build
	function mech.GetChildren()
		local children = {}
		for _, block in blocks do
			if block.Parent == mech then
				table.insert(children, block)
			end
		end
		return children
	end
	function mech.GetPivot()
		return ground + Vector3.yAxis * 40
	end
	function mech.GetBoundingBox()
		return mech.GetPivot(), Vector3.new(80, 80, 80)
	end
	table.insert(built, mech)
	return mech
end

local parents = {}
for _, name in
	{
		"MechHealth",
		"Practice",
		"PracticeTarget",
		"YardTargets",
		"BotBuilds",
		"Bounds",
		"ClearSpot",
		"Collisions",
		"Contact",
		"RamSpeed",
		"Fights",
		"KillFeed",
		"Blades",
		"WreckNotice",
		"MechAssembly",
		"Funnels",
	}
do
	parents[name] = name
end
environment.script = { Parent = parents }

local loaded: { [string]: any } = {
	Funnels = { went = function() end },
	-- Blades cut by themselves, as tests/blades.luau shows.
	Blades = { add = function() end },
	KillFeed = { send = function() end },
	RamSpeed = {
		record = function() end,
		forget = function() end,
		limit = function(_, velocity, spin)
			return velocity, spin
		end,
	},
	["./MechDrive"] = {
		tip = function() end,
		forget = function() end,
		isSkating = function()
			return false
		end,
	},
	MechAssembly = {
		create = create,
		partsOf = function(block)
			return { block:GetAttribute("Index") }
		end,
		partAt = function(_, block)
			return block:GetAttribute("Index")
		end,
		boxOf = function(_, block)
			return block.CFrame, block.Size
		end,
		release = function() end,
		setStats = function() end,
		restore = function(mech, _, _, blocks, joined)
			for _, index in joined do
				blocks[index].Parent = mech
				blocks[index].CanQuery = true
				blocks[index]:SetAttribute("Index", index)
			end
		end,
	},
}
function environment.require(name: string): any
	if not loaded[name] then
		local path = if parents[name] then `src/server/{name}.luau` else `src/shared/{string.sub(name, 3)}.luau`
		loaded[name] = luau.load(fs.readFile(path), { environment = environment })()
	end
	return loaded[name]
end
local MechHealth = environment.require("MechHealth")
local Fights = environment.require("Fights")
local Practice = environment.require("Practice")
local YardTargets = environment.require("YardTargets")
local Weapons = luau.load(fs.readFile("src/server/Weapons.luau"), { environment = environment })()
local Parts = environment.require("./Parts")
-- The players drive a walker with two machine guns.
local walker = environment.require("BotBuilds").list[1]

-- The yard, with a floor and three markers. The map's part for a target floats above the floor.
local MIDDLE = Vector3.new(400, 20, -700)
local FLOOR = MIDDLE.Y
box("Floor", MIDDLE + Vector3.new(0, -5, 0), Vector3.new(20000, 10, 20000), {}, world)

local function yardWith(markers: { any }?): any
	local folder: any = { Name = "YardTargets", Parent = world }
	function folder.GetChildren()
		return table.clone(markers :: { any })
	end
	for _, marker in markers or {} do
		marker.Parent = folder
	end
	local ring: any = {
		GetAttribute = function(_, key)
			return ({ YardRadius = 3202, YardHeight = 600 } :: any)[key]
		end,
		FindFirstChild = function(_, name)
			return if name == "YardTargets" and markers then folder else nil
		end,
	}
	return {
		GetAttribute = function(_, key)
			return if key == "HangarMiddle" then MIDDLE else nil
		end,
		FindFirstChild = function(_, name)
			return if name == "HangarRing" then ring else nil
		end,
	}
end

-- No folder on the map: no targets.
YardTargets.start(yardWith(nil))
advance(30)
assert(#built == 0 and #MechHealth.mechs() == 0 and #threads == 2, "Targets without a folder on the map")

local places = { Vector3.new(0, 0, -600), Vector3.new(600, 0, -600), Vector3.new(-600, 0, -600) }
local markers = {}
for index, place in places do
	local at = MIDDLE + place + Vector3.new(0, 100, 0)
	local marker = box(`Target{index}`, at, Vector3.one * 10, {}, world)
	marker.CFrame = CFrame.lookAt(at, at + Vector3.new(1, 0.5, 0))
	table.insert(markers, marker)
end

local mine = create(walker, CFrame.new(MIDDLE + Vector3.new(0, 0, -300)))
local theirs = create(walker, CFrame.new(MIDDLE + Vector3.new(150, 0, -300)))
for userId, mech in { mine, theirs } do
	mech.Name, mech.Parent = tostring(userId), mechs
	MechHealth.add(mech, walker, function() end)
	local player = { UserId = userId }
	table.insert(players, player)
	mechOfPlayer[player] = mech
end
local yard = yardWith(markers)
Practice.start(yard, function(player)
	return mechOfPlayer[player]
end)
table.clear(built)
YardTargets.start(yard)
advance(1)

local function targets(): { any }
	local found = {}
	for _, mech in MechHealth.mechs() do
		if mech:GetAttribute("Target") == true then
			table.insert(found, mech)
		end
	end
	table.sort(found, function(one, other)
		return one.Name < other.Name
	end)
	return found
end
local function targetAt(index: number): any
	for _, mech in targets() do
		if (mech.ground.Position - (MIDDLE + places[index])).Magnitude < 1 then
			return mech
		end
	end
	return nil
end

assert(#targets() == 3, "Not one target for each marker")
local shapes = {}
for index = 1, 3 do
	local mech = targetAt(index)
	assert(mech, "A target doesn't stand on the floor below its marker")
	assert(math.abs(mech.ground.Position.Y - FLOOR) < 0.01, "Not on the floor")
	assert((mech.ground.LookVector - Vector3.xAxis).Magnitude < 0.01, "Not facing the marker's way")
	assert(mech.Parent == mechs and mech.PrimaryPart.Anchored == true, "It can be pushed")
	assert(mech:GetAttribute("Practice") == "Yard" and mech:GetAttribute("Armed") == true, "It can't be hurt")
	assert(mech:GetAttribute("Pilot") == nil and mech:GetAttribute("Squad") == nil, "It shows up as someone")
	assert(mech:GetAttribute("InMatch") == nil and tonumber(mech.Name) == nil, "It counts as a player's mech")
	for _, placed in mech.build do
		assert(string.find(placed.id, "Junk"), `{placed.id} isn't a Junk-Grade part`)
	end
	shapes[#mech.build] = true
end
local different = 0
for _ in shapes do
	different += 1
end
assert(different == 3, "The three targets aren't three builds")

-- Both players hurt a target, and it pays neither of them.
assert(mine:GetAttribute("Armed") == true and theirs:GetAttribute("Armed") == true, "The players aren't armed")
Fights.begin(mine)
Fights.begin(theirs)
local function whole(mech: any): boolean
	return MechHealth.condition(mech) == 1
end
local press = 0
local function shoot(mech: any, at: any)
	press += 1
	mech:SetAttribute("Weapon", Parts.jobs.JunkMachineGun)
	Weapons.fire(mech, at, press)
	advance(0.1)
	Weapons.release(mech)
	advance(2)
end
local function hasGun(mech: any): boolean
	for _, block in mech.blocks do
		if block.Name == "JunkMachineGun" then
			return true
		end
	end
	return false
end
assert(hasGun(mine) and hasGun(theirs), "The players have no machine gun here")
local dummy = targetAt(1)
for _, mech in { mine, theirs } do
	local before = MechHealth.condition(dummy)
	-- The front row of cubes is in every player's line of fire.
	shoot(mech, dummy.blocks[2].Position)
	assert(MechHealth.condition(dummy) < before, `Player {mech.Name} can't hurt a target`)
end

-- A hurt target is whole after 20 seconds without a hit, and another hit starts them again.
local struck = now
MechHealth.hitPart(dummy, 2, 10, mine, "Shot")
advance(15)
MechHealth.hitPart(dummy, 2, 10, theirs, "Shot")
struck = now
advance(19)
assert(not whole(dummy), "Whole before 20 quiet seconds")
advance(struck + 21 - now)
assert(whole(dummy) and targetAt(1) == dummy, "Not whole after 20 quiet seconds")

local function destroy(mech: any)
	for index = 1, #mech.build do
		if mech.Parent then
			MechHealth.hitPart(mech, index, 1e9, mine, "Shot")
		end
	end
	assert(mech.Parent == nil, "The target didn't explode")
end

-- Destroyed: back whole after 8 seconds, not before. Nobody gets anything for it.
destroy(targetAt(2))
local gone = now
assert(targetAt(2) == nil, "Still there after it exploded")
advance(7.5)
assert(targetAt(2) == nil, "Back before 8 seconds")
advance(gone + 8.5 - now)
assert(targetAt(2) and whole(targetAt(2)) and #targets() == 3, "Not back whole after 8 seconds")
assert(targetAt(2).PrimaryPart.Anchored == true, "The new one can be pushed")
for _, mech in { mine, theirs } do
	local payout = Fights.payout(mech, false)
	assert(payout.scrap == 0 and payout.xp == 0, "A target paid Scrap or XP")
	assert(Fights.score(mech) == 0 and Fights.rankedScore(mech) == 0, "A target scored")
	local feats = Fights.feats(mech, false)
	assert(feats and feats.damage == 0 and #feats.kills == 0, "A target counted for achievements")
	assert(mech:GetAttribute("Kills") == 0 and mech:GetAttribute("Scrap") == nil, "A target counted")
end
assert(wreckNotices == 0, "A wreck notice for a target")

-- It doesn't come back into a mech that stands in its place.
local function park(mech: any, at: any)
	for index, block in mech.blocks do
		local column, row = (index - 1) % 4, (index - 1) // 4
		block.Position = at + Vector3.new(column * 20 - 30, row * 20 + 10, 0)
		block.CFrame = CFrame.new(block.Position)
	end
end
destroy(targetAt(3))
park(theirs, MIDDLE + places[3])
advance(30)
assert(targetAt(3) == nil, "It came back into a mech")
park(theirs, MIDDLE + Vector3.new(150, 0, -300))
advance(1)
assert(targetAt(3) and whole(targetAt(3)), "Not back once its place is free")

-- Nor do its broken parts.
local hurt = targetAt(3)
MechHealth.hitPart(hurt, 2, 10, mine, "Shot")
park(theirs, MIDDLE + places[3])
advance(40)
assert(not whole(hurt), "Parts came back into a mech")
park(theirs, MIDDLE + Vector3.new(150, 0, -300))
advance(1)
assert(whole(hurt), "Not whole once its place is free")

-- It never fires: with players in front of the targets, nobody takes a scratch.
advance(60)
assert(whole(mine) and whole(theirs), "A target hurt somebody")
for _, mech in built do
	if mech:GetAttribute("Target") == true then
		assert(mech:GetAttribute("EnergySpentAt") == nil and mech:GetAttribute("Weapon") == nil, "A target fired")
		assert(mech:GetAttribute("Scrap") == nil and mech:GetAttribute("Score") == nil, "A target got paid")
	end
end
print("ok: the yard's targets take damage from everyone, come back, never fire and pay nothing")
