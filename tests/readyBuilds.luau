--!strict
-- The two ready-made melee mechs, and how the archive offers them, with the real code for the tablet's requests.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local Archive = require("../src/shared/Archive")
local Brackets = require("../src/shared/Brackets")
local BuildRules = require("../src/shared/BuildRules")
local Damage = require("../src/shared/Damage")
local MechLayout = require("../src/shared/MechLayout")
local MechStats = require("../src/shared/MechStats")
local Paint = require("../src/shared/Paint")
local Parts = require("../src/shared/Parts")
local ReadyBuilds = require("../src/shared/ReadyBuilds")
local StarterKit = require("../src/shared/StarterKit")
local serde = require("@lune/serde")

local plenty: { [string]: number } = {}
for id, part in Parts.list do
	plenty[id] = if part.grade == 1 then 100 else 0
end

local names: { string } = {}
for _, ready in ReadyBuilds.list do
	local build, name = ready.build, ready.name
	table.insert(names, name)
	local problems = BuildRules.problems(build, plenty)
	assert(#problems == 0, `{name}: {table.concat(problems, ", ")}`)
	problems = MechLayout.problems(build)
	assert(#problems == 0, `{name}: {table.concat(problems, ", ")}`)
	local spots = MechLayout.place(build)
	assert(MechLayout.grounded(build, spots) and not MechLayout.hanging(build, spots))
	assert(Brackets.of(BuildRules.power(build)) == "Rookie", `{name} is too strong for Rookie`)
	local stats = MechStats.of(build)
	assert(stats.weight <= stats.carry, `{name} weighs {stats.weight}, but carries {stats.carry}`)
	-- The archive reads it like any other build, and nothing gets lost or moved.
	local read = MechLayout.read(serde.decode("json", serde.encode("json", build)))
	assert(read and #read == #build, `{name} loses parts when it is read`)
	-- Every part has a mirror image of the same type on the other side, in the same paint.
	for index, placed in build do
		assert(placed.paint, `{name} isn't painted`)
		for _, color in placed.paint do
			local from = Paint.palette[color]
			assert(not from.level and not from.achievement, `A new player doesn't have {from.name}`)
		end
		local at = spots[index].position
		local mirrored = false
		for other, twin in build do
			local to = spots[other].position
			mirrored = mirrored
				or (
					twin.id == placed.id
					and math.abs(to.x + at.x) < 1e-6
					and math.abs(to.y - at.y) < 1e-6
					and math.abs(to.z - at.z) < 1e-6
				)
		end
		assert(mirrored, `{name}: {placed.id} at {at.x}, {at.y}, {at.z} has no twin`)
	end
end
assert(table.concat(names, " ") == "Buzzsaw Gorilla")

local buzzsaw, gorilla = ReadyBuilds.list[1].build, ReadyBuilds.list[2].build
local function count(build: BuildRules.Build, job: string): number
	local found = 0
	for _, placed in build do
		found += if Parts.jobs[placed.id] == job then 1 else 0
	end
	return found
end
local function weapons(build: BuildRules.Build): number
	local found = 0
	for _, placed in build do
		found += if Parts.list[placed.id].kind == "Weapon" then 1 else 0
	end
	return found
end
assert(count(buzzsaw, "Blade") >= 6 and weapons(buzzsaw) == count(buzzsaw, "Blade"), "Buzzsaw has only blades")
assert(count(buzzsaw, "Wheel") >= 4 and Archive.movesBy(buzzsaw, "Wheel"))
assert(count(gorilla, "Fist") == 4 and weapons(gorilla) == 4 and Archive.movesBy(gorilla, "Leg"))

-- Buzzsaw catches a car on the same wheels with its thrusters, survives longer than three first mechs, and has room
-- for a cloaking part in its bracket and on its wheels.
do
	local stats, cloak = MechStats.of(buzzsaw), Parts.list.JunkShield
	assert(stats.speed == Parts.list.JunkWheel.speed and stats.push.ahead >= 25, `Its thrusters add {stats.push.ahead}`)
	assert(
		stats.push.left == 0 and stats.push.right == 0 and stats.spin == 0,
		"Buzzsaw's thrusters push it to one side"
	)
	assert(stats.weight + cloak.weight <= stats.carry, "Buzzsaw can't carry one more part")
	assert(Brackets.of(BuildRules.power(buzzsaw) + 110) == "Rookie", "With a cloaking part it is too strong for Rookie")
	assert(BuildRules.power(buzzsaw) == 2290, `Buzzsaw has {BuildRules.power(buzzsaw)} Power`)
	local first = Damage.wholeHealth(Damage.new(StarterKit.build))
	assert(Damage.wholeHealth(Damage.new(buzzsaw)) >= 3 * first, "Buzzsaw is as weak as a first mech")
end

-- Gorilla outruns a walker on the same legs with its thrusters, and carries a cloaking part at full speed too.
do
	local stats = MechStats.of(gorilla)
	local walker = Parts.list.JunkLeg.speed
	assert(walker and stats.speed == walker and stats.push.ahead >= 40, `Gorilla's thrusters add {stats.push.ahead}`)
	assert(
		stats.push.left == 0 and stats.push.right == 0 and stats.spin == 0,
		"Gorilla's thrusters push it to one side"
	)
	assert(stats.weight + Parts.list.JunkShield.weight <= stats.carry, "Gorilla has no room for one more part")
	assert(BuildRules.power(gorilla) == 1500, `Gorilla has {BuildRules.power(gorilla)} Power`)
end

-- All blades reach past everything else in front, from a low car up to the chest of a mech on legs, without a gap that a
-- part of 20 studs fits through.
do
	local spots = MechLayout.place(buzzsaw)
	local rest: BuildRules.Build, restSpots: { MechLayout.Spot } = {}, {}
	for index, placed in buzzsaw do
		if Parts.jobs[placed.id] ~= "Blade" then
			table.insert(rest, placed)
			table.insert(restSpots, spots[index])
		end
	end
	local low = MechLayout.bounds(rest, restSpots)
	local ground = MechLayout.bounds(buzzsaw, spots).y
	local heights: { number } = {}
	for index, placed in buzzsaw do
		if Parts.jobs[placed.id] == "Blade" then
			local from = MechLayout.bounds({ placed }, { spots[index] })
			assert(from.z < low.z - 20, "A blade doesn't reach out in front")
			table.insert(heights, spots[index].position.y - ground)
		end
	end
	table.sort(heights)
	assert(heights[1] <= 30, `The lowest blade is {heights[1]} studs up, over a low car`)
	for index = 2, #heights do
		assert(heights[index] - heights[index - 1] <= 20, "The blades leave a gap")
	end
	-- The chest of the starter mech, the lowest block that isn't a leg, begins as high as its legs are long.
	local chest = Parts.list.JunkLeg.size[2]
	assert(heights[#heights] >= chest + 20, `The highest blade is only {heights[#heights]} studs up`)
end

-- Losing any one part leaves it at least half of its blades and two of three parts.
do
	local links = MechLayout.links(buzzsaw)
	for gone in buzzsaw do
		local seen: { [number]: boolean } = { [gone] = true }
		-- The biggest piece stays in the fight.
		local most, size = 0, 0
		for start in buzzsaw do
			if seen[start] then
				continue
			end
			seen[start] = true
			local piece, blades, at = { start }, 0, 1
			while piece[at] do
				blades += if Parts.jobs[buzzsaw[piece[at]].id] == "Blade" then 1 else 0
				for _, other in links[piece[at]] do
					if not seen[other] then
						seen[other] = true
						table.insert(piece, other)
					end
				end
				at += 1
			end
			if #piece > size then
				most, size = blades, #piece
			end
		end
		assert(most * 2 >= count(buzzsaw, "Blade"), `Without part {gone} only {most} blades are left`)
		assert(size * 3 >= #buzzsaw * 2, `Without part {gone} only {size} of {#buzzsaw} parts are left`)
	end
end

-- The archive lists start with them, also when the server has nothing to give.
for _, entries: unknown in { { { name = "Someone's build" } }, "The archive can't be reached" } do
	local listed = ReadyBuilds.listed(entries) :: { any }
	assert(#listed == if type(entries) == "table" then 3 else 2)
	for index, name in { "Buzzsaw", "Gorilla" } do
		local entry = listed[index]
		assert(entry.name == name and entry.ownerName == "Mechyard" and entry.copies == 0 and not entry.hidden)
		assert(Archive.readId(entry.id) and entry.build == ReadyBuilds.list[index].build)
	end
end

-- The tablet's requests, with data stores that are down.
local ask: any = {}
local asked: { string } = {}
local now = 0
local services: { [string]: any } = {
	Players = { PlayerRemoving = { Connect = function() end } },
	ReplicatedStorage = {
		Shared = {
			Archive = Archive,
			BuildRules = BuildRules,
			MechLayout = MechLayout,
			ReadyBuilds = ReadyBuilds,
		},
	},
}
local function store(name: string)
	return function()
		table.insert(asked, name)
		error("The data store is down")
	end
end
local Tablet = luau.load(fs.readFile("src/server/Remotes/Tablet.luau"), {
	environment = {
		game = {
			GetService = function(_, service)
				return services[service]
			end,
		},
		script = {
			Parent = {
				Parent = {
					PlayerData = {
						get = function()
							return {}
						end,
					},
					Showcase = {
						start = function() end,
						copy = store("copy"),
						report = store("report"),
						remove = store("remove"),
						uploads = store("uploads"),
					},
				},
			},
		},
		require = function(module)
			return module
		end,
		Instance = {
			new = function()
				return ask
			end,
		},
		os = {
			clock = function()
				now += 100
				return now
			end,
		},
		warn = function() end,
	},
})()
Tablet.start()
local player = { UserId = 5 }
for slot, ready in ReadyBuilds.list do
	local worked, answer = ask.OnServerInvoke(player, "copy", ReadyBuilds.OWNER, slot, ready.id)
	assert(worked and answer == ready.build, `Couldn't copy the {ready.name}`)
	assert(not ask.OnServerInvoke(player, "report", ReadyBuilds.OWNER, slot, ready.id), "It was reported")
	assert(not ask.OnServerInvoke(player, "remove", slot, ready.id), "It was removed")
end
assert(not ask.OnServerInvoke(player, "copy", ReadyBuilds.OWNER, 1, "nothing"))
-- A client sends only an ID. Anything else it sends is never taken for a build.
assert(not ask.OnServerInvoke(player, "copy", ReadyBuilds.OWNER, 1, ReadyBuilds.list[1].build))
assert(#asked == 0, `A ready-made build asked the data stores to {table.concat(asked, ", ")}`)
print("ok: two melee mechs that are valid and mirrored, listed first and copied without the data stores")
