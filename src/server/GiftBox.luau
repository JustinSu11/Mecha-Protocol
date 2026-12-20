--!strict
-- The gifts that wait for a player. They have a store of their own, because only the server a player is on may write
-- that player's save.
local GiftBox = {}

-- `id` is the number of the purchase, `product` the product ID, and `from` the user ID of the buyer.
export type Gift = { id: string, product: number, from: number }

-- Reads a stored box without trusting it. Returns nothing if any of it is wrong.
function GiftBox.read(raw: unknown): { Gift }?
	if raw == nil then
		return {}
	end
	if type(raw) ~= "table" then
		return nil
	end
	local gifts: { Gift } = {}
	for _, item in raw :: { [unknown]: unknown } do
		if type(item) ~= "table" then
			return nil
		end
		local data = item :: { [string]: unknown }
		local id, product, from = data.id, data.product, data.from
		if type(id) ~= "string" or type(product) ~= "number" or type(from) ~= "number" then
			return nil
		end
		table.insert(gifts, { id = id, product = product, from = from })
	end
	return gifts
end

-- The box with one more gift. A gift that is already in there isn't added again.
function GiftBox.with(gifts: { Gift }, gift: Gift): { Gift }
	for _, other in gifts do
		if other.id == gift.id then
			return gifts
		end
	end
	local more = table.clone(gifts)
	table.insert(more, gift)
	return more
end

-- The box without the gifts in `taken`, which maps purchase numbers to true.
function GiftBox.without(gifts: { Gift }, taken: { [string]: boolean }): { Gift }
	local left: { Gift } = {}
	for _, gift in gifts do
		if not taken[gift.id] then
			table.insert(left, gift)
		end
	end
	return left
end

return GiftBox
