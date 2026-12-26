--!strict
-- What a player's save looks like, and the rules for opening one safely. Only the server opens saves.
local BuildRules = require("./BuildRules")
local MechLayout = require("./MechLayout")
local OldPads = require("./OldPads")
local OldParts = require("./OldParts")
local OldPlates = require("./OldPlates")
local Outfit = require("./Outfit")
local PartGoal = require("./PartGoal")
local Contracts = require("./Contracts")
local Crates = require("./Crates")
local Paint = require("./Paint")
local Season = require("./Season")
local Settings = require("./Settings")
local StarterKit = require("./StarterKit")

local SaveRecord = {}

-- In `extras`, marks a save that was given its second free mech, so it never gets another one.
SaveRecord.SECOND_MECH = "SecondMech"

-- `selected` is the build the player pilots.
export type Save = {
	version: number,
	owned: { [string]: number },
	builds: { BuildRules.Build },
	selected: number,
	scrap: number,
	xp: number,
	-- The last level whose reward was given.
	level: number,
	-- How many unopened crates of each kind the player has.
	crates: { [string]: number },
	drops: Drops,
	-- What the player did in matches, and the achievements they got for it. See Achievements.
	feats: { [string]: number },
	achieved: { [string]: number },
	market: Market,
	-- The last leaderboard week this player was paid for. See WeeklyRewards.
	paidWeek: number,
	-- The color schemes they saved in the builder.
	schemes: { Paint.Coat },
	-- How often they died in a match. It only sets their clone number.
	deaths: number,
	-- The numbers of the last Robux purchases that were handed out, oldest first, so none is handed out twice.
	receipts: { string },
	-- How many Kingpin Crates in a row didn't hold a Forbidden part. See the guarantee in Crates.
	kingpinDry: number,
	-- The Forbidden part they are chasing with Kingpin Crates, if they marked one. See the climb in Crates.
	kingpinMark: string?,
	-- The part they work toward, and how many copies they had when they picked it. See PartGoal.
	goal: string?,
	goalHad: number?,
	-- How far they are with today's contracts. See Contracts.
	daily: Contracts.Daily,
	-- Whether they finished or skipped their first fight, so neither it nor its free Rustbox comes back.
	firstFightDone: boolean,
	-- Palettes, finishes and other things they have once, as Products.key names them.
	extras: { [string]: number },
	-- Their progress in the running season. See Season.
	season: Season.State,
	-- Who gets the next gift of each product, as user IDs. Kept until Roblox confirms the purchase.
	gifting: { [string]: number },
	-- The order of their emote wheel, as ids. Empty until they change it. See Emotes.sorted.
	emotes: { string },
	-- What they changed in the settings. See Settings.
	settings: Settings.Values,
	-- What their pilot wears instead of their Roblox avatar, and the outfits they saved, as text. See Outfit.
	outfit: string?,
	outfits: { string },
}
-- What the player bought from the Black Market on `day`, counted in days since 1970 UTC.
export type Market = { day: number, bought: { [string]: number } }
-- Progress toward the next crates. See CrateDrops on the server.
export type Drops = { fights: number, dry: number, day: number, week: number, weekFights: number }
-- The lock names the server that has the save open, so two servers never write it at once.
export type Lock = { server: string, time: number }
export type Record = { save: Save, lock: Lock? }

-- Version 2 added scrap and xp. Version 3 added paint to the parts of a build.
-- Version 4 added level. Version 5 added crates and drops.
-- Version 6 added feats and achieved. Version 7 added market. Version 8 added paidWeek.
-- Version 9 added schemes. Version 10 added deaths. Version 11 added finish to the parts of a build.
-- Version 12 added turn to the parts of a build. Version 13 added receipts.
-- Version 14 added kingpinDry. Version 15 added daily.
-- Version 16 added firstFightDone. Version 17 added extras, season and gifting. Version 18 added emotes.
-- Version 19 added the color of the effects to paint and schemes. `Paint.read` adds it to older ones.
-- kingpinMark has no version of its own: it is optional, and servers from before it open the save and ignore it. A higher
-- number would make them refuse the save, so nobody could go back to an older version of the game.
-- goal, goalHad, settings, outfit and outfits are optional in the same way.
local VERSION = 19
-- Roblox only sends a purchase again until it was confirmed, so old ones can go.
SaveRecord.MOST_RECEIPTS = 100
-- The most of anything a save can hold. A larger count can't be read back.
local MOST_COUNT = 999999999
-- A server that crashed never releases its lock. After this many seconds without a refresh, it no longer counts.
local LOCK_EXPIRES = 300

