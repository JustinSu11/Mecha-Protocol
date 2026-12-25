--!strict
-- The rules of the outfit editor that need no Roblox: what a pilot can wear, the text it is kept and shared as, and the
-- codes people read out to each other.
local Outfit = require("../src/shared/Outfit")

type Piece = Outfit.Piece

local function piece(slot: string, id: number, bundle: number?): Piece
	return { slot = slot, id = id, bundle = bundle }
end
local function empty(): Outfit.Outfit
	return { pieces = {} }
end
-- Every piece and the skin in one line, in a fixed order, so two outfits can be compared without using Outfit.write.
local function show(outfit: Outfit.Outfit): string
	local words = {}
	for _, item in outfit.pieces do
		table.insert(words, string.format("%s %.0f %.0f", item.slot, item.id, item.bundle or 0))
	end
	table.sort(words)
	return table.concat(words, ", ") .. " / " .. (outfit.skin or "no skin")
end
local function ids(outfit: Outfit.Outfit, slot: string): string
	local found: { number } = {}
	for _, item in outfit.pieces do
		if item.slot == slot then
			table.insert(found, item.id)
		end
	end
	table.sort(found)
	local words = {}
	for at, id in found do
		words[at] = string.format("%.0f", id)
	end
	return table.concat(words, " ")
end

-- Text there and back ---------------------------------------------------------------------------------------------------

