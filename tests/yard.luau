-- Plays the hangar's yard with the server's real code, as docs/DESIGN.md says under "The yard": every weapon and ability
-- works there, but nothing one player does changes another player's mech. Roblox is a stand-in, mechs are plain boxes.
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

local function isLeftOut(solid: any, params: any): boolean
	return table.find(params.FilterDescendantsInstances, solid.Parent) ~= nil
end

local world: any = { Name = "Workspace" }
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
function world.FindFirstChild() end
function world.IsA()
	return false
end

-- Which mechs a hit tipped.
local tipped: { [any]: boolean } = {}
local players: { any } = {}
local mechOfPlayer: { [any]: any } = {}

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
			return { FireClient = function() end, FireAllClients = function() end }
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
	Enum = { RaycastFilterType = { Exclude = 1 } },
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
local parents = {}
for _, name in { "MechHealth", "Practice", "Bounds", "ClearSpot", "Collisions", "Contact", "RamSpeed", "MoveGuard" } do
	parents[name] = name
end
for _, name in { "Fights", "KillFeed", "MechAssembly", "WreckNotice", "Funnels", "Blades", "Cloaking" } do
	parents[name] = name
end
environment.script = { Parent = parents }

local loaded: { [string]: any } = {
	Fights = { record = function() end, mended = function() end },
	-- Blades cut by themselves, as tests/blades.luau shows. Here only charges count.
	Blades = { add = function() end },
	Cloaking = {
		isOn = function()
			return false
		end,
	},
	KillFeed = { send = function() end },
	WreckNotice = { send = function() end },
	Funnels = { went = function() end },
	MoveGuard = { pause = function() end, watch = function() end },
	RamSpeed = {
		record = function() end,
		forget = function() end,
		limit = function(_, velocity, spin)
			return velocity, spin
		end,
	},
	["./MechDrive"] = {
		tip = function(mech)
			tipped[mech] = true
		end,
		isSkating = function()
			return false
		end,
	},
	MechAssembly = {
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
-- The server modules require each other by the same names as the shared ones, so a shared one asks with "./".
local MechHealth = environment.require("MechHealth")
local Practice = environment.require("Practice")
local Collisions = environment.require("Collisions")
local function server(name: string): any
	return luau.load(fs.readFile(`src/server/{name}.luau`), { environment = environment })()
end
local Weapons = server("Weapons")
local Abilities = server("Abilities")
local Parts = environment.require("./Parts")
local StarterKit = environment.require("./StarterKit")

local function thing(name: string, attributes: { [string]: any }): any
	local made: any = { Name = name, Destroying = signal(), ChildAdded = signal() }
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
	function made.FindFirstChildOfClass() end
	function made.GetPropertyChangedSignal()
		return signal()
	end
	function made.CanSetNetworkOwnership()
		return false
	end
	function made.Destroy() end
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

local mechs = { Name = "Mechs" }
-- A starter mech on the ground at `ground`: its parts as a wall of nine cubes, and the last one in front on top, where a
-- gun has a clear line. `gun` swaps what that one is.
local function newMech(name: string, ground: any, gun: string?): any
	local mech = thing(name, {})
	mech.class, mech.Parent = "Model", mechs
	local blocks = {}
	for index, placed in StarterKit.build do
		local column, row = (index - 1) % 4, (index - 1) // 4
		local offset = if index == 9 then Vector3.new(0, 50, -15) else Vector3.new(column * 20 - 30, row * 20 + 10, 0)
		local id = if index == 9 and gun then gun else placed.id
		table.insert(blocks, box(id, ground + offset, Vector3.one * 20, { Index = index, Reach = 180 }, mech))
	end
	mech.PrimaryPart = blocks[2]
	mech.blocks = blocks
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
		return CFrame.new(ground + Vector3.yAxis * 30)
	end
	function mech.GetBoundingBox()
		return mech.GetPivot(), Vector3.new(80, 60, 30)
	end
	MechHealth.add(mech, StarterKit.build, function() end)
	Collisions.add(mech)
	return mech
end

-- The yard: not at the middle of the world, as on a map.
local MIDDLE, RADIUS, HEIGHT = Vector3.new(400, 20, -700), 3202, 600
local zoneFrame = CFrame.new(9000, 120, 9000)
local zone: any =
	{ Name = "Zone", CFrame = zoneFrame, Position = zoneFrame.Position, Size = Vector3.new(860, 210, 730) }
function zone.IsA()
	return true
end
local arena: any = {
	Name = "Practice02",
	FindFirstChild = function()
		return zone
	end,
}
local ringAttributes: { [string]: any } = { YardRadius = RADIUS, YardHeight = HEIGHT }
local ring: any = {
	GetAttribute = function(_, key)
		return ringAttributes[key]
	end,
	FindFirstChild = function()
		return {
			GetChildren = function()
				return { arena }
			end,
		}
	end,
}
local yard: any = {
	GetAttribute = function(_, key)
		return if key == "HangarMiddle" then MIDDLE else nil
	end,
	GetPivot = function()
		return CFrame.new(1, 2, 3)
	end,
	FindFirstChild = function()
		return ring
	end,
}
Practice.start(yard, function(player)
	return mechOfPlayer[player]
end)

local function begin()
	table.clear(solids)
	table.clear(players)
	table.clear(mechOfPlayer)
	table.clear(tipped)
	-- Whatever was still in the air is forgotten. The server's own loops go on.
	advance(10)
	box("Floor", MIDDLE + Vector3.new(0, -5, 0), Vector3.new(20000, 10, 20000), {}, world)
	box("Floor", zoneFrame.Position + Vector3.new(0, -110, 0), Vector3.new(2000, 10, 2000), {}, world)
end

local function join(userId: number, ground: any, gun: string?): any
	local mech = newMech(tostring(userId), ground, gun)
	local player = { UserId = userId }
	table.insert(players, player)
	mechOfPlayer[player] = mech
	return mech
end

-- A practice target. `owner` is the user ID of the one player it belongs to, or nothing for everybody's.
local function target(place: string, ground: any, owner: number?, gun: string?): any
	local mech = newMech(if owner then `Target{owner}` else "Target", ground, gun)
	mech:SetAttribute("Practice", place)
	mech:SetAttribute("Armed", true)
	mech:SetAttribute(if owner then "TargetOf" else "Target", owner or true)
	return mech
end

local function health(mech: any): number
	return MechHealth.condition(mech) * 1e6 + mech:GetAttribute("Shield")
end

local function isUntouched(mech: any, what: string)
	assert(MechHealth.condition(mech) == 1, `{what} damaged another player's mech`)
	assert(mech:GetAttribute("Shield") == mech:GetAttribute("ShieldFull"), `{what} took shield`)
	assert(mech:GetAttribute("Hits") == nil, `{what} counted a hit`)
	assert(mech:GetAttribute("JammedUntil") == nil, `{what} switched weapons off`)
	assert(not tipped[mech], `{what} knocked a mech over`)
end

-- Holds the trigger for a few seconds, long enough to charge, and waits until everything has landed.
local press = 0
local function shoot(mech: any, gun: string, at: any)
	press += 1
	mech:SetAttribute("Weapon", Parts.jobs[gun])
	for _ = 1, 30 do
		Weapons.fire(mech, at, press)
		advance(0.1)
	end
	Weapons.release(mech)
	advance(5)
end

-- Every kind of gun there is, by the Junk one of its kind.
local guns: { string } = {}
for id, part in Parts.list do
	if part.gun and string.sub(id, 1, 4) == "Junk" then
		table.insert(guns, id)
	end
end
table.sort(guns)
local kinds: { [string]: boolean } = {}
for _, id in guns do
	for key, value in Parts.list[id].gun do
		kinds[key] = value ~= nil
	end
end
for _, key in { "punch", "splash", "lob", "flak", "fly", "seek", "pierce", "pellets", "charge", "mend" } do
	assert(kinds[key], `No gun here has {key}, so it isn't tried`)
end

-- A player, another player and a target side by side, and every gun aimed at the other player and then at the target.
local function range(place: string, at: any, gun: string?)
	begin()
	-- An arm only gets 70 studs far, so for one they stand close, to its left and right.
	local reach, side, apart = 150, 0, 90
	local own = gun and Parts.list[gun].gun
	if own and own.punch then
		reach, side, apart = 40, -45, 90
	end
	local shooter = join(1, at, gun)
	local other = join(2, at + Vector3.new(side, 0, -reach))
	local dummy = target(place, at + Vector3.new(side + apart, 0, -reach))
	advance(0.3)
	assert(shooter:GetAttribute("Practice") == place and shooter:GetAttribute("Armed") == true, `Not armed in {place}`)
	return shooter, other, dummy
end

local inYard = MIDDLE + Vector3.new(500, 0, 300)
local inArena = zoneFrame.Position + Vector3.new(0, -105, 200)
for _, gun in guns do
	local mends = Parts.list[gun].gun.mend

	local shooter, other, dummy = range("Yard", inYard, gun)
	local mine = health(shooter)
	shoot(shooter, gun, other.blocks[9].Position)
	isUntouched(other, `{gun} in the yard`)
	assert(health(shooter) == mine, `{gun} hurt the mech that fired it`)
	assert(shooter:GetAttribute("EnergyLeft") ~= nil, `{gun} doesn't fire in the yard`)

	local full = health(dummy)
	shoot(shooter, gun, dummy.blocks[9].Position)
	assert((health(dummy) < full) == not mends, `{gun} on a target in the yard`)
	-- It pays nothing, and its pilot sees the damage anyway.
	local practiced = shooter:GetAttribute("Practiced") or 0
	assert((practiced > 0) == not mends, `{gun} shows {practiced} damage on a target in the yard`)
	isUntouched(other, `{gun} at a target beside another player`)

	-- In a practice arena everything is as before.
	shooter, other = range("Practice02", inArena, gun)
	full = health(other)
	shoot(shooter, gun, other.blocks[9].Position)
	assert((health(other) < full) == not mends, `{gun} in a practice arena`)
end

-- Flak and splash go off beside a target in the air, with another player next to it.
for _, gun in { "JunkFlak", "JunkCannon" } do
	assert(Parts.list[gun], `No {gun}`)
	local shooter = range("Yard", inYard, gun)
	local high = inYard + Vector3.new(400, 300, -200)
	local friend = join(3, high + Vector3.new(0, 0, -30))
	local flying = target("Yard", high)
	advance(0.3)
	local full = health(flying)
	shoot(shooter, gun, flying.blocks[9].Position)
	assert(health(flying) < full, `{gun} missed the target in the air`)
	isUntouched(friend, `{gun} going off beside it`)
end

-- A repair beam gives a squadmate's mech nothing in the yard, and as much as before in a practice arena.
for _, case in { { place = "Yard", at = inYard }, { place = "Practice02", at = inArena } } do
	local shooter, other = range(case.place, case.at, "JunkRepairBeam")
	shooter:SetAttribute("Squad", "Red")
	other:SetAttribute("Squad", "Red")
	-- Hurt by a target of its own.
	local own = target(case.place, case.at + Vector3.new(600, 0, 0), 2)
	if case.place == "Practice02" then
		own:SetAttribute("TargetOf", nil)
	end
	MechHealth.hitPart(other, 2, 50, own, "Shot")
	local hurt = health(other)
	assert(MechHealth.condition(other) < 1 or other:GetAttribute("Shield") < other:GetAttribute("ShieldFull"))
	shoot(shooter, "JunkRepairBeam", other.blocks[9].Position)
	if case.place == "Yard" then
		assert(health(other) == hurt, "A repair beam changed another player's mech in the yard")
	else
		assert(health(other) > hurt, "A repair beam no longer repairs a squadmate in a practice arena")
	end
end

-- An EMP.
for _, case in { { place = "Yard", at = inYard }, { place = "Practice02", at = inArena } } do
	local shooter, other, dummy = range(case.place, case.at, "JunkEmp")
	Abilities.use(shooter)
	assert(shooter:GetAttribute("AbilityUses") == 1, `The EMP doesn't go off in {case.place}`)
	assert(dummy:GetAttribute("JammedUntil") ~= nil, "The EMP missed the target")
	assert((other:GetAttribute("JammedUntil") == nil) == (case.place == "Yard"), `The EMP in {case.place}`)
end

-- Rams, blades and kicks: two mechs touch, the first one at full speed.
local function ram(mech: any, other: any, with: string?)
	advance(1)
	local block, struck = mech.blocks[2], other.blocks[3]
	local before, at = block.Position, block.CFrame
	block.Position = struck.Position + Vector3.new(0, 0, 20)
	block.CFrame = CFrame.new(block.Position)
	mech.PrimaryPart.AssemblyLinearVelocity = Vector3.new(0, 0, -200)
	local name = block.Name
	block.Name = with or name
	for _, run in services.RunService.PreSimulation.runs do
		run()
	end
	for _, run in block.Touched.runs do
		run(struck)
	end
	advance(0.1)
	block.Name, block.Position, block.CFrame = name, before, at
	mech.PrimaryPart.AssemblyLinearVelocity = Vector3.zero
end

local weapons = { "JunkFrame" }
for id in Parts.list do
	if string.sub(id, 1, 4) == "Junk" and (Parts.jobs[id] == "Blade" or Parts.list[id].kind == "Movement") then
		table.insert(weapons, id)
	end
end
for _, with in weapons do
	local shooter, other, dummy = range("Yard", inYard)
	local mine = health(shooter)
	ram(shooter, other, with)
	isUntouched(other, `A ram with {with}`)
	isUntouched(shooter, `The recoil of a ram with {with}`)
	local full = health(dummy)
	ram(shooter, dummy, with)
	assert(health(dummy) < full, `A ram with {with} leaves a target whole`)
	assert(health(shooter) == mine, `A ram with {with} into a target hurt the rammer`)

	shooter, other = range("Practice02", inArena)
	local theirs
	mine, theirs = health(shooter), health(other)
	ram(shooter, other, with)
	assert(health(other) < theirs and health(shooter) < mine, `A ram with {with} in a practice arena`)
end

-- The first fight's target belongs to player 1. Only their shots hurt it, and it hurts only their mech.
begin()
local owner = join(1, inYard, "JunkMachineGun")
local stranger = join(2, inYard + Vector3.new(150, 0, 0), "JunkMachineGun")
local own = target("Yard", inYard + Vector3.new(0, 0, -200), 1, "JunkMachineGun")
advance(0.3)
shoot(stranger, "JunkMachineGun", own.blocks[9].Position)
isUntouched(own, "A stranger's shot at the first fight's target")
ram(stranger, own)
isUntouched(own, "A stranger's ram into the first fight's target")
stranger:SetAttribute("JammedUntil", nil)
local full = health(own)
shoot(owner, "JunkMachineGun", own.blocks[1].Position)
assert(health(own) < full, "The first fight's target can't be hurt by its owner")
assert(own.blocks[9].Parent == own, "The target lost its gun, so the next shots prove nothing")
shoot(own, "JunkMachineGun", stranger.blocks[9].Position)
isUntouched(stranger, "The first fight's target shooting a stranger")
ram(own, stranger)
isUntouched(stranger, "The first fight's target ramming a stranger")
full = health(owner)
shoot(own, "JunkMachineGun", owner.blocks[9].Position)
assert(health(owner) < full, "The first fight's target can't hurt its owner, so there is nothing to repair")
-- Everybody's target hurts nobody.
begin()
local passer = join(1, inYard)
local shared = target("Yard", inYard + Vector3.new(0, 0, -200), nil, "JunkMachineGun")
advance(0.3)
shoot(shared, "JunkMachineGun", passer.blocks[9].Position)
isUntouched(passer, "A shared target shooting")

-- Leaving restores health and disarms. The first fight's target did the damage.
for _, way in { Vector3.new(RADIUS + 200, 0, 0), Vector3.new(0, 0, -RADIUS - 200) } do
	begin()
	local walker = join(1, inYard)
	local hunter = target("Yard", inYard + Vector3.new(0, 0, -200), 1)
	advance(0.3)
	MechHealth.hitPart(walker, 3, 1e4, hunter, "Shot")
	assert(MechHealth.condition(walker) < 1)
	local at = walker.GetPivot()
	walker.GetPivot = function()
		return at - at.Position + MIDDLE + way
	end
	advance(0.3)
	assert(walker:GetAttribute("Practice") == nil and walker:GetAttribute("Armed") == false, "Armed outside the yard")
	assert(MechHealth.condition(walker) == 1, "Leaving the yard didn't restore the mech")
	assert(Weapons.fire(walker, Vector3.zero, 1)[1] == nil, "It fires outside the yard")
end

-- A mech that goes into a match straight from the yard can be hurt there.
begin()
local fighter = join(1, inYard)
advance(0.3)
fighter:SetAttribute("InMatch", true)
advance(0.3)
assert(fighter:GetAttribute("Practice") == nil and fighter:GetAttribute("Armed") == false, "Still in the yard")
fighter:SetAttribute("Armed", true)
local foe = newMech("9", inYard + Vector3.new(0, 0, -200))
foe:SetAttribute("Armed", true)
local whole = health(fighter)
MechHealth.hitPart(fighter, 2, 50, foe, "Shot")
advance(0.3)
assert(health(fighter) < whole and fighter:GetAttribute("Armed") == true, "Nothing can hurt it in the match")

-- Shots end at the round edge, from any side and at any height, and at the yard's ceiling.
local mover = {
	GetAttribute = function()
		return "Yard"
	end,
}
local function across(point: any): number
	return math.sqrt((point.X - MIDDLE.X) ^ 2 + (point.Z - MIDDLE.Z) ^ 2)
end
for turn = 0, 350, 37 do
	local way = Vector3.new(math.cos(math.rad(turn)), 0, math.sin(math.rad(turn)))
	local side = Vector3.new(-way.Z, 0, way.X)
	for _, out in { 0, 1500, 3000, 3201 } do
		for _, height in { 1, 60, 599 } do
			local from = MIDDLE + way * out + Vector3.yAxis * height
			for _, aim in { way, -way, side, (way + side).Unit } do
				local path = Practice.limit(mover, from, aim * 9000)
				assert(path, "A shot from inside the yard doesn't start")
				assert(math.abs(across(from + path) - RADIUS) < 0.01, `Ends {across(from + path)} out`)
			end
			local rising = Practice.limit(mover, from, (way * 0.1 + Vector3.yAxis).Unit * 9000)
			local ends = from + rising
			assert(across(ends) <= RADIUS + 0.01 and ends.Y <= MIDDLE.Y + HEIGHT + 0.01, "Past the ceiling or edge")
			local falling = from + Practice.limit(mover, from, (way * 3 - Vector3.yAxis).Unit * 9000)
			assert(across(falling) <= RADIUS + 0.01, "Past the edge")
			local short = way * 0.5
			local same = Practice.limit(mover, MIDDLE + Vector3.yAxis * height, short)
			assert((same - short).Magnitude < 1e-4, "A shot inside was cut")
		end
	end
	assert(
		not Practice.limit(mover, MIDDLE + way * (RADIUS + 1) + Vector3.yAxis * 60, -way * 500),
		"Fired from outside"
	)
end

-- Whoever is put into the yard lands inside it, on the side of their dock, with room around for the other spots.
for turn = 0, 330, 30 do
	local way = Vector3.new(math.cos(math.rad(turn)), 0, math.sin(math.rad(turn)))
	local place, name = Practice.nearest(MIDDLE + way * 4170)
	assert(name == "Yard")
	for _, x in { -0.25, 0, 0.25 } do
		for _, z in { -0.25, 0, 0.25 } do
			local spot = place.CFrame * Vector3.new(x * place.Size.X, 0, z * place.Size.Z)
			assert(
				across(spot) < RADIUS and (spot - MIDDLE):Dot(way) > RADIUS / 2,
				"A spot outside its side of the yard"
			)
		end
	end
end
print("ok: in the yard everything fires and only practice targets take it")