local function noDrops(): Drops
	return { fights = 0, dry = 0, day = 0, week = 0, weekFights = 0 }
end

local function fresh(): Save
	return {
		version = VERSION,
		owned = table.clone(StarterKit.owned),
		builds = { StarterKit.build, table.clone(StarterKit.build) },
		selected = 1,
		scrap = 0,
		xp = 0,
		level = 1,
		crates = {},
		drops = noDrops(),
		feats = {},
		achieved = {},
		market = { day = 0, bought = {} },
		paidWeek = 0,
		schemes = {},
		deaths = 0,
		receipts = {},
		kingpinDry = 0,
		daily = { day = 0, progress = {} },
		firstFightDone = false,
		extras = { [SaveRecord.SECOND_MECH] = 1 },
		season = Season.fresh(),
		gifting = {},
		emotes = {},
		settings = {},
		outfits = {},
	}
end

local function isCount(value: number): boolean
	return value >= 0 and value % 1 == 0 and value <= MOST_COUNT
end

-- Brings every count that grows back to what a save can hold. Call it before a save is stored: one count too large
-- and the player could never join again.
function SaveRecord.clamp(save: Save)
	local function cap(count: number): number
		return math.min(count, MOST_COUNT)
	end
	save.scrap, save.xp, save.level = cap(save.scrap), cap(save.xp), cap(save.level)
	save.deaths, save.kingpinDry = cap(save.deaths), cap(save.kingpinDry)
	save.season.xp, save.season.skips = cap(save.season.xp), cap(save.season.skips)
	save.season.passes = cap(save.season.passes)
	for _, counts in
		{ save.owned, save.crates, save.extras, save.feats, save.achieved, save.daily.progress, save.market.bought }
	do
		for id, count in counts do
			counts[id] = cap(count)
		end
	end
end

-- Reads a list of how many of each thing a player has.
local function readCounts(raw: unknown): { [string]: number }?
	if type(raw) ~= "table" then
		return nil
	end
	local counts: { [string]: number } = {}
	for id, count in raw :: { [unknown]: unknown } do
		if type(id) ~= "string" or type(count) ~= "number" or not isCount(count) then
			return nil
		end
		counts[id] = count
	end
	return counts
end

-- User IDs are too large for readCounts.
local function readGifting(raw: unknown): { [string]: number }?
	if type(raw) ~= "table" then
		return nil
	end
	local gifting: { [string]: number } = {}
	for product, receiver in raw :: { [unknown]: unknown } do
		if type(product) ~= "string" or type(receiver) ~= "number" or receiver < 1 or receiver % 1 ~= 0 then
			return nil
		end
		gifting[product] = receiver
	end
	return gifting
end

local function readSeason(raw: unknown): Season.State?
	local counts = readCounts(raw)
	if not counts then
		return nil
	end
	local number, xp, skips, passes = counts.number, counts.xp, counts.skips, counts.passes
	local free, premium = counts.free, counts.premium
	if not (number and xp and skips and passes and free and premium) then
		return nil
	end
	return { number = number, xp = xp, skips = skips, passes = passes, free = free, premium = premium }
end

local function readDrops(raw: unknown): Drops?
	local counts = readCounts(raw)
	if not counts then
		return nil
	end
	local fights, dry, day, week, weekFights = counts.fights, counts.dry, counts.day, counts.week, counts.weekFights
	if not (fights and dry and day and week and weekFights) then
		return nil
	end
	return { fights = fights, dry = dry, day = day, week = week, weekFights = weekFights }
end

