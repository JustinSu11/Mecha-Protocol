-- Everything a player can buy for Robux or Scrap is handed out by the server's real code exactly once, is in their save,
-- and has a place in the client where it is bought and used. And every remote has someone on the other side.
-- What each thing gives is taken from docs/DESIGN.md.
local fs = require("@lune/fs")
local BuildRules = require("../src/shared/BuildRules")
local Banners = require("../src/shared/Banners")
local ColorLocks = require("../src/shared/ColorLocks")
local Crates = require("../src/shared/Crates")
local Levels = require("../src/shared/Levels")
local Looks = require("../src/shared/Looks")
local Overtime = require("../src/shared/Overtime")
local Packs = require("../src/shared/Packs")
local Paint = require("../src/shared/Paint")
local PartPrices = require("../src/shared/PartPrices")
local Parts = require("../src/shared/Parts")
local Products = require("../src/shared/Products")
local Season = require("../src/shared/Season")
local StoreList = require("../src/shared/StoreList")
local Titles = require("../src/shared/Titles")
local StandIns = require("./lib/standIns")

-- Every problem is listed at the end, so one doesn't hide the others.
local problems: { string } = {}
local function check(holds: boolean, what: string): boolean
	if not holds and not table.find(problems, what) then
		table.insert(problems, what)
	end
	return holds
end

-- The server ---------------------------------------------------------------------------------------------------------

local clans, boosts = 0, 0
local silent = StandIns.silent()
local world = StandIns.server({
	["server/Admins"] = {
		isAdmin = function()
			return false
		end,
	},
	["server/Tracking"] = silent,
	["server/Funnels"] = silent,
	["server/Alerts"] = silent,
	["server/PurchaseThanks"] = silent,
	["server/Docks"] = {
		isDocked = function()
			return true
		end,
		isOutOfMatch = function()
			return true
		end,
		dock = function() end,
	},
	["server/ClanHall"] = {
		credit = function()
			clans += 1
			return true, true
		end,
	},
	["server/ServerBoosts"] = {
		add = function()
			boosts += 1
		end,
	},
})
local PlayerData = world.load("server/PlayerData")
world.load("server/RandomItemPolicy").start()
PlayerData.start()
world.load("server/Gifts").start()
world.load("server/LimitedShop").start()
world.load("server/Receipts").start()
for _, name in { "RobuxShop", "CrateOpening", "PartStore", "MarketStall", "Hangar", "WearLook", "WearTitle" } do
	world.load(`server/Remotes/{name}`).start()
end
local granted = "ProductPurchaseDecision.PurchaseGranted"

-- Calls a remote as a player's device would, a second after the last thing.
local function ask(name: string, player: any, ...: any): ...any
	world.pass(1)
	local remote = assert(world.made[name], `There is no remote {name}`)
	if remote.OnServerInvoke then
		return remote.OnServerInvoke(player, ...)
	end
	for _, handler in remote.OnServerEvent.handlers do
		handler(player, ...)
	end
	return nil
end

local ids = 0
local function join(): any
	ids += 1
	local player = world.join(ids)
	world.pass(1)
	assert(PlayerData.get(player), "Their save didn't load")
	return player
end

-- The save as the store has it now, without the lock and the list of receipts.
local function savedOf(player: any): any
	local save = StandIns.copy(world.stored.Players[`player_{player.UserId}`].save)
	save.receipts, save.gifting = nil, nil
	return save
end

local function same(a: any, b: any): boolean
	if type(a) ~= "table" or type(b) ~= "table" then
		return a == b
	end
	for key, value in a do
		if not same(value, b[key]) then
			return false
		end
	end
	for key in b do
		if a[key] == nil then
			return false
		end
	end
	return true
end

-- What is different between two saves, as "key: before to after".
local function difference(before: any, after: any, path: string, into: { string })
	if type(before) == "table" and type(after) == "table" then
		local keys = {}
		for key in before do
			keys[key] = true
		end
		for key in after do
			keys[key] = true
		end
		for key in keys do
			difference(before[key], after[key], `{path}.{key}`, into)
		end
	elseif before ~= after then
		table.insert(into, `{path}: {before} to {after}`)
	end
end

