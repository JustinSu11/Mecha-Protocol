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

-- On the smallest iPhone the card after a level up stood below the goal and the tip and covered part of Jump. A phone on
-- its side shows either those or the card.
assert(string.find(source, "isShort and LevelCard.isShown()", 1, true), "the goal and the tip push the level card down")
assert(
	string.find(fs.readFile("src/client/LevelCard.luau"), "HangarHead.belowLevel(gui)", 1, true),
	"the level card doesn't start right below the level"
)

-- A line that is too long for the room beside the level wraps. AutomaticSize kept the room of one line, so an iPhone on its
-- side showed "TAKE PARTS OFF: 2,500 POWER AT" in Studio on 2026-12-25.
assert(not string.find(source, "AutomaticSize.Y else", 1, true), "the HUD trusts AutomaticSize with lines that wrap")