local function readMarket(raw: unknown): Market?
	if type(raw) ~= "table" then
		return nil
	end
	local data = raw :: { [string]: unknown }
	local day, bought = data.day, readCounts(data.bought)
	if type(day) ~= "number" or not isCount(day) or not bought then
		return nil
	end
	return { day = day, bought = bought }
end

local function readDaily(raw: unknown): Contracts.Daily?
	if type(raw) ~= "table" then
		return nil
	end
	local data = raw :: { [string]: unknown }
	local day, progress = data.day, readCounts(data.progress)
	if type(day) ~= "number" or not isCount(day) or not progress then
		return nil
	end
	return { day = day, progress = progress }
end

local function readTexts(raw: unknown): { string }?
	if type(raw) ~= "table" then
		return nil
	end
	local texts: { string } = {}
	for _, text in raw :: { [unknown]: unknown } do
		if type(text) ~= "string" then
			return nil
		end
		table.insert(texts, text)
	end
	return texts
end

-- Reads stored data without trusting it. Returns nothing if any of it is wrong.
local function readSave(raw: unknown): Save?
	if type(raw) ~= "table" then
		return nil
	end
	local data = raw :: { [string]: unknown }
	local owned, builds, selected = readCounts(data.owned), data.builds, data.selected
	local version = data.version
	-- A newer version means this server is out of date, and saving would lose whatever was added.
	if type(version) ~= "number" or version % 1 ~= 0 or version < 1 or version > VERSION then
		return nil
	end
	local scrap = if version < 2 then 0 else data.scrap
	local xp = if version < 2 then 0 else data.xp
	local level = if version < 4 then 1 else data.level
	local crates = if version < 5 then {} else readCounts(data.crates)
	local drops = if version < 5 then noDrops() else readDrops(data.drops)
	local feats = if version < 6 then {} else readCounts(data.feats)
	local achieved = if version < 6 then {} else readCounts(data.achieved)
	local market: Market? = if version < 7 then { day = 0, bought = {} } else readMarket(data.market)
	local paidWeek = if version < 8 then 0 else data.paidWeek
	if type(paidWeek) ~= "number" or not isCount(paidWeek) then
		return nil
	end
	local deaths = if version < 10 then 0 else data.deaths
	if type(deaths) ~= "number" or not isCount(deaths) then
		return nil
	end
	local kingpinDry = if version < 14 then 0 else data.kingpinDry
	if type(kingpinDry) ~= "number" or not isCount(kingpinDry) then
		return nil
	end
	-- Only a wish, so a bad one is dropped and the save still opens. Older saves have none.
	local marked = data.kingpinMark
	local mark = if type(marked) == "string" then OldPads.rotor(marked) or marked else nil
	local kingpinMark = if mark and Crates.canMark(mark) then mark else nil
	local daily: Contracts.Daily? = if version < 15 then { day = 0, progress = {} } else readDaily(data.daily)
	if not daily then
		return nil
	end
	local schemes: { Paint.Coat }? = if version < 9 then {} else Paint.readSchemes(data.schemes)
	local receipts = if version < 13 then {} else readTexts(data.receipts)
	if not feats or not achieved or not market or not schemes or not receipts then
		return nil
	end
	if not owned or not crates or not drops or type(builds) ~= "table" or type(selected) ~= "number" then
		return nil
	end
	if type(scrap) ~= "number" or type(xp) ~= "number" or not isCount(scrap) or not isCount(xp) then
		return nil
	end
	if type(level) ~= "number" or not isCount(level) or level < 1 then
		return nil
	end
	-- Only matches give XP, so a player with any has fought before.
	local firstFightDone = if version < 16 then xp > 0 else data.firstFightDone
	if type(firstFightDone) ~= "boolean" then
		return nil
	end
	local extras = if version < 17 then {} else readCounts(data.extras)
	local season = if version < 17 then Season.fresh() else readSeason(data.season)
	local gifting = if version < 17 then {} else readGifting(data.gifting)
	local emotes = if version < 18 then {} else readTexts(data.emotes)
	if not extras or not season or not gifting or not emotes then
		return nil
	end
	-- `owned` is a fresh copy, so this never changes what is stored.
	for id in table.clone(owned) do
		-- Body blocks are free now, so nobody owns copies of them. Plates, the looks of the big cube and the parts in OldParts left the game.
		if BuildRules.FREE[id] or OldPlates.frame(id) or OldPlates.bigBlock(id) or OldParts.has(id) then
			owned[id] = nil
		end
		-- Hover pads are rotors now. With the pads gone from the save, opening it again adds nothing.
		local rotor = OldPads.rotor(id)
		if rotor then
			owned[rotor] = (owned[rotor] or 0) + (owned[id] or 0)
			owned[id] = nil
		end
	end
	-- Only a wish too. A wish for a pad is one for its rotor, counted from the rotors they have now, or the pads that
	-- became rotors would end it. A bad count starts over at what they own now too.
	local wish = data.goal
	local rotorWish = if type(wish) == "string" then OldPads.rotor(wish) else nil
	local picked = rotorWish or wish
	local goal = if type(picked) == "string" and PartGoal.canPick(picked) then picked else nil
	local had = data.goalHad
	local goalHad = if not goal
		then nil
		elseif not rotorWish and type(had) == "number" and isCount(had) then had
		else owned[goal] or 0
	local save: Save = {
		version = VERSION,
		owned = owned,
		builds = {},
		selected = selected,
		scrap = scrap,
		xp = xp,
		level = level,
		crates = crates,
		drops = drops,
		feats = feats,
		achieved = achieved,
		market = market,
		paidWeek = paidWeek,
		schemes = schemes,
		deaths = deaths,
		receipts = receipts,
		kingpinDry = kingpinDry,
		kingpinMark = kingpinMark,
		goal = goal,
		goalHad = goalHad,
		daily = daily,
		firstFightDone = firstFightDone,
		extras = extras,
		season = season,
		gifting = gifting,
		emotes = emotes,
		-- Only comfort, so what is bad or missing is left out and the save still opens.
		settings = Settings.read(data.settings),
		outfit = if Outfit.read(data.outfit) then data.outfit :: string else nil,
		outfits = Outfit.readSaved(data.outfits),
	}
	for _, stored in builds :: { [unknown]: unknown } do
		local build = MechLayout.read(stored)
		if not build then
			return nil
		end
		table.insert(save.builds, build)
	end
	if not save.builds[selected] then
		return nil
	end
	-- Every player has two mechs for free, and a bought slot comes on top. A save from before that gets one more.
	if not extras[SaveRecord.SECOND_MECH] then
		extras[SaveRecord.SECOND_MECH] = 1
		table.insert(save.builds, table.clone(StarterKit.build))
		-- Someone who sold or fused a starter part gets it back, or the free mech couldn't fight.
		for id, count in StarterKit.owned do
			save.owned[id] = math.max(save.owned[id] or 0, count)
		end
	end
	return save
