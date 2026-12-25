--!strict
-- Changes to a build while a player edits it. Each one returns a new build and leaves the old one alone.
local BuildRules = require("./BuildRules")
local MechLayout = require("./MechLayout")
local Paint = require("./Paint")
local Parts = require("./Parts")

local BuildEdit = {}

-- Where a part goes on the grid: the cell it starts in, the side of the part that sits on what is below it, and the half
-- cells it is moved by, as in `Placed`.
export type Snap = { cell: MechLayout.Cell, face: number, half: number? }
-- What the player points at: the free cell next to a side of the mech, that side, and the exact point on it. Without a
-- point, it is the middle of the cell.
export type Aim = { cell: MechLayout.Cell, face: number, point: MechLayout.Vec? }

-- Puts a build in order from its first block outward. Parts that aren't joined to the main piece of the mech stay where
-- they are, at the end of the list and without a parent, as Robocraft's garage kept cubes that weren't connected.
local function arrange(build: BuildRules.Build): BuildRules.Build
	local arranged, left = MechLayout.tidy(build)
	if left == 0 then
		return arranged
	end
	local each = MechLayout.cells(build)
	local room = MechLayout.roomOf((MechLayout.cells(arranged)))
	for index, placed in build do
		if MechLayout.isFree(room, each[index]) then
			local alone = table.clone(placed)
			alone.parent, alone.grid = nil, nil
			table.insert(arranged, alone)
		end
	end
	return arranged
end

-- The parts that nothing joins to the main piece of the mech, by their places in the build. They have to be joined
-- again before the mech can use them, and saving leaves them out.
function BuildEdit.loose(build: BuildRules.Build): { [number]: boolean }
	local loose: { [number]: boolean } = {}
	for index, placed in build do
		if index > 1 and not placed.parent then
			loose[index] = true
		end
	end
	return loose
end

-- The build as it gets saved: without its loose parts, and around the middle. The same build if neither changes it.
function BuildEdit.joined(build: BuildRules.Build): BuildRules.Build
	return MechLayout.center(if next(BuildEdit.loose(build)) then (MechLayout.tidy(build)) else build)
end

-- Adds part `id` at `at`, spun `turn` quarter turns around the side it sits on.
function BuildEdit.add(build: BuildRules.Build, id: string, at: Snap, turn: number?): BuildRules.Build
	local changed = table.clone(build)
	local turns = (turn or 0) % 4
	table.insert(changed, {
		id = id,
		cell = table.clone(at.cell),
		face = at.face,
		turn = if turns ~= 0 then turns else nil,
		half = at.half,
	})
	return arrange(changed)
end

-- Removes one part. What it held stays in place, loose. The last part that others can go on stays, or nothing could be
-- built any more.
-- `also` is a second part to take off at the same time, such as its mirror image.
function BuildEdit.remove(build: BuildRules.Build, index: number, also: number?): BuildRules.Build
	local changed: BuildRules.Build = {}
	local holds = false
	for old, placed in build do
		if old ~= index and old ~= also then
			table.insert(changed, placed)
			holds = holds or MechLayout.holds(placed.id)
		end
	end
	return if holds then arrange(changed) else build
end

