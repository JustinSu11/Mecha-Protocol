--!strict
-- On a phone the Power bar sits at the bottom middle, clear of the thumbstick. In a playtest it stayed at the bottom
-- left over the stick, because the HUD chose its place once at the start and took a touch screen that also reports a
-- mouse for a PC. It has to follow the input the player uses now.
local fs = require("@lune/fs")

local source = fs.readFile("src/client/Hud.luau")
assert(not string.find(source, "TouchEnabled", 1, true), "the HUD guesses touch from TouchEnabled")
assert(not string.find(source, "MouseEnabled", 1, true), "the HUD guesses touch from MouseEnabled")
assert(string.find(source, "Enum.PreferredInput.Touch", 1, true), "the HUD doesn't ask which input the player uses")
assert(
	string.find(source, 'GetPropertyChangedSignal("PreferredInput")', 1, true),
	"the HUD doesn't move when the player switches input"
)

-- New lines only know how tall they are after they were drawn. SKIP waited for the next refresh to move below them, so it
-- covered "WALK TO THE MARKER" for a moment when a new player arrived.
assert(
	string.find(source, 'plate.frame:GetPropertyChangedSignal("Size"):Connect(placeSkip)', 1, true),
	"SKIP doesn't move when the lines above it grow"
)
