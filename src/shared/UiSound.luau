--!strict
-- The sounds of the screens, and the rules for which one plays. With your eyes closed you should know what happened,
-- so each kind has one job. `sounds/make.py` makes the files. src/client/UiSounds.luau plays them.
local UiSound = {}

export type Name = "Hover" | "Press" | "Open" | "Close" | "Success" | "Failure"
export type Sound = {
	-- The uploaded file. 0 stays silent.
	asset: number,
	volume: number,
	-- When two ask at once, the higher one plays.
	rank: number,
	-- For this many seconds nothing of a lower rank cuts it off.
	hold: number,
	-- How long the file is, in seconds. A hover never cuts another sound off.
	length: number,
}

-- A hover comes most often, so it is the quietest. What the server confirmed is the loudest.
UiSound.list = {
	Hover = { asset = 81545962799634, volume = 0.2, rank = 1, hold = 0, length = 0.05 },
	Press = { asset = 96164509145324, volume = 0.45, rank = 2, hold = 0.05, length = 0.22 },
	Close = { asset = 130336412353838, volume = 0.45, rank = 3, hold = 0.2, length = 0.42 },
	Open = { asset = 76714468376900, volume = 0.45, rank = 4, hold = 0.2, length = 0.48 },
	Failure = { asset = 108845737062733, volume = 0.55, rank = 5, hold = 0.3, length = 0.42 },
	Success = { asset = 88185102065246, volume = 0.6, rank = 6, hold = 0.4, length = 0.75 },
} :: { [Name]: Sound }

-- The least time between two hovers, so a sweep over a list doesn't rattle.
UiSound.HOVER_GAP = 0.06

local function highest(asked: { [Name]: boolean }): Name?
	local best: Name? = nil
	local rank = 0
	for name, entry in UiSound.list do
		if asked[name] and entry.rank > rank then
			best, rank = name, entry.rank
		end
	end
	return best
end

-- Picks the one sound for everything that asked in the same frame, or nil if what plays now goes on. `playing` started
-- `since` seconds ago.
function UiSound.pick(asked: { [Name]: boolean }, playing: Name?, since: number): Name?
	local top = highest(asked)
	-- One window making room for another is a change of page, such as a tab of the shop.
	local best: Name? = if top == "Open" and asked.Close then "Press" else top
	if not best or not playing then
		return best
	end
	local now = UiSound.list[playing]
	if best == "Hover" and since < math.max(now.length, UiSound.HOVER_GAP) then
		return nil
	end
	return if since < now.hold and UiSound.list[best].rank < now.rank then nil else best
end

return UiSound
