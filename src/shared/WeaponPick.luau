--!strict
-- Weapon switching, as in Robocraft: a mech carries several kinds of gun, but only the picked kind fires. Players pick
-- with keys 1 to 9 and 0, the D-pad or by tapping a tile on the HUD. A mech that hasn't picked, or lost the kind it
-- picked, fires its first kind.
local Parts = require("./Parts")

local WeaponPick = {}

type Placed = { id: string, index: number }

-- The parts a mech still has, in build order. Each block carries its place in the build as its Index.
function WeaponPick.ids(mech: Instance): { string }
	local blocks: { Placed } = {}
	for _, block in mech:GetChildren() do
		local index = block:GetAttribute("Index")
		if block:IsA("BasePart") and Parts.list[block.Name] and typeof(index) == "number" then
			local at: number = index
			table.insert(blocks, { id = block.Name, index = at })
		end
	end
	table.sort(blocks, function(a: Placed, b: Placed): boolean
		return a.index < b.index
	end)
	local ids: { string } = {}
	for _, block in blocks do
		table.insert(ids, block.id)
	end
	return ids
end

-- The kinds of weapon among `ids`, each once, in the order they first come. Pass the parts in build order, so the keys
-- stay the same from fight to fight.
function WeaponPick.kinds(ids: { string }): { string }
	local kinds: { string } = {}
	for _, id in ids do
		local part = Parts.list[id]
		local job = Parts.jobs[id]
		if part and part.gun and job and not table.find(kinds, job) then
			table.insert(kinds, job)
		end
	end
	return kinds
end

-- Every kind the mech was built with, in the order of its keys. The server writes it on the mech, because a gun that
-- is shot off is gone from it. `ids` are the parts the mech still has, if the caller already read them.
function WeaponPick.all(mech: Instance, ids: { string }?): { string }
	local written = mech:GetAttribute("Kinds")
	if type(written) ~= "string" then
		return WeaponPick.kinds(ids or WeaponPick.ids(mech))
	end
	return string.split(written, " ")
end

-- Whether a kind is a gun that hurts. A repair beam harms nothing, so it isn't one.
local function isGun(kind: string): boolean
	local part = Parts.list[`Junk{kind}`]
	local gun = part and part.gun
	return gun ~= nil and not gun.mend
end

-- The kind of every gun among `ids`, one entry for each gun.
function WeaponPick.guns(ids: { string }): { string }
	local guns: { string } = {}
	for _, id in ids do
		local kind = WeaponPick.kindOf(id)
		if kind and isGun(kind) then
			table.insert(guns, kind)
		end
	end
	return guns
end

-- The guns that were there `before` and are gone `now`, both as `guns` gives them.
function WeaponPick.lost(before: { string }, now: { string }): { string }
	local left = table.clone(now)
	local lost: { string } = {}
	for _, kind in before do
		local at = table.find(left, kind)
		if at then
			table.remove(left, at)
		else
			table.insert(lost, kind)
		end
	end
	return lost
end

-- Whether any of these kinds, as `all` gives them, is a gun.
function WeaponPick.hasGun(kinds: { string }): boolean
	for _, kind in kinds do
		if isGun(kind) then
			return true
		end
	end
	return false
end

-- The kinds the mech still has a gun of, in the order of the whole build.
function WeaponPick.carried(mech: Instance, ids: { string }?): { string }
	local parts = ids or WeaponPick.ids(mech)
	local left = WeaponPick.kinds(parts)
	local kinds: { string } = {}
	for _, kind in WeaponPick.all(mech, parts) do
		if table.find(left, kind) then
			table.insert(kinds, kind)
		end
	end
	return kinds
end

-- The kind of weapon a part is, or nothing if it isn't a weapon.
function WeaponPick.kindOf(id: string): string?
	local part = Parts.list[id]
	return if part and part.gun then Parts.jobs[id] else nil
end

-- The kind that fires: `want` while the mech still has it, otherwise its first kind.
function WeaponPick.firing(kinds: { string }, want: unknown): string?
	if type(want) == "string" and table.find(kinds, want) then
		return want
	end
	return kinds[1]
end

