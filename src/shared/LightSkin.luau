--!strict
-- Which mechs are drawn with fewer pieces, and which pieces stay, in two steps. Looks only: hits use the solid blocks.
local LightSkin = {}

-- `fine` is for pieces in a model's `Detail` folder, such as bolts and cables. A piece of a leg's foot says with `bottom` how low
-- it reaches, in studs above the middle of the leg.
export type Piece = { volume: number, neon: boolean, fine: boolean, bottom: number? }

-- In studs. Two limits each, so a mech near the edge doesn't switch back and forth. The first step takes off the fine
-- pieces, and the second one also leaves only the biggest of the rest.
local STEPS = { { from = 250, back = 225 }, { from = 800, back = 700 } }
-- How many pieces stay on each part besides its biggest glowing one.
local BIGGEST = 8
-- Two pieces this close in size, as a share, are a pair, such as the two grips of a beam.
local TWIN = 0.001

-- A leg stands on a fine piece, such as a claw, when that reaches this much lower than the rest of its foot, in studs.
local CLAW = 0.3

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
-- all the rest. A model with fine pieces is made of a few big ones otherwise, so it only ever loses the fine ones, except the
-- claw it stands on.
function LightSkin.keep(pieces: { Piece }, level: number): { boolean }
	local order: { number } = {}
	local keep: { boolean } = {}
	local hasFine = false
	for index, piece in pieces do
		order[index] = index
		keep[index] = level == 0 or not piece.fine
		hasFine = hasFine or piece.fine
	end
	-- Without the claw it stands on, a leg would hang in the air.
	local ground, claw, lowest = math.huge, nil :: number?, math.huge
	for index, piece in pieces do
		local bottom = piece.bottom
		if bottom and not piece.fine then
			ground = math.min(ground, bottom)
		elseif bottom and bottom < lowest then
			claw, lowest = index, bottom
		end
	end
	if claw and lowest < ground - CLAW then
		keep[claw] = true
	end
	if level < 2 or hasFine then
		return keep
	end
	table.sort(order, function(a, b)
		local first, second = pieces[a].volume, pieces[b].volume
		return if first == second then a < b else first > second
	end)
	local glowing = 0
	local others: { number } = {}
	for _, index in order do
		if pieces[index].neon and glowing < 1 then
			glowing += 1
		else
			table.insert(others, index)
		end
	end
	local function isTwin(a: number?, b: number?): boolean
		return a ~= nil and b ~= nil and pieces[b].volume >= pieces[a].volume * (1 - TWIN)
	end
	-- The limit may not split a pair, or one side of the part would look broken. Longer rows of equal pieces are cut.
	local last = BIGGEST
	local splits = isTwin(others[last], others[last + 1])
	if splits and not isTwin(others[last - 1], others[last]) and not isTwin(others[last + 1], others[last + 2]) then
		last += 1
	end
	for at = last + 1, #others do
		keep[others[at]] = false
	end
	return keep
end

return LightSkin
