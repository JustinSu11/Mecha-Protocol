--!strict
-- Puts a part that is for sale on a player's own mech, to try it in the yard. It only makes a copy: nothing here or
-- after it changes what they own or what is saved.
local BuildRules = require("./BuildRules")
local PartPrices = require("./PartPrices")
local Parts = require("./Parts")
local Products = require("./Products")

local TryPart = {}

-- Seconds a tried part stays on the mech once it stands in the yard.
TryPart.SECONDS = 60

-- Whether the store sells a part for Scrap, or a Robux page does.
function TryPart.isSold(id: string): boolean
	return PartPrices.buy(id) ~= nil or #Products.offers("Part", id) > 0
end

-- Whether `id` fits exactly where `other` is: the same type of part, of the same size and joined the same way.
local function fits(id: string, other: string): boolean
	local new, old = Parts.list[id], Parts.list[other]
	return Parts.jobs[id] == Parts.jobs[other]
		and new.mount == old.mount
		and new.size[1] == old.size[1]
		and new.size[2] == old.size[2]
		and new.size[3] == old.size[3]
end

-- A copy of the build with `id` in place of one of its parts, or nothing if it has none that `id` can take the place
-- of. Every copy of that part is swapped, so a pair of legs stays a pair. With several such parts on the mech, it is the
-- one there is most of, and then the one that comes first.
function TryPart.swap(build: BuildRules.Build, id: string): BuildRules.Build?
	if not Parts.list[id] then
		return nil
	end
	local counts: { [string]: number } = {}
	for _, placed in build do
		counts[placed.id] = (counts[placed.id] or 0) + 1
	end
	local out: string? = nil
	for _, placed in build do
		if placed.id ~= id and fits(id, placed.id) and (not out or counts[placed.id] > counts[out]) then
			out = placed.id
		end
	end
	if not out then
		return nil
	end
	local tried: BuildRules.Build = {}
	for index, placed in build do
		local copy = table.clone(placed)
		if copy.id == out then
			copy.id = id
		end
		tried[index] = copy
	end
	return tried
end

return TryPart
