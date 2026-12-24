--!strict
-- Which part of a mech gives way to a new one in a film (src/client/FilmEquip.luau). The mech faces -Z, so its right is +X.
local Parts = require("./Parts")

local FilmSwap = {}

-- One part of the mech: its middle and how far it reaches each way, both seen from the mech's root.
export type Box = { id: string, x: number, y: number, z: number, wide: number, high: number, deep: number }

-- How far from the middle of the mech a body block still counts as near it, in studs.
local MIDDLE = 10

-- The bigger of two weapons, then the higher, then the one on the right, the one further out and the one further ahead.
local function beats(a: Box, b: Box): boolean
	local sizes = { a.wide * a.high * a.deep, b.wide * b.high * b.deep }
	local mine = { sizes[1], a.y, if a.x > 0.5 then 1 else 0, math.abs(a.x), -a.z }
	local theirs = { sizes[2], b.y, if b.x > 0.5 then 1 else 0, math.abs(b.x), -b.z }
	for place, value in mine do
		if math.abs(value - theirs[place]) > 0.5 then
			return value > theirs[place]
		end
	end
	return false
end

local function weapon(boxes: { Box }, job: string?): number?
	local best: number? = nil
	for index, box in boxes do
		local part = Parts.list[box.id]
		local fits = part and part.kind ~= "Movement"
		if job then
			fits = fits and Parts.jobs[box.id] == job
		else
			fits = fits and part.kind == "Weapon"
		end
		if fits and (not best or beats(box, boxes[best])) then
			best = index
		end
	end
	return best
end

local function fromMiddle(box: Box): number
	return math.max(math.abs(box.x) - box.wide / 2, math.abs(box.z) - box.deep / 2, 0)
end

local function highest(boxes: { Box }, most: number): number?
	local best: number? = nil
	for index, box in boxes do
		local part = Parts.list[box.id]
		if not part or part.kind ~= "Structure" or fromMiddle(box) > most then
			continue
		end
		local now = if best then boxes[best] else nil
		local higher = if now then box.y + box.high / 2 - (now.y + now.high / 2) else math.huge
		if higher > 0.5 or (now and higher > -0.5 and fromMiddle(box) < fromMiddle(now)) then
			best = index
		end
	end
	return best
end

-- The place in `boxes` that the part `id` goes to, and whether the part there makes way for it. Without a weapon to replace
-- it sits on top of that block. Nothing for a part that moves a mech, because the film copy has to keep walking.
function FilmSwap.choose(boxes: { Box }, id: string): (number?, boolean)
	local part = Parts.list[id]
	if not part or part.kind == "Movement" then
		return nil, false
	end
	local gone = weapon(boxes, Parts.jobs[id]) or weapon(boxes, nil)
	if gone then
		return gone, true
	end
	return highest(boxes, MIDDLE) or highest(boxes, math.huge), false
end

return FilmSwap
