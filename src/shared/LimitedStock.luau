--!strict
-- The count of one limited palette: who bought a copy, in order, and who has the purchase window open right now. All
-- servers share one record for each palette. These functions only change that record. LimitedShop stores it.
local LimitedStock = {}

LimitedStock.COPIES = 500
-- A copy stays set aside this many seconds for a buyer whose purchase window never reported back.
LimitedStock.HOLD_FOR = 3600

-- `sold` has the user IDs in the order they bought, so a place in it is the number on that copy. `holds` has when each
-- user ID opened the purchase window.
export type Record = { sold: { number }, holds: { [string]: number } }

-- Reads a stored record without trusting it. Returns nothing if any of it is wrong, and then nothing may be written.
function LimitedStock.read(raw: unknown): Record?
	if raw == nil then
		return { sold = {}, holds = {} }
	end
	local data: { [string]: unknown } = if type(raw) == "table" then raw :: { [string]: unknown } else {}
	if type(data.sold) ~= "table" or type(data.holds) ~= "table" then
		return nil
	end
	local record: Record = { sold = {}, holds = {} }
	for _, user in data.sold :: { unknown } do
		if type(user) ~= "number" then
			return nil
		end
		table.insert(record.sold, user)
	end
	for user, since in data.holds :: { [unknown]: unknown } do
		if type(user) ~= "string" or type(since) ~= "number" then
			return nil
		end
		record.holds[user] = since
	end
	return record
end

-- How many copies nobody bought or has set aside.
function LimitedStock.left(record: Record, now: number): number
	local held = 0
	for _, since in record.holds do
		if now - since < LimitedStock.HOLD_FOR then
			held += 1
		end
	end
	return math.max(0, LimitedStock.COPIES - #record.sold - held)
end

-- Sets a copy aside while the purchase window is open, so nobody pays for one that is gone. Returns false if the player
-- has one already or none is left.
function LimitedStock.hold(record: Record, user: number, now: number): boolean
	for held, since in table.clone(record.holds) do
		if now - since >= LimitedStock.HOLD_FOR or held == tostring(user) then
			record.holds[held] = nil
		end
	end
	if table.find(record.sold, user) or LimitedStock.left(record, now) == 0 then
		return false
	end
	record.holds[tostring(user)] = now
	return true
end

function LimitedStock.release(record: Record, user: number)
	record.holds[tostring(user)] = nil
end

-- Writes down a paid copy and returns its number. Safe to run twice. The game can't give Robux back, so a payment that
-- arrives after its hold ran out still gets a copy, even past the last one.
function LimitedStock.sell(record: Record, user: number): number
	LimitedStock.release(record, user)
	local number = table.find(record.sold, user)
	if not number then
		table.insert(record.sold, user)
	end
	return number or #record.sold
end

return LimitedStock
