--!strict
-- What the thanks after a Robux purchase says, and how big it is.
local Banners = require("./Banners")
local Crates = require("./Crates")
local Getaway = require("./Getaway")
local Looks = require("./Looks")
local Overtime = require("./Overtime")
local Packs = require("./Packs")
local Paint = require("./Paint")
local Parts = require("./Parts")
local Products = require("./Products")
local ServerBoost = require("./ServerBoost")

local PurchaseText = {}

-- Names what a product gives, such as "10 Kingpin Crates".
function PurchaseText.name(product: Products.Product): string
	local kind, id, count = product.kind, product.id, product.count
	if kind == "Crate" then
		local name = Crates.list[id].name
		return if count == 1 then name else `{count} {name}{if string.sub(name, -1) == "x" then "es" else "s"}`
	elseif kind == "Part" then
		local name = Parts.list[id].name
		return if count == 1 then name else `{count}x {name}`
	elseif kind == "Palette" then
		for _, pack in Paint.packs do
			if pack.id == id then
				return `{pack.name} palette`
			end
		end
		return "Palette"
	elseif kind == "Finish" then
		return `{id} finish`
	elseif kind == "Banner" then
		return Banners.byId[id].name
	elseif kind == "Pack" then
		return Packs.byId[id].name
	elseif kind == "Look" then
		return `{Looks.byId[id].name} mech look`
	elseif kind == "ServerBoost" then
		return `{ServerBoost.MULTIPLIER}x {id} for everyone here`
	elseif kind == "Overtime" then
		return `Overtime for {count * Overtime.FIGHTS} fights`
	elseif kind == "Train" then
		return Getaway.NAME
	elseif kind == "TrainRide" then
		return if count == 1 then `One ride with {Getaway.NAME}` else `{count} rides with {Getaway.NAME}`
	elseif kind == "SeasonSkip" then
		return if count == 1 then "1 season level" else `{count} season levels`
	elseif kind == "SeasonPass" then
		return "Season pass"
	elseif kind == "StarterPack" then
		return "Starter pack"
	elseif kind == "MechSlot" then
		return "New mech slot"
	end
	return "Your own clan"
end

-- The grade that decides how big the show is. Only a part has one: what is in a crate isn't known yet.
function PurchaseText.grade(product: Products.Product): number?
	return if product.kind == "Part" then Parts.list[product.id].grade else nil
end

return PurchaseText
