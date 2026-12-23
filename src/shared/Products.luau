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
local list: { [number]: Product } = {}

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
