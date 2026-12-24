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

-- The first kind with a gun among `ids` that reaches `distance` studs, for bots. The first kind if none does. `order`
-- is the kinds in the order of their keys.
function WeaponPick.reaching(ids: { string }, distance: number, order: { string }?): string?
	local kinds = order or WeaponPick.kinds(ids)
	for _, kind in kinds do
		for _, id in ids do
			local part = Parts.list[id]
			if Parts.jobs[id] == kind and part and part.gun and part.gun.range >= distance then
				return kind
			end
		end
	end
	return kinds[1]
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

-- How far down a row at the top of the screen starts: at `usual`, or below the match lines where it reaches under them.
-- `left` is where the row starts, and the lines end at `right` and `bottom`.
function WeaponPick.below(usual: number, left: number, right: number, bottom: number): number
	return if left < right then math.max(usual, bottom) else usual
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