local full: Outfit.Outfit = {
	pieces = {
		piece("Hat", 607702162),
		piece("Hat", 999999999999999),
		piece("HairAccessory", 123456789012345, 100000000000001),
		piece("Torso", 37754607, 279),
		piece("LeftArm", 37754511, 279),
		piece("Shirt", 1),
		piece("IdleAnimation", 507766666, 82),
	},
	skin = "a3a2a5",
}
local text = Outfit.write(full)
assert(not string.find(text, "e%+"), `An id was written rounded, so the wrong thing would load: {text}`)
local back = Outfit.read(text)
assert(back, `A real outfit can't be read back: {text}`)
assert(show(back) == show(full), `The outfit changed on the way: {show(back)}`)
local bare = Outfit.read(Outfit.write(empty()))
assert(bare and #bare.pieces == 0 and bare.skin == nil, "Wearing nothing can't be written and read")

-- What isn't an outfit --------------------------------------------------------------------------------------------------

local function refused(what: string, raw: unknown)
	assert(Outfit.read(raw) == nil, `Took {what} for an outfit: {string.sub(tostring(raw), 1, 80)}`)
end
refused("nothing", nil)
refused("a number", 5)
refused("a table", { "Hat:1" })
refused("a truth value", true)
local long: { string } = {}
for at = 1, 3 do
	table.insert(long, `Hat:{at}`)
end
assert(Outfit.read(table.concat(long, ";")), "Three hats are fine")
refused("a text over 2000 characters", "Shirt:1" .. string.rep("0", 2000))
refused("an unknown slot", "Banana:1")
refused("gear", "Gear:1")
refused("an emote", "EmoteAnimation:1")
for _, id in
	{
		"0",
		"-1",
		"1.5",
		"1e5",
		"0x10",
		" 5",
		"5 ",
		"1 000",
		"",
		"nan",
		"inf",
		"9007199254740994",
		"1" .. string.rep("0", 30),
	}
do
	refused(`the id "{id}"`, `Hat:{id}`)
	refused(`the bundle "{id}"`, `Torso:5:{id}`)
end
refused("the same hat twice", "Hat:7;Hat:7")
refused("the same hat twice, once from a bundle", "Hat:7;Hat:7:3")
refused("four hats", "Hat:1;Hat:2;Hat:3;Hat:4")
refused("two shirts", "Shirt:1;Shirt:2")
refused("two heads", "Head:1;Head:2")
refused("two walks", "WalkAnimation:1;WalkAnimation:2")
refused("two skins", "Skin:ffffff;Skin:000000")
refused("a short skin", "Skin:fff")
refused("a long skin", "Skin:fffffff")
refused("a skin that is no color", "Skin:gggggg")
refused("a skin with no color", "Skin")
refused("a skin with a colon too many", "Skin:ffffff:1")
refused("a slot with no id", "Hat")
refused("an extra colon", "Hat:1:2:3")
refused("a colon at the end", "Hat:1:")
refused("a semicolon at the end", "Hat:1;")
refused("a semicolon at the start", ";Hat:1")

-- How much a pilot can wear ---------------------------------------------------------------------------------------------

local accessories = {
	"Hat",
	"HairAccessory",
	"FaceAccessory",
	"NeckAccessory",
	"ShoulderAccessory",
	"FrontAccessory",
	"BackAccessory",
	"WaistAccessory",
}
for _, slot in accessories do
	local outfit = empty()
	for id = 1, 3 do
		outfit = Outfit.wear(outfit, { piece(slot, id) })
	end
	assert(ids(outfit, slot) == "1 2 3", `A pilot can't wear three of {slot}: {ids(outfit, slot)}`)
	outfit = Outfit.wear(outfit, { piece(slot, 4) })
	assert(ids(outfit, slot) == "2 3 4", `The fourth {slot} didn't take off the first one: {ids(outfit, slot)}`)
	assert(Outfit.read(Outfit.write(outfit)), `Three of {slot} can't be kept`)
end
local single = {
	"Shirt",
	"Pants",
	"TShirt",
	"LeftShoeAccessory",
	"RightShoeAccessory",
	"PantsAccessory",
	"ShortsAccessory",
	"TShirtAccessory",
	"ShirtAccessory",
	"DressSkirtAccessory",
	"SweaterAccessory",
	"JacketAccessory",
	"Head",
	"Torso",
	"LeftArm",
	"RightArm",
	"LeftLeg",
	"RightLeg",
	"Face",
	"ClimbAnimation",
	"FallAnimation",
	"IdleAnimation",
	"JumpAnimation",
	"RunAnimation",
	"SwimAnimation",
	"WalkAnimation",
}
for _, slot in single do
	local outfit = Outfit.wear(Outfit.wear(empty(), { piece(slot, 1) }), { piece(slot, 2) })
	assert(ids(outfit, slot) == "2", `A new {slot} didn't replace the old one: {ids(outfit, slot)}`)
	refused(`two of {slot}`, `{slot}:1;{slot}:2`)
end
local twice = Outfit.wear(Outfit.wear(empty(), { piece("Hat", 1) }), { piece("Hat", 1) })
assert(ids(twice, "Hat") == "1", `Putting on the same hat again doubled it: {ids(twice, "Hat")}`)
local three = Outfit.wear(empty(), { piece("Hat", 1), piece("Hat", 2), piece("Hat", 3) })
for id = 1, 3 do
	local again = Outfit.wear(three, { piece("Hat", id) })
	assert(ids(again, "Hat") == "1 2 3", `Putting on hat {id} again took one off: {ids(again, "Hat")}`)
end

-- Changing an outfit makes a new one ------------------------------------------------------------------------------------

local before: Outfit.Outfit = {
	pieces = { piece("Hat", 1), piece("Hat", 2), piece("Hat", 3), piece("Shirt", 4) },
	skin = "f5cd30",
}
local shown = show(before)
local function unchanged(what: string)
	assert(show(before) == shown and #before.pieces == 4, `{what} changed the outfit it was given: {show(before)}`)
end
local worn = Outfit.wear(before, { piece("Hat", 9), piece("Shirt", 8), piece("Hat", 1) })
unchanged("Putting something on")
assert(worn.skin == "f5cd30", "Putting something on lost the skin color")
local off = Outfit.takeOff(before, { piece("Hat", 2) })
unchanged("Taking something off")
assert(ids(off, "Hat") == "1 3" and ids(off, "Shirt") == "4" and off.skin == "f5cd30", `Took off wrong: {show(off)}`)
local painted = Outfit.paint(before, "a3a2a5")
unchanged("Painting")
assert(painted.skin == "a3a2a5" and #painted.pieces == 4, "Painting didn't only change the color")
assert(Outfit.paint(before, nil).skin == nil, "Can't go back to the skin of their avatar")

-- The lines of what they wear -------------------------------------------------------------------------------------------

local rows = Outfit.rows({
	pieces = {
		piece("IdleAnimation", 1),
		piece("Torso", 2),
		piece("Shirt", 3),
		piece("Hat", 4),
		piece("WalkAnimation", 5),
		piece("LeftArm", 6),
		piece("Hat", 7),
		piece("Head", 8, 500),
		piece("RightArm", 9, 500),
		piece("JacketAccessory", 10),
	},
})
local lines = {}
for _, row in rows do
	local found: { number } = {}
	for _, item in row.pieces do
		table.insert(found, item.id)
	end
	table.sort(found)
	table.insert(lines, `{row.group} {table.concat(found, "+")} {row.bundle or "-"}`)
end
local function lineAt(wanted: string): number
	local at = table.find(lines, wanted)
	assert(at, `The list has no line "{wanted}": {table.concat(lines, " | ")}`)
	return at
end
assert(#lines == 7, `Seven things to buy, but the list shows {#lines}: {table.concat(lines, " | ")}`)
local hat4, hat7 = lineAt("Accessories 4 -"), lineAt("Accessories 7 -")
local shirt, jacket = lineAt("Clothes 3 -"), lineAt("Clothes 10 -")
local loose, bundled = lineAt("Body 2+6 -"), lineAt("Body 8+9 500")
local moves = lineAt("Animations 1+5 -")
assert(
	math.max(hat4, hat7) < math.min(shirt, jacket)
		and math.max(shirt, jacket) < math.min(loose, bundled)
		and math.max(loose, bundled) < moves,
	`Wrong order, it should be accessories, clothes, body, animations: {table.concat(lines, " | ")}`
)

-- Codes -----------------------------------------------------------------------------------------------------------------

local code = Outfit.code(text)
assert(Outfit.code(text) == code and Outfit.code(Outfit.write(full)) == code, "The same outfit got two codes")
local made: { [string]: string } = {}
local count = 0
local function check(outfit: string)
	local its = Outfit.code(outfit)
	assert(#its == 8 and string.match(its, "^[ABCDEFGHJKLMNPQRSTUVWXYZ23456789]+$"), `A code people can't type: {its}`)
	assert(not made[its], `Two outfits share the code {its}, so one wears the other's: {made[its]} and {outfit}`)
	assert(Outfit.readCode(its) == its, `A code the game made can't be typed in: {its}`)
	made[its] = outfit
	count += 1
end
for id = 1, 10000 do
	check(`Hat:{id}`)
end
for id = 1, 5000 do
	check(`Hat:{607702162 + id};Shirt:{id};Skin:a3a2a5`)
end
for id = 1, 5000 do
	check(`Torso:37754607:{id};Pants:{id * 7}`)
end
assert(count == 20000)
assert(Outfit.readCode("ABCDEFGH") == "ABCDEFGH")
assert(Outfit.readCode("abcdefgh") == "ABCDEFGH", "Lower case isn't taken")
assert(Outfit.readCode("abcd-efgh") == "ABCDEFGH", "A dash isn't taken")
assert(Outfit.readCode(" ABCD EFGH ") == "ABCDEFGH", "Spaces aren't taken")
for what, raw in
	{
		short = "ABCDEFG",
		long = "ABCDEFGHJ",
		empty = "",
		["with an I"] = "ABCDEFGI",
		["with an O"] = "ABCDEFGO",
		["with a zero"] = "ABCDEFG0",
		["with a one"] = "ABCDEFG1",
		["with a small i"] = "abcdefgi",
		["with a dot"] = "ABCD.FGH",
		number = 23456789,
		list = { "ABCDEFGH" },
		truth = true,
	} :: { [string]: unknown }
do
	assert(Outfit.readCode(raw) == nil, `Took a code that is {what}`)
end
assert(Outfit.readCode(nil) == nil)

-- Kinds of the Marketplace ----------------------------------------------------------------------------------------------

assert(Outfit.slotOf("DynamicHead") == "Head", "The newer heads can't be worn")
assert(Outfit.slotOf("Head") == "Head" and Outfit.slotOf("Hat") == "Hat")
for _, kind in { "Gear", "EmoteAnimation", "Banana", "Skin" } do
	assert(Outfit.slotOf(kind) == nil, `A pilot could wear {kind}`)
end

-- Saved outfits ---------------------------------------------------------------------------------------------------------

local saved = Outfit.readSaved({ "Hat:3", 7, "Banana:1", "Hat:1", false, "Shirt:2;", "Hat:2" } :: { unknown })
assert(table.concat(saved, " ") == "Hat:3 Hat:1 Hat:2", `Saved outfits got lost or mixed: {table.concat(saved, " ")}`)
local many: { string } = {}
for id = 1, 30 do
	many[id] = `Hat:{id}`
end
local kept = Outfit.readSaved(many)
assert(#kept == 20 and kept[1] == "Hat:1" and kept[20] == "Hat:20", `Kept {#kept} outfits, the most is 20`)
for _, raw in { 5, "Hat:1", true } :: { unknown } do
	assert(#Outfit.readSaved(raw) == 0, `Read outfits out of {tostring(raw)}`)
end
assert(#Outfit.readSaved(nil) == 0)

print("ok outfit")
