--!strict
-- What each Robux product gives. The prices are only on Roblox's side, in the Creator Dashboard.
local Products = {}

export type Kind =
	"Crate"
	| "Part"
	| "Palette"
	| "Finish"
	| "MechSlot"
	| "StarterPack"
	| "SeasonPass"
	| "SeasonSkip"
	| "Clan"
	| "ServerBoost"
	| "Look"
	| "Banner"
	| "Pack"
	| "Overtime"
	| "Train"
	| "TrainRide"
-- `id` is the crate, part, palette, finish or mech look, "Scrap" or "XP" for a server boost, "Dance" for the first car of the Getaway, and empty for the other kinds.
-- `count` is how many the player gets, such as the levels of a season skip. One "Overtime" is good for several fights. A "Clan" product lets the buyer start one
-- clan. Neither a clan nor a server boost is ever a gift. A `deal` is the cheaper product of a part. It is only sold while the part is in the
-- Black Market. A `limited` palette has numbered copies and sells out. See LimitedStock. A `gift` goes to a friend of the buyer. `from` and `to` are the first and last day it is sold in UTC,
-- such as "2026-12-01", for holiday items.
export type Product = {
	kind: Kind,
	id: string,
	count: number,
	deal: boolean?,
	gift: boolean?,
	limited: boolean?,
	from: string?,
	to: string?,
}

