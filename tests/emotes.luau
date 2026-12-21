--!strict
-- The emote wheel, from docs/screens/emotes: eight free emotes, with Squad up at the top.
local Emotes = require("../src/shared/Emotes")

assert(#Emotes.list == 8, "The wheel has eight places")
assert(Emotes.list[1].id == Emotes.SQUAD_UP, "Squad up is at the top")
local labels = { "Squad up", "Wave", "Point", "Cheer", "Laugh", "Dance", "Groove", "Shuffle" }
local seen: { [string]: boolean } = {}
for index, emote in Emotes.list do
	assert(emote.label == labels[index], `Place {index} has {emote.label}`)
	assert(not seen[emote.id], `{emote.id} is there twice`)
	seen[emote.id] = true
	-- Only the raised arm is made in code.
	assert((emote.animation == nil) == (emote.id == Emotes.SQUAD_UP), `{emote.label} doesn't move`)
end
print("ok: the emotes on the wheel")
