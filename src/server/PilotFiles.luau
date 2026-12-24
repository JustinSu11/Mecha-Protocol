--!strict
-- What anyone may see about a pilot: their totals and the mech they pilot now. Nothing else of a save leaves here.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local BuildRules = require(ReplicatedStorage.Shared.BuildRules)
local PilotStats = require(ReplicatedStorage.Shared.PilotStats)
local PlayerData = require(script.Parent.PlayerData)

local PilotFiles = {}

-- A pilot who isn't in this server is read again after this many seconds, to stay inside Roblox's data store limits.
local KEEP_FOR = 300
-- The most files of pilots elsewhere that are kept at once.
local MOST_KEPT = 100

local kept: { [number]: { time: number, file: PilotStats.File? } } = {}
local keptCount = 0

local function text(player: Player, name: string): string?
	local value = player:GetAttribute(name)
	return if typeof(value) == "string" and value ~= "" then value else nil
end

-- Everyone in this server whose save has loaded.
function PilotFiles.here(): { PilotStats.Line }
	local lines: { PilotStats.Line } = {}
	for _, player in Players:GetPlayers() do
		local save = PlayerData.get(player)
		if save then
			table.insert(lines, {
				id = player.UserId,
				name = player.DisplayName,
				clan = text(player, "ClanTag"),
				sheet = PilotStats.of(save),
				power = BuildRules.power(save.builds[save.selected]),
			})
		end
	end
	PilotStats.sort(lines)
	return lines
end

local function readElsewhere(id: number): PilotStats.File?
	local save = PlayerData.peek(id)
	if not save then
		return nil
	end
	return {
		id = id,
		name = Players:GetNameFromUserIdAsync(id),
		clone = save.deaths + 1,
		sheet = PilotStats.of(save),
		build = save.builds[save.selected],
	}
end

local function isFresh(id: number): boolean
	local found = kept[id]
	return found ~= nil and os.clock() - found.time < KEEP_FOR
end

-- Whether asking for this pilot reads nothing from the data stores.
function PilotFiles.knows(id: number): boolean
	return Players:GetPlayerByUserId(id) ~= nil or isFresh(id)
end

-- One pilot, here or anywhere else. Nothing if they never played. Throws if the data store can't be reached.
function PilotFiles.of(id: number): PilotStats.File?
	local player = Players:GetPlayerByUserId(id)
	if player then
		local save = PlayerData.get(player)
		return if save
			then {
				id = id,
				name = player.DisplayName,
				clone = save.deaths + 1,
				title = text(player, "Title"),
				clan = text(player, "ClanTag"),
				sheet = PilotStats.of(save),
				build = save.builds[save.selected],
			}
			else nil
	end
	if isFresh(id) then
		return kept[id].file
	end
	local file = readElsewhere(id)
	if not kept[id] then
		if keptCount >= MOST_KEPT then
			table.clear(kept)
			keptCount = 0
		end
		keptCount += 1
	end
	kept[id] = { time = os.clock(), file = file }
	return file
end

return PilotFiles