-- Maps the product IDs from the Creator Dashboard to what they give. Never remove or change a product that was sold:
-- a purchase can still arrive weeks later, when the player comes back.
-- The season ones are off sale on Roblox until season 1 has its first day. The game doesn't offer a look until its pieces are in the place.
local list: { [number]: Product } = {
	[3750278304] = { kind = "StarterPack", id = "", count = 1 },
	[3750279372] = { kind = "StarterPack", id = "", count = 1, gift = true },
	[3750279304] = { kind = "SeasonPass", id = "", count = 1 },
	[3750279309] = { kind = "SeasonPass", id = "", count = 1, gift = true },
	[3750279317] = { kind = "SeasonSkip", id = "", count = 1 },
	[3750279318] = { kind = "SeasonSkip", id = "", count = 1, gift = true },
	[3750279326] = { kind = "SeasonSkip", id = "", count = 10 },
	[3750279330] = { kind = "SeasonSkip", id = "", count = 10, gift = true },
	[3750277211] = { kind = "Crate", id = "Rustbox", count = 1 },
	[3750279490] = { kind = "Crate", id = "Rustbox", count = 1, gift = true },
	[3750277766] = { kind = "Crate", id = "Rustbox", count = 3 },
	[3750279496] = { kind = "Crate", id = "Rustbox", count = 3, gift = true },
	[3750277772] = { kind = "Crate", id = "Rustbox", count = 10 },
	[3750279502] = { kind = "Crate", id = "Rustbox", count = 10, gift = true },
	[3750277775] = { kind = "Crate", id = "Lockbox", count = 1 },
	[3750279512] = { kind = "Crate", id = "Lockbox", count = 1, gift = true },
	[3750277781] = { kind = "Crate", id = "Lockbox", count = 3 },
	[3750279518] = { kind = "Crate", id = "Lockbox", count = 3, gift = true },
	[3750277788] = { kind = "Crate", id = "Lockbox", count = 10 },
	[3750279524] = { kind = "Crate", id = "Lockbox", count = 10, gift = true },
	[3750277794] = { kind = "Crate", id = "Warden", count = 1 },
	[3750279529] = { kind = "Crate", id = "Warden", count = 1, gift = true },
	[3750277802] = { kind = "Crate", id = "Warden", count = 3 },
	[3750279536] = { kind = "Crate", id = "Warden", count = 3, gift = true },
	[3750277813] = { kind = "Crate", id = "Warden", count = 10 },
	[3750279547] = { kind = "Crate", id = "Warden", count = 10, gift = true },
	[3750277819] = { kind = "Crate", id = "Doomsday", count = 1 },
	[3750279556] = { kind = "Crate", id = "Doomsday", count = 1, gift = true },
	[3750277825] = { kind = "Crate", id = "Doomsday", count = 3 },
	[3750279568] = { kind = "Crate", id = "Doomsday", count = 3, gift = true },
	[3750277833] = { kind = "Crate", id = "Doomsday", count = 10 },
	[3750279579] = { kind = "Crate", id = "Doomsday", count = 10, gift = true },
	[3750277839] = { kind = "Crate", id = "Contraband", count = 1 },
	[3750279585] = { kind = "Crate", id = "Contraband", count = 1, gift = true },
	[3750277845] = { kind = "Crate", id = "Contraband", count = 3 },
	[3750279593] = { kind = "Crate", id = "Contraband", count = 3, gift = true },
	[3750277852] = { kind = "Crate", id = "Contraband", count = 10 },
	[3750279599] = { kind = "Crate", id = "Contraband", count = 10, gift = true },
	[3750277859] = { kind = "Crate", id = "Kingpin", count = 1 },
	[3750279607] = { kind = "Crate", id = "Kingpin", count = 1, gift = true },
	[3750277862] = { kind = "Crate", id = "Kingpin", count = 3 },
	[3750279613] = { kind = "Crate", id = "Kingpin", count = 3, gift = true },
	[3750277869] = { kind = "Crate", id = "Kingpin", count = 10 },
	[3750279617] = { kind = "Crate", id = "Kingpin", count = 10, gift = true },
	[3750278308] = { kind = "Palette", id = "Frostbite", count = 1 },
	[3750279427] = { kind = "Palette", id = "Frostbite", count = 1, gift = true },
	[3750278317] = { kind = "Palette", id = "Wasteland", count = 1 },
	[3750279431] = { kind = "Palette", id = "Wasteland", count = 1, gift = true },
	[3750278325] = { kind = "Palette", id = "Biohazard", count = 1 },
	[3750279435] = { kind = "Palette", id = "Biohazard", count = 1, gift = true },
	[3750278336] = { kind = "Palette", id = "Furnace", count = 1 },
	[3750279440] = { kind = "Palette", id = "Furnace", count = 1, gift = true },
	[3750278342] = { kind = "Palette", id = "Neon", count = 1 },
	[3750279443] = { kind = "Palette", id = "Neon", count = 1, gift = true },
	[3750278346] = { kind = "Palette", id = "Regal", count = 1 },
	[3750279449] = { kind = "Palette", id = "Regal", count = 1, gift = true },
	[3750278352] = { kind = "Palette", id = "Surplus", count = 1 },
	[3750279457] = { kind = "Palette", id = "Surplus", count = 1, gift = true },
	[3750278358] = { kind = "Palette", id = "Candy", count = 1 },
	[3750279462] = { kind = "Palette", id = "Candy", count = 1, gift = true },
	[3750278363] = { kind = "Palette", id = "Abyss", count = 1 },
	[3750279468] = { kind = "Palette", id = "Abyss", count = 1, gift = true },
	[3750278367] = { kind = "Palette", id = "Graveyard", count = 1 },
	[3750279472] = { kind = "Palette", id = "Graveyard", count = 1, gift = true },
	[3750278375] = { kind = "Palette", id = "Aurora", count = 1 },
	[3750279477] = { kind = "Palette", id = "Aurora", count = 1, gift = true },
	[3750278380] = { kind = "Palette", id = "Circus", count = 1 },
	[3750279486] = { kind = "Palette", id = "Circus", count = 1, gift = true },
	[3750278388] = { kind = "Finish", id = "Rust", count = 1 },
	[3750279409] = { kind = "Finish", id = "Rust", count = 1, gift = true },
	[3750278393] = { kind = "Finish", id = "Tread", count = 1 },
	[3750279415] = { kind = "Finish", id = "Tread", count = 1, gift = true },
	[3750278398] = { kind = "Finish", id = "Foil", count = 1 },
	[3750279421] = { kind = "Finish", id = "Foil", count = 1, gift = true },
	[3750278404] = { kind = "Finish", id = "Concrete", count = 1 },
	[3750279424] = { kind = "Finish", id = "Concrete", count = 1, gift = true },
	[3750278409] = { kind = "MechSlot", id = "", count = 1 },
	[3750279378] = { kind = "MechSlot", id = "", count = 1, gift = true },
	[3750278412] = { kind = "Pack", id = "Welder", count = 1 },
	[3750279384] = { kind = "Pack", id = "Welder", count = 1, gift = true },
	[3750279336] = { kind = "Pack", id = "SeasonStart", count = 1 },
	[3750279362] = { kind = "Pack", id = "Looks", count = 1 },
	[3750279367] = { kind = "Pack", id = "Looks", count = 1, gift = true },
	[3750279339] = { kind = "Pack", id = "WholeSeason", count = 1 },
	[3750279345] = { kind = "Look", id = "Overgrown", count = 1 },
	[3750279350] = { kind = "Look", id = "Overgrown", count = 1, gift = true },
	[3750279352] = { kind = "Look", id = "Blueprint", count = 1 },
	[3750279355] = { kind = "Look", id = "Blueprint", count = 1, gift = true },
	[3750278417] = { kind = "Banner", id = "Wreck", count = 1 },
	[3750279396] = { kind = "Banner", id = "Wreck", count = 1, gift = true },
	[3750278421] = { kind = "Overtime", id = "", count = 1 },
	[3750279404] = { kind = "Overtime", id = "", count = 1, gift = true },
	[3750278426] = { kind = "ServerBoost", id = "Scrap", count = 1 },
	[3750278435] = { kind = "ServerBoost", id = "XP", count = 1 },
	[3750278439] = { kind = "Clan", id = "", count = 1 },
	[3750278444] = { kind = "Palette", id = "MoltenSlag", count = 1, limited = true },
	[3750278449] = { kind = "Palette", id = "CoolantLeak", count = 1, limited = true },
	[3750278460] = { kind = "Palette", id = "GildedWreck", count = 1, limited = true },
}