-- Colors one channel of one part.
function BuildEdit.paint(build: BuildRules.Build, index: number, channel: number, color: number): BuildRules.Build
	local changed = table.clone(build)
	local part = table.clone(build[index])
	local coat = if part.paint then table.clone(part.paint) else table.create(#Paint.CHANNELS, 0)
	coat[channel] = color
	part.paint = coat
	changed[index] = part
	return changed
end

function BuildEdit.paintAll(build: BuildRules.Build, channel: number, color: number): BuildRules.Build
	local changed = build
	for index in build do
		changed = BuildEdit.paint(changed, index, channel, color)
	end
	return changed
end

-- Gives one part all its colors at once.
function BuildEdit.coat(build: BuildRules.Build, index: number, coat: { number }): BuildRules.Build
	local changed = table.clone(build)
	local part = table.clone(build[index])
	part.paint = table.clone(coat)
	changed[index] = part
	return changed
end

function BuildEdit.coatAll(build: BuildRules.Build, coat: { number }): BuildRules.Build
	local changed = build
	for index in build do
		changed = BuildEdit.coat(changed, index, coat)
	end
	return changed
end

-- Gives one part its own colors and finish back.
function BuildEdit.reset(build: BuildRules.Build, index: number): BuildRules.Build
	local changed = table.clone(build)
	local part = table.clone(build[index])
	part.paint, part.finish = nil, nil
	changed[index] = part
	return changed
end

function BuildEdit.resetAll(build: BuildRules.Build): BuildRules.Build
	local changed = build
	for index in build do
		changed = BuildEdit.reset(changed, index)
	end
	return changed
end

-- Gives one part a finish. 0 takes it off.
function BuildEdit.finish(build: BuildRules.Build, index: number, finish: number): BuildRules.Build
	local changed = table.clone(build)
	local part = table.clone(build[index])
	part.finish = finish
	changed[index] = part
	return changed
end

function BuildEdit.finishAll(build: BuildRules.Build, finish: number): BuildRules.Build
	local changed = build
	for index in build do
		changed = BuildEdit.finish(changed, index, finish)
	end
	return changed
end

-- Two points closer than this are the same point.
local SAME = 0.01

local function distance(a: MechLayout.Vec, b: MechLayout.Vec): number
	return math.sqrt((a.x - b.x) ^ 2 + (a.y - b.y) ^ 2 + (a.z - b.z) ^ 2)
end

-- The mirror runs from front to back. `line` moves it sideways in half cells, as [ and ] do in Robocraft: 0 is the
-- middle of the grid, 1 the middle of the cell to the right of it, 2 the side of that cell.
local HALF = MechLayout.CELL / 2

-- The side of a block that faces the ground, see `BuildRules.FACES`.
local UNDER = assert(table.find(BuildRules.FACES, "Bottom"), "Blocks need a side that faces the ground")

-- The same direction on the other side of the mirror.
local function mirrored(v: MechLayout.Vec): MechLayout.Vec
	return { x = -v.x, y = v.y, z = v.z }
end

-- The same point on the other side of the mirror.
local function across(v: MechLayout.Vec, line: number?): MechLayout.Vec
	return { x = 2 * HALF * (line or 0) - v.x, y = v.y, z = v.z }
end

local function dot(a: MechLayout.Vec, b: MechLayout.Vec): number
	return a.x * b.x + a.y * b.y + a.z * b.z
end

local PAST_EDGE = "That is past the edge of the building space"

-- What the player points at with `point` on part `index`, on the side whose outward direction is `normal`: the cell next
-- to that side, like a new cube in Robocraft. A thin part such as a ram plate fills only part of
-- its cell, so the new part goes past the whole cell, never into it. Nothing off the grid, and then also why.
function BuildEdit.targetAt(
	build: BuildRules.Build,
	index: number,
	point: MechLayout.Vec,
	normal: MechLayout.Vec
): (Aim?, string?)
	local face = MechLayout.faceAlong(normal)
	local out = MechLayout.faceOut(face)
	local each, taken = MechLayout.cells(build)
	-- The cell of the part just inside the side that was pointed at.
	local inside = MechLayout.cellAt({ x = point.x - out.x, y = point.y - out.y, z = point.z - out.z })
	if taken[MechLayout.cellKey(inside)] ~= index then
		-- The point is on the part, but its middle may lie in a cell of the part next to it. Take the nearest one.
		local best, bestDistance = nil, math.huge
		for _, c in each[index] or {} do
			local away = distance(MechLayout.cellMiddle(c), point)
			if away < bestDistance then
				best, bestDistance = c, away
			end
		end
		if not best then
			return nil, nil
		end
		inside = MechLayout.cellAt(MechLayout.cellMiddle(best))
	end
	local cell = { x = inside.x + out.x, y = inside.y + out.y, z = inside.z + out.z }
	while taken[MechLayout.cellKey(cell)] == index do
		cell = { x = cell.x + out.x, y = cell.y + out.y, z = cell.z + out.z }
	end
	local limit = BuildRules.MAX_CELL
	if math.abs(cell.x) > limit or math.abs(cell.y) > limit or math.abs(cell.z) > limit then
		return nil, PAST_EDGE
	end
	return { cell = cell, face = face, point = point }, nil
end

-- The block that part `index` hangs from by its side `face`, nearest to `point`, and the cell of it that the part is on.
local function hungOn(
	build: BuildRules.Build,
	index: number,
	face: number,
	point: MechLayout.Vec
): (number?, MechLayout.Cell?)
	local out = MechLayout.faceOut(face)
	local each, taken = MechLayout.cells(build)
	local best: number?, on: MechLayout.Cell?, bestDistance = nil, nil, math.huge
	for _, c in each[index] do
		for _, whole in MechLayout.reached({ x = c.x - out.x, y = c.y - out.y, z = c.z - out.z }) do
			local block = taken[MechLayout.cellKey(whole)]
			local away = distance(MechLayout.cellMiddle(whole), point)
			if block and away < bestDistance and MechLayout.holdsToward(build, block, out) then
				best, on, bestDistance = block, whole, away
			end
		end
	end
	return best, on
end

-- What a click there aims part `id` at.
--
-- A leg, a wheel, a track or a pad can't go on one of those, and a red copy sticking out of one tells nobody anything.
-- So pointing at one with another in hand counts as pointing at the block it hangs from, on the side it hangs on, or
-- on the side pointed at if `id` can't go there.
--
-- A part that only goes underneath, such as a track or a two-legged leg, goes under the blocks that are pointed at,
-- from whichever side: nobody can point at the underside of a mech that lies on the floor.
function BuildEdit.aimAt(
	build: BuildRules.Build,
	id: string,
	index: number,
	point: MechLayout.Vec,
	normal: MechLayout.Vec
): (Aim?, string?)
	local pointed, face = build[index].id, build[index].face
	-- Legs, wheels, tracks and pads hold nothing.
	local isHung = not MechLayout.holds(pointed) and Parts.list[pointed].kind == "Movement"
	if isHung and face and Parts.list[id].kind == "Movement" then
		local spot = MechLayout.place(build)[index].position
		local block, on = hungOn(build, index, face, spot)
		if block and on then
			local middle = MechLayout.cellMiddle(on)
			-- On the side it hangs on, the copy goes right where this part is.
			local toward = spot
			if not (MechLayout.goesOn(id, face) or MechLayout.goesOn(id, UNDER)) then
				face, toward = MechLayout.faceAlong(normal), middle
			end
			local out = MechLayout.faceOut(face)
			for _, axis in { "x", "y", "z" } do
				local along = MechLayout.component(out, axis)
				if along ~= 0 then
					toward = MechLayout.with(toward, axis, MechLayout.component(middle, axis) + along * HALF)
				end
			end
			return BuildEdit.aimAt(build, id, block, toward, out)
		end
	end
	local aim, why = BuildEdit.targetAt(build, index, point, normal)
	if not aim or MechLayout.goesOn(id, aim.face) or not MechLayout.goesOn(id, UNDER) then
		return aim, why
	end
	if not MechLayout.holds(build[index].id) then
		return aim, why
	end
	local _, taken = MechLayout.cells(build)
	local out = MechLayout.faceOut(aim.face)
	local cell = { x = aim.cell.x - out.x, y = aim.cell.y - out.y, z = aim.cell.z - out.z }
	local middle = MechLayout.cellMiddle(cell)
	-- Down through the blocks that stand on each other, to the lowest one.
	local below: number? = index
	while below and MechLayout.holds(build[below].id) do
		cell = { x = cell.x, y = cell.y - 1, z = cell.z }
		below = taken[MechLayout.cellKey(cell)]
	end
	if math.abs(cell.y) > BuildRules.MAX_CELL then
		return nil, PAST_EDGE
	end
	return {
		cell = cell,
		face = UNDER,
		-- Where along the block it was pointed at still counts, but not that it was on its front or its left.
		point = {
			x = if out.x == 0 then point.x else middle.x,
			y = MechLayout.cellMiddle(cell).y + MechLayout.CELL / 2,
			z = if out.z == 0 then point.z else middle.z,
		},
	},
		nil
end

-- How much closer the middle of a block counts than anything else on it, in studs. So pointing anywhere near the middle
-- puts a part exactly there, and only pointing right at an edge puts it on the line between two blocks.
local PULL = 2
-- Between two places as good, the one where the part would start in the cell that is pointed at.
local TIE = 1e-3

type Middle = { at: number, away: number }

-- Where the middle of a part can go along one axis: on the middle of the block below, on the middle of the cell the
-- player points at, or on the line to a cell next to it that also holds parts. A body block stays on whole cells, so one
-- that is two cells wide always has its middle on a line, also past an edge. `start` is where the middle would be if the
-- part started in the cell pointed at. With `slides`, it is every place where the part still covers that cell.
local function middles(
	build: BuildRules.Build,
	spots: { MechLayout.Spot },
	taken: { [string]: number },
	id: string,
	aim: Aim,
	axis: string,
	start: number,
	slides: boolean
): { Middle }
	local out = MechLayout.faceOut(aim.face)
	local under = { x = aim.cell.x - out.x, y = aim.cell.y - out.y, z = aim.cell.z - out.z }
	local middle = MechLayout.component(MechLayout.cellMiddle(aim.cell), axis)
	local point = if aim.point then MechLayout.component(aim.point, axis) else middle
	local isBody = MechLayout.holds(id)
	-- A body block that is an even number of cells wide has its middle on a line.
	local onLines = isBody and math.abs(start - middle) % MechLayout.CELL > 0.01
	local block = taken[MechLayout.cellKey(under)]
	local center = if block then MechLayout.component(spots[block].position, axis) else middle
	local found: { Middle } = {}
	local function offer(at: number)
		local pull = if math.abs(at - center) < SAME then PULL else 0
		table.insert(found, { at = at, away = math.abs(at - point) - pull + math.abs(at - start) * TIE })
	end
	if slides then
		local reach = math.round(math.abs(start - middle) / HALF)
		for step = -reach, reach, if isBody then 2 else 1 do
			offer(middle + step * HALF)
		end
		return found
	end
	if not onLines then
		offer(middle)
	end
	for _, side in if isBody and not onLines then {} else { -1, 1 } do
		local beside = MechLayout.with(under, axis, MechLayout.component(under, axis) + side)
		local next = taken[MechLayout.cellKey(beside)]
		if onLines or (next and MechLayout.holdsToward(build, next, out)) then
			offer(middle + side * MechLayout.CELL / 2)
		end
	end
	return found
end

-- Whether something in the mech holds a part that sits there.
local function isHeld(
	build: BuildRules.Build,
	taken: { [string]: number },
	id: string,
	spot: MechLayout.Spot,
	cells: { MechLayout.Cell },
	face: number
): boolean
	local out = MechLayout.faceOut(face)
	for _, c in MechLayout.under(id, spot, cells, face) do
		local below = taken[MechLayout.cellKey(c)]
		if below and MechLayout.holdsToward(build, below, out) then
			return true
		end
	end
	return false
end

-- Where a part goes when the player points at `aim`: with the middle of its mount where they point, as near as `middles`
-- allows. Justin asked on 2026-12-24 for parts to end up centered where they are placed. If another part is in the way
-- there, the nearest other place wins, first of those and then of all that still cover that cell. With `on`, only places
-- from `middles` with the middle of the part at this x count.
local function settle(
	build: BuildRules.Build,
	spots: { MechLayout.Spot },
	taken: { [string]: number },
	room: MechLayout.Room,
	id: string,
	aim: Aim,
	turn: number,
	on: number?
): Snap?
	local first = MechLayout.gridSpot(id, aim.cell, aim.face, turn).position
	local mount = MechLayout.mountOf(id, aim.cell, aim.face, turn)
	local out = MechLayout.faceOut(aim.face)
	type Option = { goal: MechLayout.Vec, away: number }
	local best: Snap? = nil
	for _, slides in if on then { false } else { false, true } do
		local options: { Option } = { { goal = first, away = 0 } }
		for _, axis in { "x", "y", "z" } do
			if MechLayout.component(out, axis) ~= 0 then
				continue
			end
			local rest = MechLayout.component(mount, axis)
			local off = MechLayout.component(first, axis) - rest
			local wider: { Option } = {}
			for _, middle in middles(build, spots, taken, id, aim, axis, rest, slides) do
				for _, option in options do
					local goal = MechLayout.with(option.goal, axis, middle.at + off)
					table.insert(wider, { goal = goal, away = option.away + middle.away })
				end
			end
			options = wider
		end
		table.sort(options, function(a: Option, b: Option): boolean
			return a.away < b.away
		end)
		for _, option in options do
			if on and math.abs(option.goal.x - on) > SAME then
				continue
			end
			local cell, half = MechLayout.startAt(id, aim.cell, aim.face, turn, option.goal)
			local at: Snap = { cell = cell, face = aim.face, half = half }
			local spot, cells = MechLayout.gridSpot(id, cell, aim.face, turn, nil, half)
			if MechLayout.isFree(room, cells) and isHeld(build, taken, id, spot, cells, aim.face) then
				return at
			end
			best = best or at
		end
	end
	return best
end

-- The spot on the other side of the mirror that mirrors `at`. Nothing for a cell on the mirror, which is its own image.
function BuildEdit.mirrorSnap(at: Snap, line: number?): Snap?
	-- Cell k reaches from k to k + 1 cells, so its mirror image is the cell `line` - k - 1.
	local x = (line or 0) - at.cell.x - 1
	if x == at.cell.x and at.face ~= 3 and at.face ~= 4 then
		return nil
	end
	local face = if at.face == 3 then 4 elseif at.face == 4 then 3 else at.face
	return { cell = { x = x, y = at.cell.y, z = at.cell.z }, face = face }
end

-- How to turn a part on the mirrored spot so it looks like the mirror image of the first one, and the spot it goes
-- on. A part can't be flipped inside out, so one side has to give: its front and back match first, then its top and
-- bottom. The twin starts where its cells cover the mirror image of the first part's.
function BuildEdit.mirrorTurn(id: string, at: Snap, turn: number, twin: Snap, line: number?): (number, Snap)
	local first = MechLayout.gridSpot(id, at.cell, at.face, turn, nil, at.half)
	local target = across(first.position, line)
	local best, bestAt, bestScore = 0, twin, -math.huge
	for turns = 0, 3 do
		if MechLayout.turned(id, twin.face, turns) ~= turns then
			continue
		end
		local cell, half = MechLayout.startAt(id, twin.cell, twin.face, turns, target)
		local at2: Snap = { cell = cell, face = twin.face, half = half }
		local spot = MechLayout.gridSpot(id, cell, twin.face, turns, nil, half)
		local score = 4 * dot(spot.back, mirrored(first.back))
			+ 2 * dot(spot.up, mirrored(first.up))
			+ dot(spot.right, mirrored(first.right))
			-- A turn that also lands it on the mirrored spot wins over one that only looks right.
			+ (if distance(spot.position, target) < SAME then 16 else 0)
		if score > bestScore then
			best, bestAt, bestScore = turns, at2, score
		end
	end
	return best, bestAt
end

-- The part that mirrors part `index`: the same kind of part at the same place on the other side. Nothing for a part
-- in the middle or one without a match.
function BuildEdit.twin(build: BuildRules.Build, spots: { MechLayout.Spot }, index: number, line: number?): number?
	local point = across(spots[index].position, line)
	if distance(point, spots[index].position) < SAME then
		return nil
	end
	for other, placed in build do
		if other ~= index and placed.id == build[index].id and distance(spots[other].position, point) < SAME then
			return other
		end
	end
	return nil
end

-- Where the mirror runs when it goes on, in half cells right of the middle of the grid: where the most parts face one
-- like them. Among several such places it is the one nearest to the middle of the mech.
function BuildEdit.middle(build: BuildRules.Build, spots: { MechLayout.Spot }): number
	-- Places are told apart to a quarter of a stud.
	local function key(id: string, at: MechLayout.Vec): string
		return `{id} {math.round(4 * at.x)} {math.round(4 * at.y)} {math.round(4 * at.z)}`
	end
	local taken: { [string]: boolean } = {}
	local left, right = math.huge, -math.huge
	for index, spot in spots do
		taken[key(build[index].id, spot.position)] = true
		left = math.min(left, spot.position.x)
		right = math.max(right, spot.position.x)
	end
	local best, most, nearest = 0, 0, math.huge
	for line = math.floor(left / HALF), math.ceil(right / HALF) do
		local matches = 0
		for index, spot in spots do
			matches += if taken[key(build[index].id, across(spot.position, line))] then 1 else 0
		end
		local off = math.abs(line * HALF - (left + right) / 2)
		if matches > most or (matches == most and off < nearest) then
			best, most, nearest = line, matches, off
		end
	end
	return best
end

-- One part the player is about to add. `blocked` says why it can't go there, and is missing when it can.
export type Step = { at: Snap, turn: number, spot: MechLayout.Spot, blocked: string? }

local IN_THE_WAY = "Another part is in the way"
-- The most half cells that two parts have to move apart. The widest part is well under 10 cells.
local WIDEST = 20

local function blocked(
	build: BuildRules.Build,
	spots: { MechLayout.Spot },
	taken: { [string]: number },
	room: MechLayout.Room,
	id: string,
	at: Snap,
	turn: number,
	owned: { [string]: number }
): string?
	if BuildRules.partCount(build) + (Parts.list[id].counts or 1) > BuildRules.MAX_PARTS then
		return `A mech can have at most {BuildRules.MAX_PARTS} parts`
	end
	local used = 0
	for _, placed in build do
		used += if placed.id == id then 1 else 0
	end
	if used >= BuildRules.have(owned, id) then
		return `No {Parts.list[id].name} left`
	end
	if not MechLayout.goesOn(id, at.face) then
		local part = Parts.list[id]
		if part.kind ~= "Movement" then
			return "Arms go on the left or right side of a mech"
		end
		if part.lifts then
			return if part.mount == "Bottom"
				then "Rotors only go on top of a block"
				else "Wings only go on the left or right side of a block"
		end
		return `It has to reach the ground. Put it {if part.mount == "Top" then "under" else "on the side of"} a block`
	end
	local spot, cells = MechLayout.gridSpot(id, at.cell, at.face, turn, nil, at.half)
	if not MechLayout.isFree(room, cells) then
		return IN_THE_WAY
	end
	if not isHeld(build, taken, id, spot, cells, at.face) then
		return "Nothing holds it there. Put it on a square side of a cube or a frame"
	end
	local bigger, biggerSpots = table.clone(build), table.clone(spots)
	table.insert(bigger, { id = id })
	table.insert(biggerSpots, spot)
	local low, high = MechLayout.bounds(bigger, biggerSpots)
	-- A save can't hold a cell further out than that.
	local farthest = math.max(math.abs(at.cell.x), math.abs(at.cell.y), math.abs(at.cell.z))
	if
		math.max(high.x - low.x, high.y - low.y, high.z - low.z) > MechLayout.MAX_SIZE
		or farthest > BuildRules.MAX_CELL
	then
		return `That makes the mech bigger than {MechLayout.MAX_SIZE} studs`
	end
	return nil
end

-- What the builder says when only the mirrored part can't go on, from why it can't. Only the first letter goes down,
-- so names and later sentences keep their capitals.
function BuildEdit.mirrorHint(why: string): string
	return `The mirrored side is left out: {string.lower(string.sub(why, 1, 1))}{string.sub(why, 2)}`
end

-- The quarter turns part `id` gets on side number `face` when the player has turned it `turns` times. A gun that would
-- point backward there, such as a cannon on the left or a mortar under a mech, starts half a turn further, so it points
-- forward right away. It then turns the other way around, so it points up after one turn on the left as on the right.
-- Asking again with the answer gives `turns` back, for picking up a placed part.
function BuildEdit.turnOn(id: string, face: number, turns: number): number
	local isBackward = Parts.list[id].gun ~= nil
		and MechLayout.gridSpot(id, { x = 0, y = 0, z = 0 }, face, 0).back.z == -1
	return if isBackward then (2 - turns) % 4 else turns
end

-- Adding part `id` at `at` and its twin on the other side of the mirror. The twin is checked against the mech with the first
-- part already on it. Also whether the two are in each other's way.
local function pair(
	build: BuildRules.Build,
	spots: { MechLayout.Spot },
	taken: { [string]: number },
	room: MechLayout.Room,
	id: string,
	at: Snap,
	turn: number,
	owned: { [string]: number },
	line: number?
): ({ Step }, boolean)
	local spot, cells = MechLayout.gridSpot(id, at.cell, at.face, turn, nil, at.half)
	local why = blocked(build, spots, taken, room, id, at, turn, owned)
	local first: Step = { at = at, turn = turn, spot = spot, blocked = why }
	-- A part can start in a cell on the mirror and still be off to one side.
	local twinTurn, twin = BuildEdit.mirrorTurn(id, at, turn, BuildEdit.mirrorSnap(at, line) or at, line)
	local twinSpot, twinCells = MechLayout.gridSpot(id, twin.cell, twin.face, twinTurn, nil, twin.half)
	-- A part in the middle that reaches across it is its own mirror image.
	if distance(twinSpot.position, spot.position) < SAME then
		return { first }, false
	end
	local second: Step = { at = twin, turn = twinTurn, spot = twinSpot }
	if first.blocked then
		second.blocked = blocked(build, spots, taken, room, id, twin, twinTurn, owned)
		return { first, second }, false
	elseif not MechLayout.isFree(MechLayout.roomOf({ cells }), twinCells) then
		second.blocked = IN_THE_WAY
		return { first, second }, true
	end
	local after, afterSpots = table.clone(build), table.clone(spots)
	table.insert(after, { id = id, cell = at.cell, face = at.face, turn = turn, half = at.half })
	table.insert(afterSpots, spot)
	second.blocked = blocked(after, afterSpots, taken, room, id, twin, twinTurn, owned)
	return { first, second }, false
end

-- What adding part `id` where the player points would do, turned `turns` times by them: one step, or two with the mirror
-- on and a free spot on the other side.
function BuildEdit.plan(
	build: BuildRules.Build,
	spots: { MechLayout.Spot },
	id: string,
	aim: Aim,
	turns: number,
	mirror: boolean,
	owned: { [string]: number },
	line: number?
): { Step }
	local turn = MechLayout.turned(id, aim.face, BuildEdit.turnOn(id, aim.face, turns))
	local each, taken = MechLayout.cells(build)
	local room = MechLayout.roomOf(each)
	local at = settle(build, spots, taken, room, id, aim, turn) :: Snap
	if not mirror then
		local spot = MechLayout.gridSpot(id, at.cell, at.face, turn, nil, at.half)
		return {
			{ at = at, turn = turn, spot = spot, blocked = blocked(build, spots, taken, room, id, at, turn, owned) },
		}
	end
	local steps, isTight = pair(build, spots, taken, room, id, at, turn, owned, line)
	if not isTight or MechLayout.faceOut(aim.face).x ~= 0 then
		return steps
	end
	-- So near the mirror that the two don't fit next to each other. They move apart until they do.
	local from, middle = steps[1].spot.position, HALF * (line or 0)
	local side = if from.x < middle then -1 else 1
	for step = 1, WIDEST do
		local goal = MechLayout.with(from, "x", from.x + side * HALF * step)
		local cell, half = MechLayout.startAt(id, aim.cell, aim.face, turn, goal)
		local apart, isStillTight =
			pair(build, spots, taken, room, id, { cell = cell, face = aim.face, half = half }, turn, owned, line)
		if not isStillTight then
			if #apart == 2 and not apart[1].blocked and not apart[2].blocked then
				return apart
			end
			break
		end
	end
	-- Without room for two, one goes right on the mirror, if both sides hold it there.
	local alone = settle(build, spots, taken, room, id, aim, turn, middle)
	if alone then
		local single = pair(build, spots, taken, room, id, alone, turn, owned, line)
		if #single == 1 and not single[1].blocked then
			return single
		end
	end
	return steps
end

-- Why a plan adds nothing at all. Nothing if at least one of its parts can go on.
function BuildEdit.refusal(steps: { Step }): string?
	for _, step in steps do
		if not step.blocked then
			return nil
		end
	end
	return if steps[1] then steps[1].blocked else nil
end

-- Adds every step of a plan that isn't blocked.
function BuildEdit.commit(build: BuildRules.Build, id: string, steps: { Step }): BuildRules.Build
	local changed = build
	for _, step in steps do
		if not step.blocked then
			changed = BuildEdit.add(changed, id, step.at, step.turn)
		end
	end
	return changed
end

-- How far a sweep may run two parts into each other, in studs. Guns and legs 12 studs wide still go on every cube of 10,
-- because a stud on each side hardly shows.
local CLOSE = 2.5

-- Whether two parts reach into each other by more than a sweep may leave, going by their sizes in the part list.
local function overlap(id: string, spot: MechLayout.Spot, other: string, otherSpot: MechLayout.Spot): boolean
	local size, otherSize = Parts.list[id].size, Parts.list[other].size
	for _, axis in { "x", "y", "z" } do
		local function along(v: MechLayout.Vec): number
			return math.abs(MechLayout.component(v, axis))
		end
		local reach = along(spot.right) * size[1] + along(spot.up) * size[2] + along(spot.back) * size[3]
		reach += along(otherSpot.right) * otherSize[1]
		reach += along(otherSpot.up) * otherSize[2] + along(otherSpot.back) * otherSize[3]
		local apart = MechLayout.component(spot.position, axis) - MechLayout.component(otherSpot.position, axis)
		if math.abs(apart) >= reach / 2 - CLOSE then
			return false
		end
	end
	return true
end

-- Whether a sweep has to leave this plan out. Cells count whole, but some parts are much wider than theirs, such as a
-- track of 14 studs on cubes 10 apart, so a sweep would run them into each other. A click still puts one there, because
-- a player may want them that close. Blocks fill their cells exactly, so they always go on.
function BuildEdit.crowded(build: BuildRules.Build, spots: { MechLayout.Spot }, id: string, steps: { Step }): boolean
	if MechLayout.holds(id) then
		return false
	end
	for place, step in steps do
		for index, placed in build do
			if not MechLayout.holds(placed.id) and overlap(id, step.spot, placed.id, spots[index]) then
				return true
			end
		end
		-- With the mirror on, the two sides can reach into each other.
		for before = 1, place - 1 do
			if overlap(id, step.spot, id, steps[before].spot) then
				return true
			end
		end
	end
	return false
end

return BuildEdit
