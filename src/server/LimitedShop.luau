--!strict
-- Keeps the count of each limited palette the same on every server. LimitedStock has the rules.
local DataStoreService = game:GetService("DataStoreService")
local MarketplaceService = game:GetService("MarketplaceService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local LimitedStock = require(ReplicatedStorage.Shared.LimitedStock)
local Products = require(ReplicatedStorage.Shared.Products)

local LimitedShop = {}

-- How often a server looks at what the others sold, in seconds.
local LOOK_EVERY = 60

local counts: DataStore? = nil
-- Has how many copies are left of each palette, as attributes named after them, for the shop to show.
local board = Instance.new("Folder")
board.Name = "LimitedStock"

-- Changes the record of one palette. Returns false if it couldn't be stored.
local function update(id: string, change: (LimitedStock.Record) -> ()): boolean
	local store = counts
	if not store then
		return false
	end
	local left: number? = nil
	local ok, problem = pcall(function()
		store:UpdateAsync(id, function(raw: unknown)
			local record = LimitedStock.read(raw)
			left = nil
			-- Returning nothing leaves a record that can't be read as it was.
			if not record then
				return nil
			end
			change(record)
			left = LimitedStock.left(record, os.time())
			return record
		end)
	end)
	if not ok or not left then
		warn(`The count of the limited palette {id} couldn't be stored: {problem}`)
		return false
	end
	board:SetAttribute(id, left)
	return true
end

-- Sets a copy aside for a player who is about to pay. Returns false if they can't have one.
function LimitedShop.hold(player: Player, id: string): boolean
	local isHeld = false
	local isStored = update(id, function(record)
		isHeld = LimitedStock.hold(record, player.UserId, os.time())
	end)
	return isStored and isHeld
end

function LimitedShop.release(user: number, id: string)
	update(id, function(record)
		LimitedStock.release(record, user)
	end)
end

-- Notes that a player paid. Returns the number of their copy, or nothing if it couldn't be stored.
function LimitedShop.sell(user: number, id: string): number?
	local number: number? = nil
	local isStored = update(id, function(record)
		number = LimitedStock.sell(record, user)
	end)
	return if isStored then number else nil
end

local function look()
	local store = counts
	if not store then
		return
	end
	for _, product in Products.list do
		if product.limited and Products.isInSeason(product, os.time()) then
			local ok, raw = pcall(function()
				return store:GetAsync(product.id)
			end)
			local record = if ok then LimitedStock.read(raw) else nil
			if record then
				board:SetAttribute(product.id, LimitedStock.left(record, os.time()))
			end
		end
	end
end

function LimitedShop.start()
	board.Parent = ReplicatedStorage
	local found, store = pcall(function()
		return DataStoreService:GetDataStore("LimitedPalettes")
	end)
	counts = if found then store else nil
	MarketplaceService.PromptProductPurchaseFinished:Connect(function(user: number, id: number, isPaid: boolean)
		local product = Products.list[id]
		if product and product.limited and not isPaid then
			LimitedShop.release(user, product.id)
		end
	end)
	task.spawn(function()
		while true do
			look()
			task.wait(LOOK_EVERY)
		end
	end)
end

return LimitedShop