-- Robux ----------------------------------------------------------------------------------------------------------------

local function add(counts: { [string]: number }, key: string, more: number)
	counts[key] = (counts[key] or 0) + more
end

-- What DESIGN.md says a purchase puts in a save.
local function expect(save: any, kind: string, id: string, count: number)
	if kind == "Crate" then
		add(save.crates, id, count)
	elseif kind == "Part" then
		add(save.owned, id, count)
	elseif kind == "Palette" or kind == "Finish" or kind == "Look" or kind == "Banner" then
		save.extras[kind .. id] = 1
	elseif kind == "MechSlot" then
		for _ = 1, count do
			table.insert(save.builds, StandIns.copy(save.builds[save.selected]))
		end
	elseif kind == "Overtime" then
		-- 5 fights each.
		add(save.extras, "OvertimeFights", 5 * count)
	elseif kind == "SeasonPass" then
		save.season.passes += count
	elseif kind == "SeasonSkip" then
		save.season.skips += count
	elseif kind == "StarterPack" then
		-- A Street railgun, 2 Street legs, the Wasteland palette and 6,400 Scrap.
		save.extras.StarterPack = 1
		add(save.owned, "StreetRailgun", 1)
		add(save.owned, "StreetLeg", 2)
		save.extras.PaletteWasteland = 1
		save.scrap += 6400
	elseif kind == "Pack" and id == "Welder" then
		save.extras.PackWelder = 1
		expect(save, "Palette", "Furnace", 1)
		expect(save, "Palette", "Frostbite", 1)
		expect(save, "Finish", "Foil", 1)
		expect(save, "MechSlot", "", 1)
		expect(save, "Overtime", "", 2)
	elseif kind == "Pack" and id == "Looks" then
		expect(save, "Look", "Overgrown", 1)
		expect(save, "Look", "Blueprint", 1)
	elseif kind == "Pack" then
		-- The pass, and 10 levels or all that are left of the 50 for a new player.
		expect(save, "SeasonPass", "", 1)
		expect(save, "SeasonSkip", "", if id == "SeasonStart" then 10 else 50)
	end
	-- A clan and a server boost aren't in the save.
end

local products: { number } = {}
for product in Products.list do
	table.insert(products, product)
end
table.sort(products)
local kinds: { [string]: boolean } = {}

for number, id in products do
	local product = Products.list[id]
	local kind = product.kind
	local name = `Product {id}, {if product.gift then "a gift of " else ""}{kind} {product.id} x{product.count}`
	kinds[kind] = true
	local buyer = join()
	local friend = if product.gift then join() else nil
	local taker = friend or buyer
	-- The season has no first day yet, so nothing of it is for sale. It must still be handed out if it is ever paid.
	local isSeason = kind == "SeasonPass"
		or kind == "SeasonSkip"
		or (product.id == "SeasonStart" or product.id == "WholeSeason")
	if not product.deal then
		local shown = ask("BuyProduct", buyer, id, if friend then friend.UserId else nil)
		check(shown == true or isSeason, `{name}: the shop won't sell it to a new player`)
		-- Then note who the gift is for, as the shop does.
		if friend and shown ~= true then
			PlayerData.planGift(buyer, id, friend.UserId)
			PlayerData.store(buyer)
		end
	end
	PlayerData.store(taker)
	local wanted = savedOf(taker)
	expect(wanted, kind, product.id, product.count)
	-- A limited copy keeps its number.
	if product.limited then
		wanted.extras[kind .. product.id] = 1
	end
	local clansBefore, boostsBefore = clans, boosts
	local receipt = { PlayerId = buyer.UserId, ProductId = id, PurchaseId = `purchase{number}`, CurrencySpent = 1 }
	local function deliver()
		local answer: any = nil
		local thread = coroutine.create(function()
			answer = world.services.MarketplaceService.ProcessReceipt(receipt)
		end)
		local ok, problem = coroutine.resume(thread)
		check(ok, `{name}: the receipt errors: {problem}`)
		world.pass(3)
		check(answer == granted, `{name}: the receipt is answered {answer}`)
	end
	local function handedOut(when: string)
		-- A friend's gift box is emptied when they are on a server, at the latest after two minutes.
		if friend then
			world.pass(125)
		end
		local now = savedOf(taker)
		if not same(now, wanted) then
			local into = {}
			difference(wanted, now, "save", into)
			table.sort(into)
			check(false, `{name}: {when}, {table.concat(into, ", ")} (expected to actual)`)
		end
		if kind == "Clan" then
			check(clans - clansBefore >= 1, `{name}: no clan was credited`)
		elseif kind == "ServerBoost" then
			check(boosts - boostsBefore == 1, `{name}: {when}, the server was boosted {boosts - boostsBefore} times`)
		end
	end
	deliver()
	handedOut("after buying")
	deliver()
	handedOut("after Roblox sends it again")
	-- They come back, and Roblox sends it once more.
	world.leave(buyer)
	world.pass(5)
	buyer = world.join(buyer.UserId)
	world.pass(1)
	if not friend then
		taker = buyer
	end
	deliver()
	handedOut("after a rejoin")
	world.leave(buyer)
	if friend then
		world.leave(friend)
	end
	world.pass(5)
