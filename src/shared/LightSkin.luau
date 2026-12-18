--!strict
-- Which mechs are drawn with fewer pieces, and which pieces stay. Looks only: hits use the solid blocks.
local LightSkin = {}

export type Piece = { volume: number, neon: boolean }

-- In studs. Two limits, so a mech near the edge doesn't switch back and forth.
local LIGHT_FROM = 800
local FULL_BELOW = 700
-- How many pieces stay on each part besides its biggest glowing one.
local BIGGEST = 8

-- `isLight` is how the mech is drawn now.
function LightSkin.wanted(distance: number, isLight: boolean): boolean
	return distance >= (if isLight then FULL_BELOW else LIGHT_FROM)
end

-- Says for each piece of one part whether it stays: the biggest glowing one and the biggest others.
function LightSkin.keep(pieces: { Piece }): { boolean }
	local order: { number } = {}
	local keep: { boolean } = {}
	for index in pieces do
		order[index] = index
		keep[index] = false
	end
	table.sort(order, function(a, b)
		local first, second = pieces[a].volume, pieces[b].volume
		return if first == second then a < b else first > second
	end)
	local glowing, others = 0, 0
	for _, index in order do
		if pieces[index].neon and glowing < 1 then
			glowing += 1
			keep[index] = true
		elseif not pieces[index].neon and others < BIGGEST then
			others += 1
			keep[index] = true
		end
	end
	return keep
end

return LightSkin