Products.list = list

-- Parts above this grade only come from crates and fusing. Sold on their own they would cost more than 799 Robux.
Products.HIGHEST_PART_GRADE = 10

-- One way to buy something: the product, and how many the player gets.
export type Offer = { product: number, count: number }

-- What a save calls something the player can have only once, such as "PaletteFrostbite".
function Products.key(product: Product): string
	return product.kind .. product.id
end

-- Whether today is one of the days a product is sold on. `now` is in seconds, as given by os.time.
function Products.isInSeason(product: Product, now: number): boolean
	-- Written this way, an earlier day is also an earlier text.
	local today = os.date("!%Y-%m-%d", now) :: string
	return (product.from == nil or today >= product.from) and (product.to == nil or today <= product.to)
end

-- Every way a player can buy something for themselves today, the smallest first.
function Products.offers(kind: Kind, id: string): { Offer }
	local offers: { Offer } = {}
	for product, gives in Products.list do
		local isNormal = not gives.deal and not gives.gift
		if gives.kind == kind and gives.id == id and isNormal and Products.isInSeason(gives, os.time()) then
			table.insert(offers, { product = product, count = gives.count })
		end
	end
	table.sort(offers, function(a: Offer, b: Offer)
		return a.count < b.count
	end)
	return offers
end

-- A part the Black Market can sell: its cheaper product, and the one with its normal price.
export type Deal = { id: string, product: number, normal: number }

-- Every part with both products, in the same order on every server.
function Products.deals(): { Deal }
	local deals: { Deal } = {}
	for product, gives in Products.list do
		local normal = if gives.deal then Products.offers("Part", gives.id)[1] else nil
		if normal then
			table.insert(deals, { id = gives.id, product = product, normal = normal.product })
		end
	end
	table.sort(deals, function(a: Deal, b: Deal)
		return a.product < b.product
	end)
	return deals
end

return Products
