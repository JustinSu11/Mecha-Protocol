--!strict
-- Asks Roblox's Marketplace: what there is to wear, what it costs and what the player owns. Every function here waits
-- for Roblox, and remembers what it heard until the player leaves.
local AvatarEditorService = game:GetService("AvatarEditorService")
local MarketplaceService = game:GetService("MarketplaceService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local MarketItem = require(Shared:WaitForChild("MarketItem"))
local Outfit = require(Shared:WaitForChild("Outfit"))

local OutfitCatalog = {}

-- One small button above the cards: a kind of thing to wear.
export type Chip = { name: string, assets: { Enum.AvatarAssetType }?, bundles: { Enum.BundleType }? }
export type Sort = { name: string, by: Enum.CatalogSortType }
-- The next cards of a search, or nothing when Roblox couldn't be reached. `isLast` when there are no more.
export type More = () -> ({ MarketItem.Item }?, boolean)

local Asset, Bundle = Enum.AvatarAssetType, Enum.BundleType
-- The one chip that isn't from the Marketplace: the colors to pick from are Outfit.SKINS.
OutfitCatalog.SKIN = "Skin"
OutfitCatalog.CHIPS = {
	Body = {
		{ name = "Bodies", bundles = { Bundle.BodyParts, Bundle.DynamicHeadAvatar } },
		{ name = "Heads", bundles = { Bundle.DynamicHead } },
		{ name = OutfitCatalog.SKIN },
	},
	Clothes = {
		{ name = "Shirts", assets = { Asset.ShirtAccessory, Asset.TShirtAccessory, Asset.SweaterAccessory } },
		{ name = "Jackets", assets = { Asset.JacketAccessory } },
		{ name = "Pants", assets = { Asset.PantsAccessory, Asset.ShortsAccessory } },
		{ name = "Skirts", assets = { Asset.DressSkirtAccessory } },
		{ name = "Shoes", bundles = { Bundle.Shoes } },
		-- The older, flat clothes, which are printed on the body.
		{ name = "Classic", assets = { Asset.Shirt, Asset.Pants, Asset.TShirt } },
	},
	Accessories = {
		{ name = "Hats", assets = { Asset.Hat } },
		{ name = "Hair", assets = { Asset.HairAccessory } },
		{ name = "Face", assets = { Asset.FaceAccessory } },
		{ name = "Neck", assets = { Asset.NeckAccessory } },
		{ name = "Shoulder", assets = { Asset.ShoulderAccessory } },
		{ name = "Front", assets = { Asset.FrontAccessory } },
		{ name = "Back", assets = { Asset.BackAccessory } },
		{ name = "Waist", assets = { Asset.WaistAccessory } },
	},
	Animations = {
		{ name = "Packs", bundles = { Bundle.Animations } },
	},
} :: { [Outfit.Group]: { Chip } }

OutfitCatalog.SORTS = {
	{ name = "Best selling", by = Enum.CatalogSortType.Bestselling },
	{ name = "Best match", by = Enum.CatalogSortType.Relevance },
	{ name = "Most liked", by = Enum.CatalogSortType.MostFavorited },
	{ name = "Newest", by = Enum.CatalogSortType.RecentlyCreated },
	{ name = "Low price", by = Enum.CatalogSortType.PriceLowToHigh },
	{ name = "High price", by = Enum.CatalogSortType.PriceHighToLow },
} :: { Sort }

-- How many cards one page of a search has. Roblox takes 10, 28, 30, 60 or 120.
local PAGE = 30
-- How many of the bundles a piece can be in are looked at.
local FEW = 10

local items: { [string]: MarketItem.Item } = {}
local owned: { [string]: boolean } = {}

local function keyOf(id: number, isBundle: boolean): string
	return string.format("%s %.0f", if isBundle then "bundle" else "asset", id)
end

local function keep(list: { MarketItem.Item }): { MarketItem.Item }
	for _, item in list do
		items[keyOf(item.id, item.isBundle)] = item
	end
	return list
end

-- What one thing is called and costs, if someone has already asked for it.
function OutfitCatalog.known(id: number, isBundle: boolean): MarketItem.Item?
	return items[keyOf(id, isBundle)]
end

-- Whether the player owns it, or nothing while nobody has asked.
function OutfitCatalog.owns(id: number, isBundle: boolean): boolean?
	return owned[keyOf(id, isBundle)]
end

-- Looks one thing up. Nothing if it doesn't exist, can't be worn or Roblox can't be reached.
function OutfitCatalog.look(id: number, isBundle: boolean): MarketItem.Item?
	local have = OutfitCatalog.known(id, isBundle)
	if have then
		return have
	end
	local ok, raw = pcall(function(): unknown
		local kind = if isBundle then Enum.AvatarItemType.Bundle else Enum.AvatarItemType.Asset
		return AvatarEditorService:GetItemDetailsAsync(id, kind)
	end)
	local item = if ok then MarketItem.read(raw) else nil
	if item then
		keep({ item })
	end
	return item
end

-- Asks whether the player owns it. Returns whether Roblox answered.
function OutfitCatalog.checkOwned(id: number, isBundle: boolean): boolean
	local key = keyOf(id, isBundle)
	if owned[key] ~= nil then
		return true
	end
	local ok, isTheirs = pcall(function(): boolean
		local player = Players.LocalPlayer
		return if isBundle
			then MarketplaceService:PlayerOwnsBundleAsync(player, id)
			else MarketplaceService:PlayerOwnsAssetAsync(player, id)
	end)
	if ok then
		owned[key] = isTheirs
	end
	return ok
end

-- After a purchase window closed: what they got is theirs at once, because Roblox can take a while to say so when it is
-- asked. Everything else they didn't own gets asked again.
function OutfitCatalog.bought(results: unknown)
	for key, isTheirs in owned do
		if not isTheirs then
			owned[key] = nil
		end
	end
	for _, got in MarketItem.bought(results) do
		owned[keyOf(got.id, got.isBundle)] = true
	end
end

-- The bundles a body part or a move is sold in, the oldest first.
local function bundlesOf(id: number): { MarketItem.Item }
	local ok, raw = pcall(function(): unknown
		return AvatarEditorService:GetBundlesByAssetIdAsync(id, FEW):GetCurrentPage()
	end)
	return if ok then keep(MarketItem.readAll(raw)) else {}
end

-- The same outfit, with each body part and move that nobody knows the bundle of under one that is for sale. `own` is
-- left alone, because the player already has it. An outfit from someone else's code needs this.
function OutfitCatalog.complete(outfit: Outfit.Outfit, own: Outfit.Outfit): Outfit.Outfit
	local pieces: { Outfit.Piece } = {}
	-- The bundles found so far, by the ids of what is in them.
	local found: { [number]: number } = {}
	for at, piece in outfit.pieces do
		local group = Outfit.SLOTS[piece.slot].group
		pieces[at] = piece
		if piece.bundle or (group ~= "Body" and group ~= "Animations") or Outfit.wears(own, { piece }) then
			continue
		end
		if not found[piece.id] then
			for _, bundle in bundlesOf(piece.id) do
				if bundle.price then
					for _, inside in bundle.pieces do
						found[inside.id] = found[inside.id] or bundle.id
					end
				end
			end
		end
		pieces[at] = { slot = piece.slot, id = piece.id, bundle = found[piece.id] }
	end
	return { pieces = pieces, skin = outfit.skin }
end

-- Starts a search and returns the function that gets its next cards. A number finds the thing with that id, whatever
-- kind it is.
function OutfitCatalog.search(chip: Chip, text: string, sort: Sort): More
	local id = MarketItem.typedId(text)
	if id then
		return function()
			local list: { MarketItem.Item } = {}
			for _, isBundle in { false, true } do
				local item = OutfitCatalog.look(id, isBundle)
				if item then
					table.insert(list, item)
				end
			end
			return list, true
		end
	end
	local pages: CatalogPages? = nil
	return function()
		local ok, raw, isLast = pcall(function(): (unknown, boolean)
			local open = pages
			if open then
				if open.IsFinished then
					return {}, true
				end
				open:AdvanceToNextPageAsync()
				return open:GetCurrentPage(), open.IsFinished
			end
			local ask = CatalogSearchParams.new()
			ask.SearchKeyword = text
			ask.SortType = sort.by
			ask.Limit = PAGE
			if chip.assets then
				ask.AssetTypes = chip.assets
			end
			if chip.bundles then
				ask.BundleTypes = chip.bundles
			end
			local new = AvatarEditorService:SearchCatalogAsync(ask)
			pages = new
			return new:GetCurrentPage(), new.IsFinished
		end)
		if not ok then
			return nil, false
		end
		return keep(MarketItem.readAll(raw)), isLast
	end
end

return OutfitCatalog
