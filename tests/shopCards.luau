--!strict
-- A click on a card on the shop's first page opens exactly what the card shows, not only its tab. And with Reduce
-- Motion on, the shop's cards stand still (docs/screens/README.md). The screens only run in Roblox, so this reads them.
local fs = require("@lune/fs")

local function has(file: string, text: string, why: string)
	assert(string.find(fs.readFile(`src/client/{file}.luau`), text, 1, true), why)
end

has("HangarMenu", "show(item)", "A card can't say which part or crate to open")
has("HangarMenu", "open(item)", "The tab doesn't hear which part or crate to open")
has("FeaturedScreen", "HangarMenu.open(opens[at], items[at])", "A card only opens its tab")
has("FeaturedScreen", 'opens[at], items[at] = "Black Market", offer.id', "A deal's card doesn't open its part")
-- "Open your crates" is about all of them, so it opens the list.
has("FeaturedScreen", "items[at] = if crates > 0 then nil else SHOWN_CRATE", "A crate's card doesn't open its crate")
has("MarketScreen", "wanted = item", "The Black Market doesn't pick the part that was clicked")
has("CrateScreen", "viewing = item", "The Crates tab doesn't show the crate that was clicked")

local ui = fs.readFile("src/client/ShopUi.luau")
local tweens, stilled = 0, 0
for _ in string.gmatch(ui, "TweenService%s*:Create%(%s*[sl]%a+,") do
	tweens += 1
end
for _ in string.gmatch(ui, "not GuiService%.ReducedMotionEnabled then%s+TweenService%s*:Create") do
	stilled += 1
end
assert(tweens == 2 and stilled == 2, "A shop card keeps moving with Reduce Motion on")
print("ok: the first page's cards open what they show, and stand still with Reduce Motion")
