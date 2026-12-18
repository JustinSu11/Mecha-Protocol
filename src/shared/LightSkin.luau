--!strict
-- Which mechs are drawn with fewer pieces, and which pieces stay, in two steps. Looks only: hits use the solid blocks.
local LightSkin = {}

-- `fine` is for pieces in a model's `Detail` folder, such as bolts and cables.
export type Piece = { volume: number, neon: boolean, fine: boolean }

-- In studs. Two limits each, so a mech near the edge doesn't switch back and forth. The first step takes off the fine
-- pieces, and the second one also leaves only the biggest of the rest.
local STEPS = { { from = 250, back = 225 }, { from = 800, back = 700 } }
-- How many pieces stay on each part besides its biggest glowing one.
local BIGGEST = 8

-- How many steps a mech at this distance is simplified. `now` is how it is drawn at the moment, from 0 for complete.
function LightSkin.level(distance: number, now: number): number
	local level = 0
	for step, limit in STEPS do
		if distance >= (if now >= step then limit.back else limit.from) then
			level = step
		end
	end
	return level
end

-- Says for each piece of one part whether it stays. From far away that is the biggest glowing one, and the biggest of
-- all the rest. A model with fine pieces is made of a few big ones otherwise, so it only ever loses the fine ones.
function LightSkin.keep(pieces: { Piece }, level: number): { boolean }
	local order: { number } = {}
	local keep: { boolean } = {}
	local hasFine = false
	for index, piece in pieces do
		order[index] = index
		keep[index] = level == 0 or not piece.fine
		hasFine = hasFine or piece.fine
	end
	if level < 2 or hasFine then
		return keep
	end
	table.sort(order, function(a, b)
		local first, second = pieces[a].volume, pieces[b].volume
		return if first == second then a < b else first > second
	end)
	local glowing, others = 0, 0
	for _, index in order do
		if pieces[index].neon and glowing < 1 then
			glowing += 1
		elseif others < BIGGEST then
			others += 1
		else
			keep[index] = false
		end
	end
	return keep
end

return LightSkin
