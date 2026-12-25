--!strict
-- One thing from Roblox's Marketplace, read from the answers of AvatarEditorService. Everything in them comes from
-- outside our game, so each field is checked, and what a pilot can't wear is nothing.
local Outfit = require("./Outfit")

local MarketItem = {}

-- `price` is in Robux, and nothing when it isn't for sale. `pieces` is what goes on the pilot.
export type Item = { id: number, isBundle: boolean, name: string, price: number?, pieces: { Outfit.Piece } }

local function readId(value: unknown): number?
	return if type(value) == "number" and Outfit.isId(value) then value else nil
end

-- What the player owns after a purchase window closed: the things they just got, and the ones Roblox says they already
-- had. `results` comes with MarketplaceService.PromptBulkPurchaseFinished.
function MarketItem.bought(results: unknown): { { id: number, isBundle: boolean } }
	local got: { { id: number, isBundle: boolean } } = {}
	local items = if type(results) == "table" then (results :: { [unknown]: unknown }).Items else nil
	for _, raw in if type(items) == "table" then items :: { [unknown]: unknown } else {} do
		if type(raw) ~= "table" then
			continue
		end
		local entry = raw :: { [unknown]: unknown }
		local id = readId(tonumber(entry.id))
		-- Both are items of an Enum, which end in their name.
		local status, kind = string.match(tostring(entry.status), "%w+$"), string.match(tostring(entry.type), "%w+$")
		if id and (status == "Success" or status == "AlreadyOwned") then
			table.insert(got, { id = id, isBundle = kind == "AvatarBundle" })
		end
	end
	return got
end

-- The order the cards start in, by its name in OutfitCatalog.SORTS. Best sellers only have to share a word with the
-- search, so "hard hat" would start with butterfly hats.
function MarketItem.startSort(words: string): string
	return if string.match(words, "%S") then "Best match" else "Best selling"
end

local function readPrice(from: { [unknown]: unknown }): number?
	local status = from.PriceStatus
	if status == "Free" then
		return 0
	elseif status == "Off Sale" or status == "No Resellers" then
		return nil
	end
	-- A sold out Limited has no price of its own any more, only the lowest one of its owners.
	for _, value in { from.Price, from.LowestPrice, from.LowestResalePrice } :: { unknown } do
		if type(value) == "number" and value > 0 then
			return value
		end
	end
	return nil
end

-- Reads one entry. See "Item Details Response" in Roblox's page on AvatarEditorService.
function MarketItem.read(raw: unknown): Item?
	if type(raw) ~= "table" then
		return nil
	end
	local from = raw :: { [unknown]: unknown }
	local id, name = readId(from.Id), from.Name
	if not id then
		return nil
	end
	local isBundle = from.ItemType == "Bundle"
	local pieces: { Outfit.Piece } = {}
	if isBundle then
		local inside = from.BundledItems
		for _, entry in if type(inside) == "table" then inside :: { [unknown]: unknown } else {} do
			if type(entry) == "table" then
				local part = entry :: { [unknown]: unknown }
				local partId, kind = readId(part.Id), part.AssetType
				local slot = if type(kind) == "string" then Outfit.slotOf(kind) else nil
				if partId and slot then
					table.insert(pieces, { slot = slot, id = partId, bundle = id })
				end
			end
		end
	else
		local kind = from.AssetType
		local slot = if type(kind) == "string" then Outfit.slotOf(kind) else nil
		if slot then
			pieces[1] = { slot = slot, id = id }
		end
	end
	if #pieces == 0 then
		return nil
	end
	return {
		id = id,
		isBundle = isBundle,
		name = if type(name) == "string" and name ~= "" then name else "No name",
		price = readPrice(from),
		pieces = pieces,
	}
end

-- Reads a page of them and leaves out what can't be worn.
function MarketItem.readAll(raw: unknown): { Item }
	local items: { Item } = {}
	for _, entry in if type(raw) == "table" then raw :: { [unknown]: unknown } else {} do
		local item = MarketItem.read(entry)
		if item then
			table.insert(items, item)
		end
	end
	return items
end

-- The id someone typed into the search, or nothing if they typed words. Short numbers are words, such as "67".
function MarketItem.typedId(text: string): number?
	return if string.match(text, "^%d%d%d%d%d+$") then readId(tonumber(text)) else nil
end

return MarketItem
