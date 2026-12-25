--!strict
-- The sounds of the screens, and the rules for which one plays. Menus only make two, hover and press: a window that
-- opens or an answer from the server would play on top of the press. `sounds/make.py` makes the files.
-- src/client/UiSounds.luau plays them.
local UiSound = {}

export type Name = "Hover" | "Press"
export type Sound = {
	-- The uploaded file. 0 stays silent.
	asset: number,
	volume: number,
	-- How long the file is, in seconds. A hover never cuts another sound off.
	length: number,
}

-- A hover comes most often, so it is the quieter one.
UiSound.list = {
	Hover = { asset = 81545962799634, volume = 0.2, length = 0.05 },
	Press = { asset = 96164509145324, volume = 0.45, length = 0.22 },
} :: { [Name]: Sound }

-- The least time between two hovers, so a sweep over a list doesn't rattle.
UiSound.HOVER_GAP = 0.06

-- Picks the one sound for everything that asked in the same frame, or nil if what plays now goes on. A press wins over
-- a hover. `playing` started `since` seconds ago.
function UiSound.pick(asked: { [Name]: boolean }, playing: Name?, since: number): Name?
	if asked.Press then
		return "Press"
	end
	local isBusy = playing ~= nil and since < math.max(UiSound.list[playing].length, UiSound.HOVER_GAP)
	return if asked.Hover and not isBusy then "Hover" else nil
end

return UiSound
