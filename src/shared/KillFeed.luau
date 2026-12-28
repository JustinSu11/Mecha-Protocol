--!strict
-- The list of who destroyed whom, at the top right of a fight: its words, how long a line stays and where it goes,
-- in pixels. From the Fight frames in docs/screens/robocraft.
local UiText = require("./UiText")

local KillFeed = {}

-- The most lines at once, how long one stays and how long it takes to fade, in seconds.
KillFeed.MOST, KillFeed.LASTS, KillFeed.FADE = 4, 6, 0.25
-- Between the list and whatever it moves below.
local GAP = 4
-- A screen smaller than this one way is a phone.
local SMALL = 500
-- The longest and shortest a name gets, the letters of " destroyed ", and how wide a letter is for its text size.
local NAME, SMALL_NAME, LEAST_NAME, BETWEEN, LETTER = 20, 14, 6, 11, 0.52

-- Whose mech it is, for whoever reads the line: their own, their squad's or another squad's.
export type Side = "You" | "Ours" | "Theirs"
-- Nothing as the killer when there is nobody to blame.
export type Line = { victim: string, victimSide: Side, killer: string?, killerSide: Side? }
export type Colors = { plain: string, friend: string, enemy: string }
export type Place = { top: number, right: number, text: number, tall: number }
export type Box = { left: number, right: number, top: number, bottom: number }

-- `mech` and `mine` are squads. `mech` is named after its player's user ID.
function KillFeed.side(name: string, mech: unknown, userId: number, mine: unknown): Side
	if name == tostring(userId) then
		return "You"
	end
	return if mine ~= nil and mech == mine then "Ours" else "Theirs"
end

-- A long name ends in "…", so that a line fits.
local function short(name: string, most: number): string
	local length = utf8.len(name)
	if not length or length <= most then
		return name
	end
	return string.sub(name, 1, (utf8.offset(name, most) :: number) - 1) .. "…"
end

-- The line in rich text, with no more than `both` letters for the two names together and `most` for one. What a short
-- name leaves over goes to the other one. The colors are hex codes.
function KillFeed.text(line: Line, both: number, most: number, colors: Colors): string
	local function length(name: string?, side: Side?): number
		return if side == "You" or not name then #"You" else utf8.len(name) or #name
	end
	local function share(other: string?, side: Side?): number
		return math.clamp(math.max(both // 2, both - length(other, side)), LEAST_NAME, most)
	end
	local function paint(words: string, color: string): string
		return UiText.colored(words, color)
	end
	local function who(name: string, side: Side?, you: string, letters: number): string
		local words = if side == "You" then you else UiText.escape(short(name, letters))
		return paint(words, if side == "Theirs" then colors.enemy else colors.friend)
	end
	local killer = line.killer
	if not killer then
		local verb = if line.victimSide == "You" then " were destroyed" else " was destroyed"
		return who(line.victim, line.victimSide, "You", share(nil, nil)) .. paint(verb, colors.plain)
	end
	return who(killer, line.killerSide, "You", share(line.victim, line.victimSide))
		.. paint(" destroyed ", colors.plain)
		.. who(line.victim, line.victimSide, "you", share(killer, line.killerSide))
end

-- How see-through a line is `age` seconds after it came, from 0 to 1. Nothing once it is gone.
function KillFeed.fade(age: number): number?
	if age >= KillFeed.LASTS + KillFeed.FADE then
		return nil
	end
	return math.clamp((age - KillFeed.LASTS) / KillFeed.FADE, 0, 1)
end

function KillFeed.place(width: number, height: number): Place
	return if width < SMALL or height < SMALL
		then { top = 6, right = 8, text = 11, tall = 14 }
		else { top = 12, right = 16, text = 14, tall = 21 }
end

-- How many letters the two names get together where a line has `room` pixels, and how many one of them gets at most.
function KillFeed.letters(width: number, height: number, room: number): (number, number)
	local most = if width < SMALL or height < SMALL then SMALL_NAME else NAME
	return math.floor(room / (KillFeed.place(width, height).text * LETTER)) - BETWEEN, most
end

-- How far down a list from `left` to `right` and `height` tall starts: at `top`, or below whatever is in its way.
function KillFeed.below(top: number, left: number, right: number, height: number, boxes: { Box }): number
	local moved = true
	while moved do
		moved = false
		for _, box in boxes do
			if box.left < right and box.right > left and box.top < top + height and box.bottom > top then
				top, moved = box.bottom + GAP, true
			end
		end
	end
	return top
end

return KillFeed