end

-- Opens what was stored for `server`. "busy" means another server still has it, so try again soon.
-- "broken" means it can't be read. In both cases nothing may be written.
function SaveRecord.open(raw: unknown, server: string, now: number): ("ok" | "busy" | "broken", Record?)
	local lock: Lock = { server = server, time = now }
	if raw == nil then
		return "ok", { save = fresh(), lock = lock }
	end
	if type(raw) ~= "table" then
		return "broken", nil
	end
	local data = raw :: { [string]: unknown }
	if type(data.lock) == "table" then
		local held = data.lock :: { [string]: unknown }
		if held.server ~= server and type(held.time) == "number" and now - held.time < LOCK_EXPIRES then
			return "busy", nil
		end
	end
	local save = readSave(data.save)
	if not save then
		return "broken", nil
	end
	return "ok", { save = save, lock = lock }
end

-- Reads a stored save only to look at it, whoever holds the lock. Never write the result back.
function SaveRecord.peek(raw: unknown): Save?
	return if type(raw) == "table" then readSave((raw :: { [string]: unknown }).save) else nil
end

-- Whether `server` still has the lock. If not, another server took over and this one must not write.
function SaveRecord.isMine(raw: unknown, server: string): boolean
	local lock = if type(raw) == "table" then (raw :: { [string]: unknown }).lock else nil
	return type(lock) == "table" and (lock :: { [string]: unknown }).server == server
end

return SaveRecord
