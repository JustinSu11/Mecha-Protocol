--!strict
-- Puts what a player bought with Robux into their save, together with the number of the purchase. Both are in the same
-- save, so one is never stored without the other.
local Products = require("./Products")
local SaveRecord = require("./SaveRecord")

local Purchases = {}

-- Adds a purchase to a save, unless it is already in there. Returns whether it was new.
function Purchases.add(save: SaveRecord.Save, purchase: string, product: Products.Product): boolean
	if table.find(save.receipts, purchase) then
		return false
	end
	local counts = if product.kind == "Crate" then save.crates else save.owned
	counts[product.id] = (counts[product.id] or 0) + product.count
	table.insert(save.receipts, purchase)
	if #save.receipts > SaveRecord.MOST_RECEIPTS then
		table.remove(save.receipts, 1)
	end
	return true
end

return Purchases
