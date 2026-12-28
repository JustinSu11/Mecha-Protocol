--!strict
-- What players earn has a picture on every screen, and a big reward of Scrap doesn't look like a small one.
local UiImages = require("../src/client/UiImages")

for _, name in { "Scrap", "ScrapPile", "ScrapHeap", "Xp" } do
	assert(UiImages.icon(name), `{name} has no picture`)
end
assert(UiImages.scrapReward(300) == UiImages.icon("ScrapPile"), "300 Scrap is a handful")
assert(UiImages.scrapReward(1500) == UiImages.icon("ScrapHeap"), "1,500 Scrap is a heap")
assert(UiImages.scrapReward(300) ~= UiImages.scrapReward(1500), "1,500 Scrap looks like 300")

print("Scrap rewards look like their size")
