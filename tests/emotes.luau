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

local function ids(emotes: { Emotes.Emote }): string
	local list: { string } = {}
	for index, emote in emotes do
		list[index] = emote.id
	end
	return table.concat(list, " ")
end
local standard = ids(Emotes.list)
assert(ids(Emotes.sorted({})) == standard, "A new player doesn't have the standard wheel")
-- Pick an emote, then its place: the two swap, and the rest stay.
local moved = Emotes.moved({}, "Cheer", 1)
assert(table.concat(moved, " ") == "Cheer Wave Point SquadUp Laugh Dance Groove Shuffle")
assert(ids(Emotes.sorted(moved)) == table.concat(moved, " "), "The wheel ignores the player's order")
assert(table.concat(Emotes.moved(moved, "Cheer", 4), " ") == standard, "Swapping back doesn't bring the old wheel back")
assert(table.concat(Emotes.moved({}, "Cheer", 9), " ") == standard, "An emote left the wheel")
-- An order from before an emote was added or taken out still shows every emote once.
assert(ids(Emotes.sorted({ "Wave", "Gone", "Wave" })) == "Wave SquadUp Point Cheer Laugh Dance Groove Shuffle")

-- What a client sends counts only if it names every emote once.
local read = Emotes.readOrder(moved)
assert(read and table.concat(read, " ") == table.concat(moved, " "))
for name, sent in
	{
		text = "Wave",
		few = { "Wave" },
		twice = { "Wave", "Wave", "Point", "Cheer", "Laugh", "Dance", "Groove", "Shuffle" },
		unknown = { "Hack", "Wave", "Point", "Cheer", "Laugh", "Dance", "Groove", "Shuffle" },
		numbers = { 1, 2, 3, 4, 5, 6, 7, 8 },
	} :: { [string]: unknown }
do
	assert(Emotes.readOrder(sent) == nil, `The server took a wheel with {name}`)
end
print("ok: the emotes on the wheel")
