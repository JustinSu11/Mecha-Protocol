--!strict
-- Only in the test build of the private test game, never merged. Switches match servers on, finds the places by name,
-- and keeps every time that was measured in the data store "TestGame", so nobody has to read numbers off a screen.
local DataStoreService = game:GetService("DataStoreService")
local HttpService = game:GetService("HttpService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local GameConfig = require(ReplicatedStorage.Shared.GameConfig)
local Maps = require(ReplicatedStorage.Shared.Maps)
local TestPlaces = require(ReplicatedStorage.Shared.TestPlaces)

local TestGame = {}

local TRIES = 5
-- A device runs the ten moves by itself once in this many seconds.
local AGAIN_AFTER = 12 * 3600
local MOST_TEXT = 20000

local function keep(key: string, entry: { [string]: unknown })
	entry.at, entry.place, entry.version, entry.studio =
		os.time(), game.PlaceId, game.PlaceVersion, RunService:IsStudio()
	print(`TESTGAME {key} {HttpService:JSONEncode(entry)}`)
	task.spawn(function()
		for try = 1, TRIES do
			local ok, problem = pcall(function()
				DataStoreService:GetDataStore("TestGame"):UpdateAsync(key, function(old: unknown): any
					local list = if type(old) == "table" then old :: { unknown } else {}
					table.insert(list, entry)
					return list
				end)
			end)
			if ok then
				return
			end
			warn(`TESTGAME try {try}: {problem}`)
			task.wait(6)
		end
	end)
end

-- Everything the game itself counts about moves goes here too.
function TestGame.event(player: Player, name: string, value: number?, detail: string?)
	if name == "ServerMove" or name == "SecondsToArena" then
		keep("events", { user = player.UserId, name = name, value = value, detail = detail })
	end
end

local function places(): { [string]: number }
	for try = 1, TRIES do
		local found: { [string]: number } = {}
		local ok, problem = pcall(function()
			local pages = game:GetService("AssetService"):GetGamePlacesAsync() :: StandardPages
			while true do
				for _, entry in pages:GetCurrentPage() :: { any } do
					found[entry.Name] = entry.PlaceId
				end
				if pages.IsFinished then
					break
				end
				pages:AdvanceToNextPageAsync()
			end
		end)
		if ok then
			return found
		end
		warn(`TESTGAME no places, try {try}: {problem}`)
		task.wait(2)
	end
	return {}
end

-- Call before everything else. It waits until the places are known.
function TestGame.start()
	workspace:SetAttribute("TestGame", true)
	local home = TestPlaces.write(places())
	TestPlaces.read()
	GameConfig.Levels.Solo.placeId = home or game.PlaceId
	if not Maps.at(game.PlaceId) then
		workspace:SetAttribute("MatchServers", true)
	end
	local maps: { string } = Maps.playable(math.huge)
	print(`TESTGAME hangar {home}, maps {table.concat(maps, " ")}, here {game.PlaceId}`)
	keep(
		"servers",
		{ hangar = home, maps = maps, reserved = game.PrivateServerId ~= "", start = workspace.DistributedGameTime }
	)

	local ask = Instance.new("RemoteFunction")
	ask.Name = "TestGame"
	-- Without a result it says whether this device should run the ten moves now.
	ask.OnServerInvoke = function(player: Player, device: unknown, result: unknown): boolean
		if type(device) ~= "string" or #device > 20 then
			return false
		end
		local key = `moves {device} {player.UserId}`
		if type(result) == "string" and #result <= MOST_TEXT then
			local ok, state = pcall(HttpService.JSONDecode, HttpService, result)
			if ok then
				keep(key, { state = state })
			end
			return ok
		end
		local ok, list = pcall(function(): any
			return DataStoreService:GetDataStore("TestGame"):GetAsync(key)
		end)
		local last = if ok and type(list) == "table" then list[#list] else nil
		return ok and Maps.at(game.PlaceId) == nil and (not last or os.time() - last.at > AGAIN_AFTER)
	end
	ask.Parent = ReplicatedStorage
end

-- Where the next test move goes: any map, or the hangar's place while there is none.
function TestGame.target(): number
	local maps = Maps.playable(math.huge)
	if #maps == 0 then
		return GameConfig.Levels.Solo.placeId or game.PlaceId
	end
	local map = Maps.get(maps[Random.new():NextInteger(1, #maps)])
	return if map then map.place else game.PlaceId
end

return TestGame
