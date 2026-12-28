--!strict
-- A player whose mech is destroyed in a match sees who did it, on the banner that player bought. Everyone else's kills
-- show the plain plate. A practice fight shows nothing.
local Banners = require("../src/shared/Banners")
local Products = require("../src/shared/Products")
local Purchases = require("../src/shared/Purchases")
local SaveRecord = require("../src/shared/SaveRecord")
local fs = require("@lune/fs")
local luau = require("@lune/luau")

local function thing(name: string, attributes: { [string]: any }): any
	return {
		Name = name,
		GetAttribute = function(_, key: string)
			return attributes[key]
		end,
	}
end

local _, record = SaveRecord.open(nil, "A", 1000)
assert(record)
local save = record.save
local product: Products.Product = { kind = "Banner", id = "Wreck", count = 1 }
assert(Purchases.isAllowed(save, product, 0) and Purchases.add(save, "one", product, 0))
assert(not Purchases.isAllowed(save, product, 0), "A banner can be bought twice")

-- PlayerData shows every extra of a save as an attribute of the player.
local buyer, victim = thing("Buyer", save.extras), thing("Victim", {})
local sent: { string } = {}
local services: { [string]: any } = {
	Players = {
		GetPlayerByUserId = function(_, id: number)
			return if id == 7 then buyer elseif id == 8 then victim else nil
		end,
	},
	ReplicatedStorage = { Shared = { Banners = Banners } },
}
local WreckNotice = luau.load(fs.readFile("src/server/WreckNotice.luau"), {
	environment = {
		game = {
			GetService = function(_, name: string)
				return services[name]
			end,
		},
		require = function(module: any)
			return module
		end,
		Instance = {
			new = function()
				return {
					FireClient = function(_, to: any, name: string, banner: string?)
						table.insert(sent, `{to.Name}: {name} {banner}`)
					end,
				}
			end,
		},
		typeof = typeof,
	} :: any,
})()

local lost = thing("8", { InMatch = true, Pilot = "Lee" })
local function last(attacker: any, mech: any, whose: any): string?
	table.clear(sent)
	WreckNotice.send(whose, mech, attacker)
	return sent[1]
end
assert(last(thing("7", { Pilot = "Dana" }), lost, victim) == "Victim: Dana Wreck", "The bought banner doesn't show")
assert(last(thing("9", { Pilot = "Kim" }), lost, victim) == "Victim: Kim nil", "Someone without a banner shows one")
assert(last(thing("Bot 1", { Pilot = "Rex" }), lost, victim) == "Victim: Rex nil", "A bot's kill shows nothing")
assert(last(thing("7", { Pilot = "Dana" }), thing("8", { Pilot = "Lee" }), victim) == nil, "Practice shows a banner")
assert(last(lost, lost, victim) == nil, "Nobody else did this")
assert(last(thing("7", { Pilot = "Dana" }), lost, nil) == nil, "A bot can't see a banner")
-- Outside of the closing arena a mech falls apart without anybody shooting it. In Studio on 2026-12-25 nothing said so, and
-- the results hid the wreck after 0.4 seconds.
local outside = thing("8", { InMatch = true, Pilot = "Lee", Outside = true })
assert(last(nil, outside, victim) == "Victim: The closing arena nil", "Nobody says that the closing arena did it")
assert(last(thing("7", { Pilot = "Dana" }), outside, victim) == "Victim: Dana Wreck", "The arena takes Dana's kill")
assert(last(nil, lost, victim) == nil, "The closing arena gets a wreck inside of it")

print("wreckNotice: ok")
