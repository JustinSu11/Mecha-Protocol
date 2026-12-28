-- Hover pads left the game on 2026-12-24 (Justin). Checks what a player who had them gets: a rotor of the same grade for
-- every pad, mechs that lose only their pads, and no way to get, place or see a pad any more.
local BlackMarket = require("../src/shared/BlackMarket")
local Crates = require("../src/shared/Crates")
local Levels = require("../src/shared/Levels")
local MechLayout = require("../src/shared/MechLayout")
local Parts = require("../src/shared/Parts")
local SaveRecord = require("../src/shared/SaveRecord")
local StarterKit = require("../src/shared/StarterKit")

-- 3 Street pads and the 2 Street rotors owned already make 5. The second Forbidden design, Unwritten, is a Forbidden
-- rotor, on top of nothing owned before. A wish for a pad, if a save has one, is a wish for the rotor.
local _, record = SaveRecord.open(nil, "A", 0)
local stored = assert(record)
stored.save.owned = {
	StreetHoverPad = 3,
	StreetRotor = 2,
	ForbiddenHoverPad2 = 1,
	JunkHoverPad = 2,
	JunkWheel = 4,
}
stored.save.builds = { table.clone(StarterKit.build) }
stored.save.kingpinMark = "ForbiddenHoverPad2"

-- Opening what was stored before, then what was stored after that, gives the same.
for opening = 1, 3 do
	local status, opened = SaveRecord.open(stored, "A", opening)
	assert(status == "ok" and opened, "A save with pads counts as broken")
	local owned = opened.save.owned
	assert(owned.StreetRotor == 5, `3 Street pads and 2 Street rotors are {owned.StreetRotor} rotors`)
	assert(owned.ForbiddenRotor == 1, "Unwritten didn't become a Forbidden rotor")
	assert(owned.JunkRotor == 2, `2 Junk pads are {owned.JunkRotor} rotors`)
	assert(owned.JunkWheel == 4, "A wheel changed")
	for id in owned do
		assert(not string.find(id, "HoverPad"), `The player still has {id}`)
	end
	local mark = opened.save.kingpinMark
	assert(mark == nil or mark == "ForbiddenRotor", `The wish is for {mark}`)
	stored = opened
end

-- A saved mech loses its pads and nothing else: every part of the starter mech is where it was, with the pads gone.
local saved = table.clone(StarterKit.build)
table.insert(saved, { id = "JunkHoverPad", cell = { x = -4, y = 0, z = 0 }, face = 5 })
table.insert(saved, { id = "ForbiddenHoverPad2", cell = { x = 0, y = 0, z = 4 }, face = 6 })
local read = MechLayout.read(saved)
local expected = MechLayout.read(StarterKit.build)
assert(read and expected and #read == #StarterKit.build, "The mech lost more or less than its pads")
local function same(a: any, b: any): boolean
	if type(a) ~= "table" or type(b) ~= "table" then
		return a == b
	end
	for key, value in a do
		if not same(value, b[key]) then
			return false
		end
	end
	for key in b do
		if a[key] == nil then
			return false
		end
	end
	return true
end
assert(same(read, expected), "Something else on the mech changed")
assert(same(MechLayout.read(read), read), "Loading twice changed the mech")

-- No pad can be won, bought, earned or placed.
local function isPad(id: unknown): boolean
	return type(id) == "string" and string.find(id, "HoverPad") ~= nil
end
for id in Parts.list do
	assert(not isPad(id), `{id} is still a part`)
end
local function search(value: any, seen: { [any]: boolean }, where: string)
	assert(not isPad(value), `{where} still gives {value}`)
	if type(value) == "table" and not seen[value] then
		seen[value] = true
		for key, inner in value do
			search(key, seen, where)
			search(inner, seen, where)
		end
	end
end
search(Levels, {}, "A level")
search(Crates, {}, "A crate")
search(BlackMarket, {}, "The Black Market")

-- Levels never end and give crates, not parts (DESIGN, "Levels"), so rotors took no place in them. A Rustbox can hold one.
local rotorInCrates = false
for _, choice in Crates.CHOICES do
	for _, chance in (Crates.chances(Crates.list.Rustbox, choice)) do
		rotorInCrates = rotorInCrates or chance.id == "JunkRotor"
	end
end
assert(rotorInCrates, "No Rustbox holds a Junk rotor")

print("ok: hover pads became rotors of the same grade, mechs lose only their pads, and no pad can be had")
