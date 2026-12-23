--!strict
-- The one free Rustbox of every new player. It comes with their first fight, or after their first match if they skip or
-- ignore that. No Roblox objects, so Lune can test it.
local FreeRustbox = {}

-- In `extras`, marks a player who skipped the first fight and hasn't got their Rustbox yet.
local LATER = "RustboxLater"

-- The parts of a save it needs.
export type Save = { firstFightDone: boolean, crates: { [string]: number }, extras: { [string]: number } }

local function give(save: Save)
	save.crates.Rustbox = (save.crates.Rustbox or 0) + 1
end

-- Ends the first fight for good. Returns whether they got the Rustbox now.
function FreeRustbox.finishFight(save: Save, won: boolean): boolean
	if save.firstFightDone then
		return false
	end
	save.firstFightDone = true
	if won then
		give(save)
	else
		save.extras[LATER] = 1
	end
	return won
end

-- Call after every match. Returns whether it brought the Rustbox. The first match also ends the first fight.
function FreeRustbox.finishMatch(save: Save): boolean
	if save.firstFightDone and not save.extras[LATER] then
		return false
	end
	save.firstFightDone = true
	save.extras[LATER] = nil
	give(save)
	return true
end

return FreeRustbox
