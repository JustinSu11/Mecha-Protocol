--!strict
-- What a player's save looks like, and the rules for opening one safely. Only the server opens saves.
local BuildRules = require("./BuildRules")
local StarterKit = require("./StarterKit")

local SaveRecord = {}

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
}
-- The lock names the server that has the save open, so two servers never write it at once.
export type Lock = { server: string, time: number }
export type Record = { save: Save, lock: Lock? }

-- Version 2 added scrap and xp. Version 3 added paint to the parts of a build.
-- Version 4 added level.
local VERSION = 4
-- A server that crashed never releases its lock. After this many seconds without a refresh, it no longer counts.
local LOCK_EXPIRES = 300

local function fresh(): Save
	return {
		version = VERSION,
		owned = table.clone(StarterKit.owned),
		builds = { StarterKit.build },
		selected = 1,
		scrap = 0,
		xp = 0,
		level = 1,
	}
end

local function isCount(value: number): boolean
	return value >= 0 and value % 1 == 0 and value < 1e9
end

-- Reads stored data without trusting it. Returns nothing if any of it is wrong.
local function readSave(raw: unknown): Save?
	if type(raw) ~= "table" then
		return nil
	end
	local data = raw :: { [string]: unknown }
	local owned, builds, selected = data.owned, data.builds, data.selected
	local version = data.version
	-- A newer version means this server is out of date, and saving would lose whatever was added.
	if type(version) ~= "number" or version % 1 ~= 0 or version < 1 or version > VERSION then
		return nil
	end
	local scrap = if version < 2 then 0 else data.scrap
	local xp = if version < 2 then 0 else data.xp
	local level = if version < 4 then 1 else data.level
	if type(owned) ~= "table" or type(builds) ~= "table" or type(selected) ~= "number" then
		return nil
	end
	if type(scrap) ~= "number" or type(xp) ~= "number" or not isCount(scrap) or not isCount(xp) then
		return nil
	end
	if type(level) ~= "number" or not isCount(level) or level < 1 then
		return nil
	end
	local save: Save = {
		version = VERSION,
		owned = {},
		builds = {},
		selected = selected,
		scrap = scrap,
		xp = xp,
		level = level,
	}
	for id, count in owned :: { [unknown]: unknown } do
		if type(id) ~= "string" or type(count) ~= "number" or not isCount(count) then
			return nil
		end
		save.owned[id] = count
	end
	for _, stored in builds :: { [unknown]: unknown } do
		local build = BuildRules.read(stored)
		if not build then
			return nil
		end
		table.insert(save.builds, build)
	end
	return if save.builds[selected] then save else nil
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

-- Whether `server` still has the lock. If not, another server took over and this one must not write.
function SaveRecord.isMine(raw: unknown, server: string): boolean
	local lock = if type(raw) == "table" then (raw :: { [string]: unknown }).lock else nil
	return type(lock) == "table" and (lock :: { [string]: unknown }).server == server
end

return SaveRecord