end

-- Using what was bought ------------------------------------------------------------------------------------------------

local function buy(player: any, id: number)
	world.services.MarketplaceService.ProcessReceipt({
		PlayerId = player.UserId,
		ProductId = id,
		PurchaseId = `use{player.UserId}-{id}`,
		CurrencySpent = 1,
	})
	world.pass(3)
end

-- A player with their mech, painted or finished. Returns what the server says is wrong with saving it.
local function paint(player: any, color: number, finish: number?): { string }
	local save = PlayerData.get(player)
	local build = StandIns.copy(save.builds[save.selected])
	for _, placed in build do
		placed.paint = if color > 0 then { color, 0, 0, 0 } else nil
		placed.finish = finish
	end
	return ask("SaveBuild", player, build)
end

for _, id in products do
	local product = Products.list[id]
	if product.gift or product.deal then
		continue
	end
	local kind = product.kind
	local player = join()
	local save = PlayerData.get(player)
	-- Some palettes also need a level.
	save.xp = 10 ^ 7
	Levels.claim(save)
	if kind == "Palette" then
		local color: number? = nil
		for number, entry in Paint.palette do
			if entry.pack == product.id and not entry.achievement then
				color = color or number
			end
		end
		if check(color ~= nil, `The palette {product.id} has no color`) then
			check(#paint(player, color :: number) > 0, `The palette {product.id} can be used without buying it`)
			buy(player, id)
			local wrong = paint(player, color :: number)
			check(#wrong == 0, `A bought color of {product.id} can't be saved on a mech: {wrong[1]}`)
			check(
				ColorLocks.isListed(color :: number, { level = 1, feats = {}, extras = save.extras }),
				`{product.id} isn't listed`
			)
		end
	elseif kind == "Finish" then
		local finish = table.find(Paint.FINISHES, product.id)
		if check(finish ~= nil, `There is no finish {product.id}`) then
			buy(player, id)
			local wrong = paint(player, 0, finish)
			check(#wrong == 0, `The bought finish {product.id} can't be saved on a mech: {wrong[1]}`)
		end
	elseif kind == "Look" then
		buy(player, id)
		ask("WearLook", player, product.id)
		check(Looks.worn(save.extras) == Looks.byId[product.id], `The bought look {product.id} can't be worn`)
	elseif kind == "Banner" then
		buy(player, id)
		local shown = Banners.shown(function(key)
			return save.extras[key]
		end)
		check(shown == product.id, `The bought banner {product.id} isn't shown`)
	elseif kind == "Overtime" then
		buy(player, id)
		check(PlayerData.useOvertime(player, 100) == 100, "A bought Overtime doesn't pay a fight's Scrap again")
		check(Overtime.left(save.extras) == 5 * product.count - 1, "A fight doesn't use up one Overtime")
	elseif kind == "MechSlot" then
		buy(player, id)
		check(ask("SelectMech", player, 3) == true and save.selected == 3, "A bought mech slot can't be picked")
	elseif kind == "Crate" then
		buy(player, id)
		check(Crates.list[product.id] ~= nil, `There is no crate {product.id}`)
		check(ask("OpenCrate", player, product.id, "Weapon", false) ~= nil, `A bought {product.id} can't be opened`)
	elseif kind == "Pack" then
		for _, content in Packs.contents(product.id, 1) do
			local sold = content.kind == "SeasonSkip"
				or content.kind == "SeasonPass"
				or content.kind == "MechSlot"
				or content.kind == "Overtime"
				or #Products.offers(content.kind, content.id) > 0
			check(sold, `The {product.id} pack holds {content.kind} {content.id}, which isn't a thing`)
		end
	end
	world.leave(player)
	world.pass(5)
end

-- Scrap ----------------------------------------------------------------------------------------------------------------

local rich = join()
local save = PlayerData.get(rich)
save.scrap = 10 ^ 8
local function count(of: { [string]: number }): number
	local total = 0
	for _, have in of do
		total += have
	end
	return total
end

local sellable = 0
local stocked: { [string]: boolean } = {}
for _, id in StoreList.of() do
	stocked[id] = true
end
for id in Parts.list do
	if not PartPrices.buy(id) then
		continue
	end
	sellable += 1
	local scrap, owned, parts = save.scrap, save.owned[id] or 0, count(save.owned)
	local worked = ask("TradePart", rich, "buy", id)
	check(worked == true, `The part {id} has a price but can't be bought`)
	check(save.owned[id] == owned + 1 and count(save.owned) == parts + 1, `Buying {id} doesn't give one`)
	check(save.scrap < scrap, `Buying {id} is free`)
	check(stocked[id] == true, `The part {id} has a price but the store doesn't list it`)
end
check(sellable > 0, "No part is sold for Scrap")

for id, crate in Crates.list do
	if crate.price then
		local scrap, have = save.scrap, save.crates[id] or 0
		check(ask("BuyCrate", rich, id) == true, `The {id} has a price but can't be bought`)
		check(save.crates[id] == have + 1 and save.scrap == scrap - crate.price, `Buying a {id} goes wrong`)
	else
		save.crates[id] = (save.crates[id] or 0) + 1
	end
	for _, choice in Crates.CHOICES do
		save.crates[id] = math.max(save.crates[id] or 0, 1)
		local have, parts = save.crates[id], count(save.owned)
		local inside = ask("OpenCrate", rich, id, choice, false)
		-- A main part and three smaller ones.
		check(inside ~= nil and #inside == 4, `A {id} with {choice} doesn't open with 4 parts`)
		check(save.crates[id] == have - 1 and count(save.owned) == parts + 4, `Opening a {id} goes wrong`)
	end
end

local _, offers = ask("BlackMarket", rich)
check(#offers > 0, "The Black Market is empty")
for _, offer in offers do
	local scrap, owned = save.scrap, save.owned[offer.id] or 0
	check(ask("BlackMarket", rich, offer.id, offer.price) == true, `The offer {offer.id} can't be bought`)
	check(
		save.owned[offer.id] == owned + 1 and save.scrap == scrap - offer.price,
		`Buying the offer {offer.id} goes wrong`
	)
	ask("BlackMarket", rich, offer.id, offer.price)
	check(save.owned[offer.id] == owned + 1, `The offer {offer.id} can be bought twice a day`)
end

-- The season's rewards. Both tracks of every theme that can be sold, and the free track.
local progress = { season = Season.fresh(), scrap = 0, owned = {}, extras = {} }
progress.season.number, progress.season.passes, progress.season.skips = 1, 1, Season.LEVELS
Season.claim(progress)
for id in progress.owned do
	check(Parts.list[id] ~= nil, `The season gives {id}, which isn't a part`)
end
local claimed = StandIns.copy(progress)
Season.claim(progress)
check(same(StandIns.copy(progress), claimed), "A season reward is given twice")
-- Wearing a title notes it in `extras`, so the loop goes over what the season gave.
for extra in table.clone(progress.extras) do
	local title = string.match(extra, "^Title(.+)$")
	if title then
		check(Titles.wear(progress.extras, title, false), `The season's title {title} can't be worn`)
	end
end

-- The client ---------------------------------------------------------------------------------------------------------

local function sources(dir: string, into: { [string]: string }): { [string]: string }
	for _, name in fs.readDir(dir) do
		local path = `{dir}/{name}`
		if fs.isDir(path) then
			sources(path, into)
		elseif string.match(name, "%.luau$") then
			-- Without its comments.
			into[path] = (string.gsub(string.gsub(fs.readFile(path), "%-%-%[%[.-%]%]", ""), "%-%-[^\n]*", ""))
		end
	end
	return into
end

local client, server = sources("src/client", {}), sources("src/server", {})

local function clientHas(text: string): boolean
	for _, source in client do
		if string.find(source, text, 1, true) then
			return true
		end
	end
	return false
end

-- For each kind of product, what the client needs to use what was bought.
local USED_WITH = {
	Crate = '"OpenCrate"',
	Part = '"LoadBuild"',
	Palette = "ColorLocks.isListed",
	Finish = "ColorLocks.hasFinish",
	MechSlot = '"SelectMech"',
	StarterPack = '"LoadBuild"',
	SeasonPass = '"SeasonPass"',
	SeasonSkip = '"SeasonLevel"',
	Clan = '"found"',
	ServerBoost = "ServerBoost.attribute",
	Look = '"WearLook"',
	Banner = '"Wrecked"',
	Pack = "Packs.contents",
	Overtime = "Overtime.KEY",
}
for kind in kinds do
	local used = (USED_WITH :: any)[kind]
	if check(used ~= nil, `Add where the client uses a {kind}`) then
		check(clientHas(used), `A bought {kind} has no place in the client: nothing has {used}`)
	end
	local offered = false
	for _, source in client do
		offered = offered
			or (
				string.find(source, "Products.offers", 1, true) ~= nil
				and string.find(source, `"{kind}"`, 1, true) ~= nil
			)
	end
	check(offered, `Nothing in the client offers a {kind}`)
end
check(clientHas('"WearTitle"'), "A title from the season can't be picked")

-- Remotes ------------------------------------------------------------------------------------------------------------

-- Every remote the server makes, by name, with the file.
local made: { [string]: string } = {}
for path, source in server do
	for variable, at in string.gmatch(source, '([%w_]+) = Instance%.new%("%a-Remote%a+"%)()') do
		local name = string.match(source, `%f[%w_]{variable}%.Name = "([%w_]+)"`, at :: any)
		if check(name ~= nil, `{path} makes a remote this test can't find the name of`) then
			made[name :: string] = path
		end
	end
end

-- What the client waits for in ReplicatedStorage. AlertBanner waits through its `listen`.
local waited: { [string]: string } = {}
for path, source in client do
	for _, pattern in { 'ReplicatedStorage:WaitForChild%("([%w_]+)"', 'ReplicatedStorage:FindFirstChild%("([%w_]+)"' } do
		for name in string.gmatch(source, pattern) do
			waited[name] = path
		end
	end
	for name in string.gmatch(source, '%f[%w_]listen%("([%w_]+)"') do
		waited[name] = path
	end
end

-- Waited for, but not a remote.
local NOT_REMOTES: { [string]: string } = {
	Shared = "the folder of shared code",
	MatchState = "a folder with attributes, made by the server's match",
	LimitedStock = "a folder with attributes, made by LimitedShop",
	GradeEffects = "effects kept in the Studio place",
	PartModels = "models kept in the Studio place",
	LookModels = "models kept in the Studio place",
	CrateCases = "models kept in the Studio place",
	CrateFilms = "models kept in the Studio place",
	SmallThings = "models kept in the Studio place",
	GroundCover = "models kept in the Studio place",
	Footstep = "a sound kept in the Studio place",
}
for name, path in waited do
	check(NOT_REMOTES[name] ~= nil or made[name] ~= nil, `{path} waits for {name}, which the server never makes`)
end
for name, path in made do
	if string.find(path, "src/server/Remotes/", 1, true) then
		check(waited[name] ~= nil, `No client uses the remote {name} of {path}`)
	end
end

check(#world.errors == 0, `The server errored: {world.errors[1]}`)

table.sort(problems)
for _, problem in problems do
	print(problem)
end
assert(#problems == 0, `{#problems} problems, listed above`)
print(`ok, {#products} products, {sellable} parts for Scrap`)
