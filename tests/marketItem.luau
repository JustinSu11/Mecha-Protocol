--!strict
-- What Roblox's Marketplace answers becomes something a pilot can wear and buy, whatever is wrong in it. The answers
-- have the shape of "Item Details Response" on Roblox's page about AvatarEditorService.
local fs = require("@lune/fs")
local MarketItem = require("../src/shared/MarketItem")
local Outfit = require("../src/shared/Outfit")

-- One of Roblox's own hats.
local hat = MarketItem.read({
	Id = 607702162,
	ItemType = "Asset",
	AssetType = "Hat",
	Name = "Roblox Baseball Cap",
	Price = 95,
	CreatorName = "Roblox",
})
assert(hat, "A hat can't be read")
assert(hat.id == 607702162 and not hat.isBundle and hat.name == "Roblox Baseball Cap" and hat.price == 95)
assert(#hat.pieces == 1 and hat.pieces[1].slot == "Hat" and hat.pieces[1].id == 607702162)
assert(hat.pieces[1].bundle == nil, "A hat isn't sold in a bundle")

-- A body is sold whole: every limb goes on, knows its bundle, and the ready-made outfit in it is left out.
local body = MarketItem.read({
	Id = 279,
	ItemType = "Bundle",
	BundleType = "BodyParts",
	Name = "A body",
	Price = 250,
	BundledItems = {
		{ Id = 11, Name = "Torso", Type = "Asset", AssetType = "Torso" },
		{ Id = 12, Name = "Left Arm", Type = "Asset", AssetType = "LeftArm" },
		{ Id = 13, Name = "Head", Type = "Asset", AssetType = "DynamicHead" },
		{ Id = 14, Name = "The whole look", Type = "UserOutfit" },
	},
})
assert(body and body.isBundle and #body.pieces == 3, "A body has the wrong pieces")
for _, piece in body.pieces do
	assert(piece.bundle == 279, "A limb doesn't know what it is sold in")
end
local rows = Outfit.rows(Outfit.wear({ pieces = {} }, body.pieces))
assert(#rows == 1 and rows[1].bundle == 279, "A worn body isn't one line to buy")

-- What it costs. Roblox writes 0 both for free things and for ones that aren't for sale.
local function priceOf(fields: { [string]: unknown }): number?
	local raw: { [string]: unknown } = { Id = 5, ItemType = "Asset", AssetType = "Hat", Name = "A hat" }
	for name, value in fields do
		raw[name] = value
	end
	local item = MarketItem.read(raw)
	assert(item, "A hat with an odd price can't be read")
	return item.price
end
assert(priceOf({ Price = 0, PriceStatus = "Free" }) == 0, "A free hat isn't free")
assert(priceOf({ Price = 0, PriceStatus = "Off Sale" }) == nil, "A hat that isn't for sale has a price")
assert(priceOf({ Price = 0, PriceStatus = "No Resellers" }) == nil, "A sold out hat has a price")
assert(priceOf({ Price = 0 }) == nil, "A hat without a price has one")
assert(priceOf({ Price = "95" }) == nil, "A price that is no number counts")
assert(priceOf({ Price = 0, LowestPrice = 1500 }) == 1500, "A sold out Limited doesn't cost what its owners ask")

-- Nothing for what can't be worn, and nothing breaks on nonsense.
for _, raw in
	{
		"hat",
		{},
		{ Id = 5, ItemType = "Asset", AssetType = "Gear", Name = "A sword" },
		{ Id = 5, ItemType = "Asset", Name = "No kind" },
		{ Id = "5", ItemType = "Asset", AssetType = "Hat" },
		{ Id = -5, ItemType = "Asset", AssetType = "Hat" },
		{ Id = 5, ItemType = "Bundle", Name = "Empty" },
		{ Id = 5, ItemType = "Bundle", BundledItems = { "a", { Id = 6 } } },
	} :: { unknown }
do
	assert(MarketItem.read(raw) == nil, "Something that can't be worn got through")
end
assert(#MarketItem.readAll({ { Id = 5, ItemType = "Asset", AssetType = "Hat" }, "nonsense" }) == 1)
assert(#MarketItem.readAll(nil) == 0)

-- A long number in the search is an id. Words, and numbers that are words, are not.
assert(MarketItem.typedId("607702162") == 607702162)
for _, text in { "", "hat", "67", "2026", "607702162 hat", "1.5", "-607702162", "99999999999999999999" } do
	assert(MarketItem.typedId(text) == nil, `"{text}" counts as an id`)
end

-- After a purchase window closed. The shape is the one on Roblox's page about PromptBulkPurchaseFinished: ids are text.
local STATUS, KIND = "Enum.MarketplaceItemPurchaseStatus.", "Enum.MarketplaceProductType."
local got = MarketItem.bought({
	RobuxSpent = 95,
	Items = {
		{ type = `{KIND}AvatarAsset`, id = "607702162", status = `{STATUS}Success` },
		{ type = `{KIND}AvatarBundle`, id = "356", status = `{STATUS}AlreadyOwned` },
		{ type = `{KIND}AvatarAsset`, id = "376527115", status = `{STATUS}InsufficientRobux` },
		{ type = `{KIND}AvatarAsset`, id = "376527500", status = `{STATUS}SystemError` },
		"nonsense",
	} :: { unknown },
})
assert(#got == 2, `{#got} of the two things they own now count as theirs`)
assert(got[1].id == 607702162 and not got[1].isBundle, "A hat they bought isn't theirs")
assert(got[2].id == 356 and got[2].isBundle, "A bundle they already had isn't theirs")
for _, results in { "closed", {}, { Items = "none" } } :: { unknown } do
	assert(#MarketItem.bought(results) == 0, "A window closed without buying gave them something")
end
assert(#MarketItem.bought(nil) == 0)

-- "hard hat" by Best selling started with a butterfly hat in Studio, and by Best match with a hard hat.
assert(MarketItem.startSort("hard hat") == "Best match", "A search doesn't start with what fits it best")
assert(MarketItem.startSort("") == "Best selling" and MarketItem.startSort("  ") == "Best selling")
local catalog = fs.readFile("src/client/OutfitCatalog.luau")
for _, words in { "", "hat" } do
	local name = MarketItem.startSort(words)
	assert(string.find(catalog, `name = "{name}"`, 1, true), `There is no order called {name}`)
end
print("ok: what the Marketplace answers can be worn and bought")
