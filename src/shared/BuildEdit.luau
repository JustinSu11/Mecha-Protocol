--!strict
-- Changes to a build while a player edits it. Each one returns a new build and leaves the old one alone.
local BuildRules = require("./BuildRules")
local MechLayout = require("./MechLayout")
local Parts = require("./Parts")

local BuildEdit = {}

export type Snap = { parent: number, snap: number }

-- Every spot where another part can still go.
function BuildEdit.freeSnaps(build: BuildRules.Build): { Snap }
	local taken: { [string]: boolean } = {}
	for _, placed in build do
		taken[`{placed.parent}:{placed.snap}`] = true
	end
	local free: { Snap } = {}
	for parent, placed in build do
		for snap in Parts.list[placed.id].snaps do
			if not taken[`{parent}:{snap}`] then
				table.insert(free, { parent = parent, snap = snap })
			end
		end
	end
	return free
end

-- `turn` spins the part around its snap, in quarter turns.
function BuildEdit.add(build: BuildRules.Build, id: string, at: Snap, turn: number?): BuildRules.Build
	local changed = table.clone(build)
	local turns = (turn or 0) % 4
	table.insert(changed, { id = id, parent = at.parent, snap = at.snap, turn = if turns ~= 0 then turns else nil })
	return changed
end

-- Removes a part and everything it was holding. The CPU stays, because every build starts from it.
-- `also` is a second part to take off at the same time, such as its mirror image.
function BuildEdit.remove(build: BuildRules.Build, index: number, also: number?): BuildRules.Build
	if index == 1 then
		return build
	end
	local changed: BuildRules.Build = {}
	-- Where each kept part ended up. Parents come first, so theirs is always known already.
	local movedTo: { [number]: number } = {}
	for old, placed in build do
		local parent = if placed.parent then movedTo[placed.parent] else nil
		if old == 1 or (old ~= index and old ~= also and parent) then
			local kept = table.clone(placed)
			kept.parent = parent
			table.insert(changed, kept)
			movedTo[old] = #changed
		end
	end
	return changed
end

-- Colors one channel of one part.
function BuildEdit.paint(build: BuildRules.Build, index: number, channel: number, color: number): BuildRules.Build
	local changed = table.clone(build)
	local part = table.clone(build[index])
	local coat = if part.paint then table.clone(part.paint) else { 0, 0, 0 }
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

-- Gives one part all three colors at once.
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

-- How far a pointer may be from a snap of another part and still pick it, in studs.
local REACH = 15
-- Two points closer than this are the same point.
local SAME = 0.01

local function distance(a: MechLayout.Vec, b: MechLayout.Vec): number
	return math.sqrt((a.x - b.x) ^ 2 + (a.y - b.y) ^ 2 + (a.z - b.z) ^ 2)
end

-- The same point or direction on the other side of the mech. The mirror runs through the CPU from front to back.
local function mirrored(v: MechLayout.Vec): MechLayout.Vec
	return { x = -v.x, y = v.y, z = v.z }
end

local function dot(a: MechLayout.Vec, b: MechLayout.Vec): number
	return a.x * b.x + a.y * b.y + a.z * b.z
end

-- The free snap a player means when they point at `point` on part `index`. A snap of that part wins. A part with
-- no free snap, such as a plate or a leg, gives the nearest free snap of another part if it is close.
function BuildEdit.nearestSnap(
	build: BuildRules.Build,
	spots: { MechLayout.Spot },
	index: number,
	point: MechLayout.Vec
): Snap?
	local best: Snap?, bestDistance, bestOwn = nil, math.huge, false
	for _, at in BuildEdit.freeSnaps(build) do
		local away = distance(MechLayout.snapPoint(build, spots, at.parent, at.snap), point)
		local own = at.parent == index
		if (own and not bestOwn) or (own == bestOwn and away < bestDistance and (own or away <= REACH)) then
			best, bestDistance, bestOwn = at, away, own
		end
	end
	return best
end

