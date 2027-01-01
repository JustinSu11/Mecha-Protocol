--!strict
-- The colors of the screens. Justin picked "Dark gray, green shop" on 2026-12-24: quiet greys, white for what is picked,
-- and one green that only means the shop, a deal or buying. The numbers below are from the pictures he picked from and
-- from WCAG 2.1: small text needs a contrast of 4.5 to 1, and big text, edges and buttons that are off need 3 to 1.
local fs = require("@lune/fs")
local Grades = require("../src/shared/Grades")
local ScreenColors = require("../src/shared/ScreenColors")
local TextColor = require("../src/shared/TextColor")

local list, looks = ScreenColors.list, ScreenColors.looks
local SMALL, BIG = 4.5, 3

-- The picked colors.
assert(list.steel == "#24272c" and list.plate == "#33373e", "the panels aren't the picked dark greys")
assert(list.sell == "#3ddc62", "the shop isn't the picked green")
assert(looks.Hot.color == list.sell, "the buy button isn't the green of the shop")

local function reads(name: string, text: string, back: string, least: number)
	local contrast = TextColor.contrast(text, back)
	assert(contrast >= least, `{name}: a contrast of {contrast} instead of {least}`)
end

-- Every kind of text on everything it can lie on.
local backs =
	{ panel = list.steel, plate = list.plate, header = list.base, well = list.well, ["picked row"] = list.picked }
for name, back in backs do
	reads(`text on a {name}`, list.bone, back, SMALL)
	reads(`quiet text on a {name}`, list.dim, back, SMALL)
	reads(`a warning on a {name}`, list.warn, back, SMALL)
	reads(`Scrap on a {name}`, list.scrap, back, SMALL)
	reads(`a price that is too high on a {name}`, list.short, back, SMALL)
end
-- Since 2027-01-01 light letters have a black stroke around them (Justin's wish), and then the stroke is what they have
-- to stand out from, and the stroke from the button.
for name, look in looks do
	if TextColor.contrast(look.text, look.color) >= SMALL then
		continue
	end
	reads(`the text of a {name} button on its stroke`, look.text, list.stroke, SMALL)
	reads(`the stroke on a {name} button`, list.stroke, look.color, SMALL)
end
for name, back in { squad = list.mine, others = list.others } do
	reads(`a name in the results of the {name}`, list.bone, back, SMALL)
end
for grade, color in Grades.colors do
	reads(`the name on the strip of grade {grade}`, list.ink, color, SMALL)
end
-- The shop button has to stand out from the panels and buttons around it, and a picked thing from the rest.
for name, back in { panel = list.steel, plate = list.plate, button = looks.Plain.color } do
	reads(`the green next to a {name}`, list.sell, back, BIG)
	reads(`a picked thing next to a {name}`, list.on, back, BIG)
	reads(`the edge of a picked thing on a {name}`, list.head, back, BIG)
end

-- Green stays rare: only the shared pieces that sell something use it. A screen gets it by asking them for a buy button
-- or a deal tag. The old orange, which stood for ten things at once, is gone. Ui.luau is only the base of ShopUi.
-- The hangar's two offers, the starter pack and a saved part the player can pay, have a buy button of their own.
local SELLS = {
	["ShopUi.luau"] = true,
	["BuyButton.luau"] = true,
	["OfferCard.luau"] = true,
	["HangarMenu.luau"] = true,
	["StarterOffer.luau"] = true,
	["HangarHead.luau"] = true,
}
for _, file in fs.readDir("src/client") do
	if string.sub(file, -5) ~= ".luau" or file == "Ui.luau" then
		continue
	end
	local text = string.lower(fs.readFile(`src/client/{file}`))
	if not SELLS[file] then
		assert(
			not string.find(text, "colors%.sell%f[%W]") and not string.find(text, list.sell, 1, true),
			`{file} uses the green of the shop`
		)
	end
	assert(not string.find(text, "#f7941d", 1, true), `{file} still has the old orange`)
end
print("ok: the colors of the screens can be read, and green only sells")
