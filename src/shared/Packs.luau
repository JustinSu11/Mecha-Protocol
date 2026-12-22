--!strict
-- The packs in the shop: several things for one price, below what they cost one by one. Nothing in them is random. See
-- "Packs" in docs/DESIGN.md.
local Looks = require("./Looks")
local Products = require("./Products")
local Season = require("./Season")

local Packs = {}

export type Pack = { id: string, name: string }
-- `kind` and `id` are those of the product that sells the same thing on its own.
export type Content = {
	kind: Products.Kind,
	id: string,
	count: number,
}

Packs.list = {
	{ id = "Welder", name = "Welder's pack" },
	{ id = "SeasonStart", name = "Season + 10" },
	{ id = "Looks", name = "Both looks" },
	{ id = "WholeSeason", name = "Whole season" },
} :: { Pack }

Packs.byId = {} :: { [string]: Pack }
for _, pack in Packs.list do
	Packs.byId[pack.id] = pack
end

Packs.SEASON_START_LEVELS = 10
-- After this level the levels that are left cost about as much one by one, so the whole season isn't sold any more.
Packs.WHOLE_SEASON_UNTIL = 10
-- A smaller saving than this isn't worth a sticker, in percent.
local LEAST_SAVING = 5

-- Everything in a pack, for a player on this `level` of the season.
function Packs.contents(id: string, level: number): { Content }
	if id == "Welder" then
		return {
			{ kind = "Palette", id = "Furnace", count = 1 },
			{ kind = "Palette", id = "Frostbite", count = 1 },
			{ kind = "Finish", id = "Foil", count = 1 },
			{ kind = "MechSlot", id = "", count = 1 },
			{ kind = "Overtime", id = "", count = 2 },
		}
	elseif id == "Looks" then
		local contents: { Content } = {}
		for _, look in Looks.list do
			local content: Content = { kind = "Look", id = look.id, count = 1 }
			table.insert(contents, content)
		end
		return contents
	end
	local levels = if id == "SeasonStart" then Packs.SEASON_START_LEVELS else math.max(Season.LEVELS - level, 0)
	return {
		{ kind = "SeasonPass", id = "", count = 1 },
		{ kind = "SeasonSkip", id = "", count = levels },
	}
end

-- Whether the levels of a season pack still fit, so nobody pays for levels they can't use.
function Packs.fits(id: string, level: number): boolean
	return if id == "WholeSeason"
		then level <= Packs.WHOLE_SEASON_UNTIL
		else level + Packs.SEASON_START_LEVELS <= Season.LEVELS
end

-- What a pack saves in whole percent against buying what is new to the player one by one, the cheapest way. Nothing if
-- a price isn't known or the saving is too small. `priceOf` gives the price of a product with exactly that count.
function Packs.saving(
	price: number,
	contents: { Content },
	owns: (content: Content) -> boolean,
	priceOf: (kind: Products.Kind, id: string, count: number) -> number?
): number?
	local worth = 0
	for _, content in contents do
		if owns(content) then
			continue
		end
		local one = priceOf(content.kind, content.id, 1)
		if not one then
			return nil
		end
		local ten = if content.kind == "SeasonSkip" then priceOf(content.kind, content.id, 10) else nil
		local single = content.count * one
		worth += if ten then math.min(content.count // 10 * ten + content.count % 10 * one, single) else single
	end
	local saved = if worth > 0 then math.floor((1 - price / worth) * 100 + 0.5) else 0
	return if saved >= LEAST_SAVING then saved else nil
end

return Packs