-- The kind after (`step` 1) or before (`step` -1) `current`, going round.
function WeaponPick.step(kinds: { string }, current: string?, step: number): string?
	if #kinds == 0 then
		return nil
	end
	local at = current and table.find(kinds, current) or 1
	return kinds[(at - 1 + step) % #kinds + 1]
end

-- The kinds among `ids` that a bot picks from, for a target `distance` studs off: the guns that reach it. Arms aren't
-- among them, because `PunchReach` says when one can punch. Flak is for a mech in the air, and a lobbed shell for one that
-- stands still, because it lands late. Both fire at other mechs only when nothing else reaches.
function WeaponPick.suited(ids: { string }, distance: number, isStill: boolean, isAirborne: boolean): { string }
	local reaching: { string } = {}
	local suited: { string } = {}
	local flak: { string } = {}
	for _, kind in WeaponPick.kinds(ids) do
		for _, id in ids do
			local part = Parts.list[id]
			local gun = part and part.gun
			if Parts.jobs[id] == kind and gun and not gun.punch and gun.range >= distance then
				table.insert(reaching, kind)
				if gun.flak then
					if isAirborne then
						table.insert(flak, kind)
					end
				elseif not gun.lob or (isStill and not isAirborne) then
					table.insert(suited, kind)
				end
				break
			end
		end
	end
	if #flak > 0 then
		return flak
	end
	return if #suited > 0 then suited else reaching
end

-- A kind's name on the HUD: "MachineGun" reads "Machine gun".
function WeaponPick.label(kind: string): string
	local letters: { string } = {}
	for at = 1, #kind do
		local letter = string.sub(kind, at, at)
		if at > 1 and string.upper(letter) == letter and string.lower(letter) ~= letter then
			table.insert(letters, " " .. string.lower(letter))
		else
			table.insert(letters, letter)
		end
	end
	return table.concat(letters)
end

-- How wide each of `count` kinds is on the HUD, in pixels: `wide` as in the design, or less so all of them fit in `room`.
function WeaponPick.width(count: number, wide: number, room: number): number
	return math.min(wide, math.floor(room / math.max(count, 1)))
end

-- A kind in the row at the top of a phone, as in the design: how wide it is with its name, the least that a thumb can hit,
-- and how high it is in all.
WeaponPick.TOP_WIDTH, WeaponPick.TOP_LEAST, WeaponPick.TOP_HEIGHT = 82, 44, 63
-- From the edges of the screen, and to what is beside the row.
local TOP, LEFT, RIGHT, BESIDE = 4, 24, 10, 8
-- Where the hamburger button at the left edge ends, with a gap.
local MENU = 62
-- How far the arcs around the crosshair and their percent reach.
local ARCS = 66

-- What is in the way there, in pixels from the corner of the screen below Roblox's own bar: the match lines, the scores
-- in the middle and the Leave button at the left edge, all 0 without any. `first` is where the row may start.
-- `buttons` are the pilot's on a touch screen.
export type Piece = { right: number, top: number, bottom: number }
export type Around = {
	width: number,
	crosshair: number,
	lines: Piece,
	scores: Piece,
	first: number?,
	leave: Piece,
	buttons: { { left: number, right: number, top: number, bottom: number } },
}

-- One piece for all `pieces` in the middle of the top that leave no room for the row above them or between them. Also
-- where the row may start at the earliest: a tablet's level row hangs a little out of Roblox's bar, right above it.
function WeaponPick.together(pieces: { Piece }): (Piece, number)
	local sorted = table.clone(pieces)
	table.sort(sorted, function(a: Piece, b: Piece)
		return a.top < b.top
	end)
	local all: Piece, first = { right = 0, top = 0, bottom = 0 }, TOP
	for _, piece in sorted do
		if piece.bottom <= 2 * BESIDE then
			first = math.max(first, piece.bottom + TOP)
		elseif piece.top < all.bottom + WeaponPick.TOP_HEIGHT + 2 * BESIDE then
			all.right, all.bottom = math.max(all.right, piece.right), math.max(all.bottom, piece.bottom)
		end
	end
	return all, first
end

-- One piece around two. A hidden one ends at 0 and takes no room.
function WeaponPick.both(one: Piece, other: Piece): Piece
	if one.bottom <= 0 or other.bottom <= 0 then
		return if one.bottom <= 0 then other else one
	end
	return {
		right = math.max(one.right, other.right),
		top = math.min(one.top, other.top),
		bottom = math.max(one.bottom, other.bottom),
	}
end

-- Where the row of `count` kinds starts at the top of a screen, and how wide each is: at the right beside the scores, as
-- in the design. A small phone has no room there above Fire, so the row goes below the scores: right of the crosshair,
-- or else left of it, below the match lines.
function WeaponPick.atTop(count: number, around: Around): (number, number, number)
	local lines, scores, leave = around.lines, around.scores, around.leave
	local function try(top: number, left: number): (number, number, number)
		local right = around.width - RIGHT
		for _, button in around.buttons do
			if button.top < top + WeaponPick.TOP_HEIGHT + BESIDE then
				right = math.min(right, button.left - BESIDE)
			end
		end
		local each = WeaponPick.width(count, WeaponPick.TOP_WIDTH, right - left)
		return right - count * each, top, each
	end
	-- The hamburger button shows whenever Leave does.
	local edge = if leave.right > 0 then MENU else LEFT
	local x, y, each = try(around.first or TOP, math.max(edge, lines.right + BESIDE, scores.right + BESIDE))
	if each >= WeaponPick.TOP_LEAST then
		return x, y, each
	end
	local below = scores.bottom + BESIDE
	if below + WeaponPick.TOP_HEIGHT > around.crosshair - ARCS then
		x, y, each = try(below, math.max(around.width / 2 + ARCS, lines.right + BESIDE))
		if each >= WeaponPick.TOP_LEAST then
			return x, y, each
		end
		each = WeaponPick.width(count, WeaponPick.TOP_WIDTH, around.width / 2 - ARCS - edge)
		if each >= WeaponPick.TOP_LEAST then
			return edge, math.max(below, lines.bottom, leave.bottom + BESIDE), each
		end
	end
	-- So many kinds only fit across the middle. They start below what they reach under.
	x, y, each = try(below, edge)
	for _, side in { lines, leave } do
		if x < side.right and side.top < y + WeaponPick.TOP_HEIGHT then
			x, y, each = try(math.max(y, side.bottom), edge)
		end
	end
	return x, y, each
end

-- Where the row of `count` kinds starts and how wide each is at the bottom of a screen `screen` wide, between what ends
-- at `left` and what starts at `right`: in the middle of the screen, or as near to it as they allow. Nothing if a kind
-- would get less than `least`.
function WeaponPick.between(
	count: number,
	wide: number,
	least: number,
	left: number,
	right: number,
	screen: number
): (number?, number)
	local each = WeaponPick.width(count, wide, right - left)
	if each < least then
		return nil, each
	end
	local whole = count * each
	return math.clamp((screen - whole) / 2, left, right - whole), each
end

return WeaponPick
