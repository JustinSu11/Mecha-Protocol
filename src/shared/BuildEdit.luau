--!strict
-- Changes to a build while a player edits it. Each one returns a new build and leaves the old one alone.
local BuildRules = require("./BuildRules")
local MechLayout = require("./MechLayout")
local Paint = require("./Paint")
local Parts = require("./Parts")

local BuildEdit = {}

-- Where a part goes on the grid: a cell, and the side of the part that sits on what is below it.
export type Snap = MechLayout.Target

-- Puts a build in order from its first block outward. Parts that aren't joined to the main piece of the mech stay where
-- they are, at the end of the list and without a parent, as Robocraft's garage kept cubes that weren't connected.
local function arrange(build: BuildRules.Build): BuildRules.Build
	local arranged, left = MechLayout.tidy(build)
	if left == 0 then
		return arranged
	end
	local _, taken = MechLayout.cells(arranged)
	for _, placed in build do
		if placed.cell and not taken[MechLayout.cellKey(placed.cell)] then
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

-- Where a part goes when the player points at `point` on part `index`, on the side whose outward direction is
-- `normal`: the cell next to that side, like a new cube in Robocraft. A thin part such as a ram plate fills only part of
-- its cell, so the new part goes past the whole cell, never into it. Nothing off the grid, and then also why.
function BuildEdit.targetAt(
	build: BuildRules.Build,
	index: number,
	point: MechLayout.Vec,
	normal: MechLayout.Vec
): (Snap?, string?)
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
		inside = best
	end
	local cell = { x = inside.x + out.x, y = inside.y + out.y, z = inside.z + out.z }
	while taken[MechLayout.cellKey(cell)] == index do
		cell = { x = cell.x + out.x, y = cell.y + out.y, z = cell.z + out.z }
	end
	local limit = BuildRules.MAX_CELL
	if math.abs(cell.x) > limit or math.abs(cell.y) > limit or math.abs(cell.z) > limit then
		return nil, "That is past the edge of the building space"
	end
	return { cell = cell, face = face }
end

-- The spot on the other side of the mirror that mirrors `at`. Nothing for one on the mirror, which is its own image.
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
-- bottom. A part wider than one cell grows toward its own right, top or front, which the twin can't mirror, so the twin
-- moves across the side it sits on until it covers the mirror image of the first part's cells.
function BuildEdit.mirrorTurn(id: string, at: Snap, turn: number, twin: Snap, line: number?): (number, Snap)
	local first = MechLayout.gridSpot(id, at.cell, at.face, turn)
	local target = across(first.position, line)
	local best, bestAt, bestScore = 0, twin, -math.huge
	for turns = 0, 3 do
		if MechLayout.turned(id, twin.face, turns) ~= turns then
			continue
		end
		local spot = MechLayout.gridSpot(id, twin.cell, twin.face, turns)
		local at2 = twin
		local function shift(axis: number): number
			return math.floor(axis / MechLayout.CELL + 0.5)
		end
		local dx = shift(target.x - spot.position.x)
		local dy = shift(target.y - spot.position.y)
		local dz = shift(target.z - spot.position.z)
		if dx ~= 0 or dy ~= 0 or dz ~= 0 then
			at2 = { cell = { x = twin.cell.x + dx, y = twin.cell.y + dy, z = twin.cell.z + dz }, face = twin.face }
			spot = MechLayout.gridSpot(id, at2.cell, at2.face, turns)
		end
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

-- One part the player is about to add. `blocked` says why it can't go there, and is missing when it can.
export type Step = { at: Snap, turn: number, spot: MechLayout.Spot, blocked: string? }

local function blocked(
	build: BuildRules.Build,
	spots: { MechLayout.Spot },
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
		return `It has to reach the ground. Put it {if part.mount == "Top" then "under" else "on the side of"} a block`
	end
	local spot, cells = MechLayout.gridSpot(id, at.cell, at.face, turn)
	local _, taken = MechLayout.cells(build)
	local out = MechLayout.faceOut(at.face)
	local held = false
	for _, c in cells do
		if taken[MechLayout.cellKey(c)] then
			return "Another part is in the way"
		end
		local below = taken[MechLayout.cellKey({ x = c.x - out.x, y = c.y - out.y, z = c.z - out.z })]
		held = held or (below ~= nil and MechLayout.holdsToward(build, below, out))
	end
	if not held then
		return "Nothing holds it there. Put it on a square side of a cube or a frame"
	end
	local bigger, biggerSpots = table.clone(build), table.clone(spots)
	table.insert(bigger, { id = id })
	table.insert(biggerSpots, spot)
	local low, high = MechLayout.bounds(bigger, biggerSpots)
	if math.max(high.x - low.x, high.y - low.y, high.z - low.z) > MechLayout.MAX_SIZE then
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

-- What adding part `id` at `at` would do, turned `turns` times by the player: one step, or two with the mirror on and a
-- free spot on the other side. The second step is checked against the mech with the first part already on it.
function BuildEdit.plan(
	build: BuildRules.Build,
	spots: { MechLayout.Spot },
	id: string,
	at: Snap,
	turns: number,
	mirror: boolean,
	owned: { [string]: number },
	line: number?
): { Step }
	local turn = MechLayout.turned(id, at.face, BuildEdit.turnOn(id, at.face, turns))
	local spot = MechLayout.gridSpot(id, at.cell, at.face, turn)
	local first: Step = { at = at, turn = turn, spot = spot, blocked = blocked(build, spots, id, at, turn, owned) }
	local twin = if mirror then BuildEdit.mirrorSnap(at, line) else nil
	if not twin then
		return { first }
	end
	local twinTurn, twinAt = BuildEdit.mirrorTurn(id, at, turn, twin, line)
	twin = twinAt
	local twinSpot = MechLayout.gridSpot(id, twin.cell, twin.face, twinTurn)
	-- A part in the middle that reaches across it is its own mirror image.
	if distance(twinSpot.position, spot.position) < SAME then
		return { first }
	end
	local after, afterSpots = build, spots
	if not first.blocked then
		after = BuildEdit.add(build, id, at, turn)
		afterSpots = MechLayout.place(after)
	end
	return {
		first,
		{
			at = twin,
			turn = twinTurn,
			spot = twinSpot,
			blocked = blocked(after, afterSpots, id, twin, twinTurn, owned),
		},
	}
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

return BuildEdit
