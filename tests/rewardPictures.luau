--!strict
-- A reward of Scrap looks like its size, from a handful to a heap, and never like nothing: until those pictures are
-- uploaded, the icon of Scrap stands in for them.
local UiImages = require("../src/client/UiImages")

local icons = UiImages.icons
icons.Scrap, icons.ScrapPile, icons.ScrapHeap = "1", "2", "3"
assert(UiImages.scrapReward(300) == "rbxassetid://2", "300 Scrap is a handful")
assert(UiImages.scrapReward(1500) == "rbxassetid://3", "1,500 Scrap is a heap")
icons.ScrapPile, icons.ScrapHeap = "", ""
for _, amount in { 300, 1500 } do
	assert(UiImages.scrapReward(amount) == "rbxassetid://1", `{amount} Scrap shows nothing without its own picture`)
end

print("Scrap rewards look like their size")
