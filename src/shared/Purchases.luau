--!strict
-- Puts what a player bought with Robux into their save, together with the number of the purchase. Both are in the same
-- save, so one is never stored without the other.
local Getaway = require("./Getaway")
local Grades = require("./Grades")
local Looks = require("./Looks")
local Overtime = require("./Overtime")
local Packs = require("./Packs")
local Products = require("./Products")
local SaveRecord = require("./SaveRecord")
local Season = require("./Season")

local Purchases = {}

-- Fixed parts and no crates: Roblox counts a pack with anything random in it as a paid random item.
Purchases.STARTER_PARTS = { { id = "StreetRailgun", count = 1 }, { id = "StreetLeg", count = 2 } }
Purchases.STARTER_SCRAP = 3200
Purchases.STARTER_PALETTE = "PaletteWasteland"
-- A gift of something the player already has turns into this much Scrap.
Purchases.SCRAP_FOR_DOUBLE = 1600

-- Who can't have paid random items gets one fixed part for each crate instead: this grade, and the types in this order.
local SWAP_GRADES: { [string]: number } =
	{ Rustbox = 3, Lockbox = 4, Warden = 5, Doomsday = 6, Contraband = 8, Kingpin = 9 }
local SWAP_JOBS = { "Cannon", "Leg", "RamPlate", "MachineGun", "Leg", "Fist", "Blade", "Thruster", "Railgun", "Shield" }

local function giveCrates(save: SaveRecord.Save, id: string, count: number, isRestricted: boolean)
	if not isRestricted then
		save.crates[id] = (save.crates[id] or 0) + count
		return
	end
	for number = 1, count do
		local part = Grades.names[SWAP_GRADES[id]] .. SWAP_JOBS[(number - 1) % #SWAP_JOBS + 1]
		save.owned[part] = (save.owned[part] or 0) + 1
	end
end

-- `number` is the number of a limited copy.
local function giveOnce(save: SaveRecord.Save, key: string, number: number?)
	if save.extras[key] then
		save.scrap += Purchases.SCRAP_FOR_DOUBLE
	else
		save.extras[key] = number or 1
	end
end

local function give(
	save: SaveRecord.Save,
	product: Products.Product,
	day: number,
	isRestricted: boolean,
	number: number?
)
	local kind, count = product.kind, product.count
	if kind == "Crate" then
		giveCrates(save, product.id, count, isRestricted)
	elseif kind == "Part" then
		save.owned[product.id] = (save.owned[product.id] or 0) + count
	elseif kind == "Palette" or kind == "Finish" or kind == "Look" or kind == "Banner" then
		giveOnce(save, Products.key(product), number)
	elseif kind == "MechSlot" then
		for _ = 1, count do
			-- A copy of the mech they pilot, because a slot is never empty.
			table.insert(save.builds, table.clone(save.builds[save.selected]))
		end
	elseif kind == "Pack" then
		Season.refresh(save.season, day)
		if product.id == "Welder" then
			save.extras[Products.key(product)] = 1
		end
		for _, content in Packs.contents(product.id, Season.level(save.season)) do
			give(save, { kind = content.kind, id = content.id, count = content.count }, day, isRestricted)
		end
	elseif kind == "Overtime" then
		Overtime.add(save.extras, count)
	elseif kind == "Train" then
		if save.extras[Products.key(product)] then
			Getaway.addRides(save.extras, Getaway.RIDES_FOR_DOUBLE)
		else
			save.extras[Products.key(product)] = 1
		end
	elseif kind == "TrainRide" then
		Getaway.addRides(save.extras, count)
	elseif kind == "ServerBoost" then
		-- It changes the server, not the save. The receipt is still noted, so it is never handed out twice.
		return
	elseif kind == "StarterPack" then
		save.extras[Products.key(product)] = 1
		save.scrap += Purchases.STARTER_SCRAP
		for _, part in Purchases.STARTER_PARTS do
			save.owned[part.id] = (save.owned[part.id] or 0) + part.count
		end
		giveOnce(save, Purchases.STARTER_PALETTE)
	else
		Season.refresh(save.season, day)
		if kind == "SeasonPass" then
			save.season.passes += count
		else
			save.season.skips += count
		end
		Season.claim(save)
	end
end

-- Notes that a purchase was handled, whoever got it.
function Purchases.note(save: SaveRecord.Save, purchase: string)
	table.insert(save.receipts, purchase)
	if #save.receipts > SaveRecord.MOST_RECEIPTS then
		table.remove(save.receipts, 1)
	end
end

-- Adds a purchase to a save, unless it is already in there. Returns whether it was new. `day` is today, in days since
-- 1970, because a player can buy each Black Market deal once a day. A player with `isRestricted` gets no crates. `number` is
-- the number of a limited copy.
function Purchases.add(
	save: SaveRecord.Save,
	purchase: string,
	product: Products.Product,
	day: number,
	isRestricted: boolean?,
	number: number?
): boolean
	if table.find(save.receipts, purchase) then
		return false
	end
	give(save, product, day, isRestricted == true, number)
	if product.deal then
		if save.market.day ~= day then
			save.market = { day = day, bought = {} }
		end
		save.market.bought[product.id] = 1
	end
	Purchases.note(save, purchase)
	return true
end

-- Whether a player may buy a product now. What a friend already has isn't known, so gifts skip those checks.
-- `now` is in seconds, as given by os.time.
function Purchases.isAllowed(save: SaveRecord.Save, product: Products.Product, now: number): boolean
	local day = now // 86400
	local hasIt = save.extras[Products.key(product)] ~= nil
	if not Products.isInSeason(product, now) then
		return false
	end
	local isSeasonPack = product.kind == "Pack" and (product.id == "SeasonStart" or product.id == "WholeSeason")
	if product.kind == "SeasonPass" or product.kind == "SeasonSkip" or isSeasonPack then
		if not Season.isSold(day) then
			return false
		end
		-- Nobody knows how far a friend is, so a pack with levels could be wasted on them.
		if product.gift then
			return not isSeasonPack
		end
		local state = table.clone(save.season)
		Season.refresh(state, day)
		if product.kind == "SeasonPass" then
			return state.passes == 0
		end
		if isSeasonPack then
			return state.passes == 0 and Packs.fits(product.id, Season.level(state))
		end
		return Season.level(state) + product.count <= Season.LEVELS
	end
	-- Each player can have one numbered copy, so there are none as gifts.
	if product.limited and product.gift then
		return false
	end
	-- A boost changes the server, so a friend can't be given one, and a player can buy it again at any time.
	if product.kind == "ServerBoost" then
		return not product.gift
	end
	-- Someone who has one of the looks would pay for it twice.
	if product.kind == "Pack" and product.id == "Looks" then
		for _, look in Looks.list do
			hasIt = hasIt or save.extras[Looks.key(look.id)] ~= nil
		end
	end
	return product.gift == true or not hasIt
end

return Purchases