-- The free snap on the other side of the mech that mirrors `at`. Nothing for a snap in the middle, which is its own
-- mirror image, or when the other side has no such snap.
function BuildEdit.mirrorSnap(build: BuildRules.Build, spots: { MechLayout.Spot }, at: Snap): Snap?
	local point = mirrored(MechLayout.snapPoint(build, spots, at.parent, at.snap))
	local out = mirrored(MechLayout.snapOut(build, spots, at.parent, at.snap))
	for _, other in BuildEdit.freeSnaps(build) do
		if other.parent ~= at.parent or other.snap ~= at.snap then
			local there = MechLayout.snapPoint(build, spots, other.parent, other.snap)
			local facing = MechLayout.snapOut(build, spots, other.parent, other.snap)
			if distance(there, point) < SAME and distance(facing, out) < SAME then
				return other
			end
		end
	end
	return nil
end

-- How to turn a part on the mirrored snap so it looks like the mirror image of the first one. A part can't be
-- flipped inside out, so one side has to give: its front and back match first, then its top and bottom. Legs on the
-- side of a mech are the other way around, or the twin would stand on its head.
function BuildEdit.mirrorTurn(
	build: BuildRules.Build,
	spots: { MechLayout.Spot },
	id: string,
	at: Snap,
	turn: number,
	twin: Snap
): number
	local first = MechLayout.spotFor(build, spots, id, at.parent, at.snap, turn)
	local part = Parts.list[id]
	local upFirst = part.kind == "Movement" and part.mount ~= "Top"
	local best, bestScore = 0, -math.huge
	for turns = 0, 3 do
		local spot = MechLayout.spotFor(build, spots, id, twin.parent, twin.snap, turns)
		local score = (if upFirst then 1 else 4) * dot(spot.back, mirrored(first.back))
			+ 2 * dot(spot.up, mirrored(first.up))
			+ dot(spot.right, mirrored(first.right))
		if score > bestScore then
			best, bestScore = turns, score
		end
	end
	return best
end

-- The part that mirrors part `index`: the same kind of part at the same place on the other side. Nothing for a part
-- in the middle or one without a match.
function BuildEdit.twin(build: BuildRules.Build, spots: { MechLayout.Spot }, index: number): number?
	local point = mirrored(spots[index].position)
	if math.abs(point.x) < SAME then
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
	spot: MechLayout.Spot,
	owned: { [string]: number }
): string?
	if #build >= BuildRules.MAX_PARTS then
		return `A mech can have at most {BuildRules.MAX_PARTS} parts`
	end
	local used = 0
	for _, placed in build do
		used += if placed.id == id then 1 else 0
	end
	if used >= (owned[id] or 0) then
		return `No {Parts.list[id].name} left`
	end
	if MechLayout.overlaps(build, spots, id, spot) then
		return "Another part is in the way"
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

-- What adding part `id` at `at` would do: one step, or two with the mirror on and a matching snap on the other side.
-- The second step is checked against the mech with the first part already on it.
function BuildEdit.plan(
	build: BuildRules.Build,
	spots: { MechLayout.Spot },
	id: string,
	at: Snap,
	turn: number,
	mirror: boolean,
	owned: { [string]: number }
): { Step }
	local spot = MechLayout.spotFor(build, spots, id, at.parent, at.snap, turn)
	local first: Step = { at = at, turn = turn, spot = spot, blocked = blocked(build, spots, id, spot, owned) }
	local twin = if mirror then BuildEdit.mirrorSnap(build, spots, at) else nil
	if not twin then
		return { first }
	end
	local twinTurn = BuildEdit.mirrorTurn(build, spots, id, at, turn, twin)
	local twinSpot = MechLayout.spotFor(build, spots, id, twin.parent, twin.snap, twinTurn)
	local after, afterSpots = build, spots
	if not first.blocked then
		after, afterSpots = BuildEdit.add(build, id, at, turn), table.clone(spots)
		table.insert(afterSpots, spot)
	end
	return {
		first,
		{ at = twin, turn = twinTurn, spot = twinSpot, blocked = blocked(after, afterSpots, id, twinSpot, owned) },
	}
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
