--!strict
-- A cheater can send any build the server's first check lets through, and a damaged save can hold one. Reading it must
-- never error, and what comes out must read the same again, or a player is locked out or their mech changes on its own.
local BotBuilds = require("../src/server/BotBuilds")
local BuildRules = require("../src/shared/BuildRules")
local MechLayout = require("../src/shared/MechLayout")
local StarterKit = require("../src/shared/StarterKit")

local function show(value: unknown): string
	if type(value) ~= "table" then
		return tostring(value)
	end
	local entries: { string } = {}
	for key, item in value :: { [unknown]: unknown } do
		table.insert(entries, `{tostring(key)}={show(item)}`)
	end
	table.sort(entries)
	return "{" .. table.concat(entries, ",") .. "}"
end

local function check(build: BuildRules.Build, name: string)
	if not BuildRules.read(build) then
		return
	end
	local worked, first = pcall(MechLayout.read, build)
	assert(worked, `{name}: {tostring(first)} from {show(build)}`)
	if first then
		assert(show(MechLayout.read(first)) == show(first), `{name} changes when read again: {show(build)}`)
	end
end

-- A part on the grid that lost its place, next to an armor plate.
check({
	{ id = "JunkFrame", cell = { x = -1, y = -1, z = 0 }, face = 1, grid = 10 },
	{ id = "JunkPlate", cell = { x = 1, y = 0, z = 0 }, face = 4 },
	{ id = "JunkFrame", parent = 1 },
}, "A part without a cell")
-- An older build where a plate and a fist hang from nothing, and parts hang from those.
check({
	{ id = "JunkFrame" },
	{ id = "JunkPlate", parent = 7, snap = 1 },
	{ id = "JunkFrame", parent = 1, snap = 99 },
}, "A plate that hangs from nothing")
check({
	{ id = "JunkFrame" },
	{ id = "JunkFist", parent = 1, snap = 3 },
	{ id = "JunkFrame", parent = 2, snap = 1 },
}, "A part on an arm")
-- A ring around an empty middle that is half a cell off it.
local ring: BuildRules.Build = { { id = "JunkCube", cell = { x = -2, y = 0, z = -2 }, face = 1, grid = 10 } }
for x = -2, 2 do
	for z = -2, 2 do
		if (math.abs(x) == 2 or math.abs(z) == 2) and not (x == -2 and z == -2) then
			table.insert(ring, { id = "JunkCube", cell = { x = x, y = 0, z = z }, face = 4 })
		end
	end
end
check(ring, "A hollow mech half a cell off the middle")

-- Real mechs, damaged at random. The same seed every run.
local state = 12345
local function roll(most: number): number
	state = state * 48271 % 2147483647
	return state % most + 1
end
local function pick<T>(list: { T }): T
	return list[roll(#list)]
end

local IDS = {
	"JunkFrame",
	"JunkCube",
	"JunkRod",
	"JunkLeg",
	"JunkWheel",
	"JunkHoverPad",
	"JunkRotor",
	"JunkCannon",
	"JunkFist",
	"JunkPlate",
	"JunkCpu",
	"JunkBeam",
	"JunkHinge",
	"JunkArm",
	"JunkTail",
	"HeavyGodFrame2",
	"GoneFromTheGame",
}
local sources: { BuildRules.Build } = { StarterKit.build }
for _, build in BotBuilds.list do
	table.insert(sources, build :: any)
end

local function copy(build: BuildRules.Build): BuildRules.Build
	local result: BuildRules.Build = {}
	for index, placed in build do
		result[index] = table.clone(placed)
	end
	return result
end

local function damage(build: BuildRules.Build)
	local index = roll(#build)
	local placed = build[index]
	local way = roll(14)
	if way == 1 then
		placed.parent = pick({ index, index + 1, #build + 5, 0, -1, 1.5, 0 / 0, roll(#build) })
	elseif way == 2 then
		placed.parent = nil
	elseif way == 3 then
		placed.snap = pick({ 0, -1, 1.5, 99, 0 / 0, roll(8) })
	elseif way == 4 then
		placed.cell = nil
	elseif way == 5 then
		placed.face = nil
	elseif way == 6 then
		placed.face = roll(6)
	elseif way == 7 then
		placed.cell = { x = roll(49) - 25, y = roll(49) - 25, z = roll(49) - 25 }
	elseif way == 8 then
		build[1].grid = nil
	elseif way == 9 then
		placed.cell = build[roll(#build)].cell
	elseif way == 10 then
		placed.id = pick(IDS)
	elseif way == 11 then
		placed.turn = roll(3)
		placed.paint, placed.finish = { 1, 2, 3, 4 }, 1
	elseif way == 12 and #build > 1 then
		table.remove(build, index)
	elseif way == 13 then
		table.insert(build, roll(#build), table.clone(placed))
	elseif way == 14 then
		-- An older build, which hangs from snaps.
		for at, part in build do
			part.cell, part.face, part.grid = nil, nil, nil
			part.parent = if at > 1 then part.parent or roll(at - 1) else nil
			part.snap = if at > 1 then roll(6) else nil
		end
	end
end

for round = 1, 350 do
	local build = copy(pick(sources))
	for _ = 1, roll(6) do
		damage(build)
	end
	check(build, `Damaged mech {round}`)
end

print("ok: damaged builds never error, and read the same again")
