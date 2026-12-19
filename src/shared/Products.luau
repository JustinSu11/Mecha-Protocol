--!strict
-- What each Robux product gives. The prices are only on Roblox's side, in the Creator Dashboard.
local Products = {}

-- `id` is a crate or a part, and `count` is how many of it the player gets. A `deal` is the cheaper product of a part.
-- It is only sold while the part is in the Black Market.
export type Product = { kind: "Crate" | "Part", id: string, count: number, deal: boolean? }

-- Maps the product IDs from the Creator Dashboard to what they give. Never remove or change a product that was sold:
-- a purchase can still arrive weeks later, when the player comes back.
local list: { [number]: Product } = {}

Products.list = list

-- Parts above this grade only come from crates and fusing. Sold on their own they would cost more than 799 Robux.
Products.HIGHEST_PART_GRADE = 10

-- One way to buy something: the product, and how many the player gets.
export type Offer = { product: number, count: number }

-- Every way to buy a crate or a part for Robux, the smallest first.
function Products.offers(kind: "Crate" | "Part", id: string): { Offer }
	local offers: { Offer } = {}
	for product, gives in Products.list do
		if gives.kind == kind and gives.id == id and not gives.deal then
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
