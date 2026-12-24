--!strict
-- The two ready-made melee mechs, and how the archive offers them, with the real code for the tablet's requests.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local Archive = require("../src/shared/Archive")
local Brackets = require("../src/shared/Brackets")
local BuildRules = require("../src/shared/BuildRules")
local MechLayout = require("../src/shared/MechLayout")
local MechStats = require("../src/shared/MechStats")
local Paint = require("../src/shared/Paint")
local Parts = require("../src/shared/Parts")
local ReadyBuilds = require("../src/shared/ReadyBuilds")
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

-- The blades reach past everything else in front, on both sides, and over the top of the front edge.
do
	local spots = MechLayout.place(buzzsaw)
	local rest: BuildRules.Build, restSpots: { MechLayout.Spot } = {}, {}
	for index, placed in buzzsaw do
		if Parts.jobs[placed.id] ~= "Blade" then
			table.insert(rest, placed)
			table.insert(restSpots, spots[index])
		end
	end
	local low, high = MechLayout.bounds(rest, restSpots)
	local front, left, right, over = 0, 0, 0, 0
	for index, placed in buzzsaw do
		if Parts.jobs[placed.id] ~= "Blade" then
			continue
		end
		local from, to = MechLayout.bounds({ placed }, { spots[index] })
		front += if from.z < low.z then 1 else 0
		left += if from.x < low.x then 1 else 0
		right += if to.x > high.x then 1 else 0
		-- Above the middle of the front edge's blocks, and out past it.
		over += if from.z < low.z and spots[index].position.y > high.y - MechLayout.CELL then 1 else 0
	end
	assert(front >= 2 and left >= 1 and right >= 1 and over >= 1, `Blades: {front} {left} {right} {over}`)
end

-- Losing any one part takes at most one blade with it.
do
	local links = MechLayout.links(buzzsaw)
	for gone in buzzsaw do
		local seen: { [number]: boolean } = { [gone] = true }
		-- The biggest piece stays in the fight.
		local most = 0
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
			most = math.max(most, blades)
		end
		assert(count(buzzsaw, "Blade") - most <= 1, `Losing part {gone} takes several blades`)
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
