--!strict
-- Whether matches get servers of their own, and whether this is one of them. See "Matches on their own servers" in
-- docs/DESIGN.md. They are on once another map than the one beside the hangar has its place. The attribute MatchServers
-- on Workspace says otherwise: false keeps them off, and true has them with one map too. The place of an arena map is only
-- for them.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local GameConfig = require(ReplicatedStorage.Shared.GameConfig)
local LevelMap = require(script.Parent.LevelMap)
local MapPlaces = require(script.Parent.MapPlaces)
local TicketStore = require(script.Parent.TicketStore)

local MatchServers = {}

-- Roblox fails now and then. Without an answer this counts as a match's server, only with nobody to wait for.
local READ_TRIES, READ_AGAIN_AFTER = 5, 1

local isOn = false
-- The match this server is for, and who is expected.
local match: string? = nil
local plan: TicketStore.Plan? = nil
-- Whether it is known by now what this server is.
local isKnown = true

-- Everyone who comes to a match's server is behind the loading screen from the start, so they never see its hangar first.
local function mark(player: Player)
	if match then
		player:SetAttribute("Arriving", true)
	end
end

-- Whether this place has a hangar. Every other place of the game is the one of an arena map.
local function isHangarPlace(): boolean
	for _, level in GameConfig.Levels do
		if level.placeId == game.PlaceId then
			return true
		end
	end
	return false
end

local function read(id: string)
	for try = 1, READ_TRIES do
		local found, couldRead = TicketStore.plan(id)
		if couldRead then
			plan = found
			if found then
				-- The match runs by the rules of the hangar it was filled from, whatever its own place says.
				workspace:SetAttribute("Level", found.level)
				workspace:SetAttribute("Bracket", if found.bracket ~= TicketStore.EVERYONE then found.bracket else nil)
			elseif isHangarPlace() then
				-- A reserved server without a match, such as the one of the admins' move test, is a hangar like any other, and
				-- runs its matches itself. If the way to match servers is broken, nobody goes in circles that way. In the place
				-- of a map it isn't one: whoever comes there after the match was over still gets a match.
				match, isOn = nil, false
				for _, player in Players:GetPlayers() do
					player:SetAttribute("Arriving", nil)
				end
			end
			break
		elseif try < READ_TRIES then
			task.wait(READ_AGAIN_AFTER)
		end
	end
	isKnown = true
end

-- Call before anything loads a save: a player whose save is there without `Arriving` stays in the hangar. It doesn't wait.
function MatchServers.start()
	local asked: unknown = workspace:GetAttribute("MatchServers")
	-- Studio has no other servers, and a private server is only for those its owner lets in.
	if RunService:IsStudio() or game.PrivateServerOwnerId ~= 0 or asked == false then
		return
	end
	local id = game.PrivateServerId
	isKnown = false
	if id == "" then
		-- Main goes on meanwhile, because purchases have to be answered from the start.
		task.spawn(function()
			local hasOtherMap = MapPlaces.find()
			isOn = hasOtherMap or asked == true
			isKnown = true
		end)
		return
	end
	isOn, match = true, id
	-- Only for FIGHT AGAIN, which can lead to another map.
	task.spawn(MapPlaces.find)
	Players.PlayerAdded:Connect(mark)
	for _, player in Players:GetPlayers() do
		mark(player)
	end
	task.spawn(read, id)
end

-- For a map with airlocks, where players get ready by standing in one.
function MatchServers.stop()
	isOn, match, plan = false, nil, nil
	for _, player in Players:GetPlayers() do
		player:SetAttribute("Arriving", nil)
	end
end

-- Only right once `match` has answered.
function MatchServers.isOn(): boolean
	return isOn
end

-- The match this server is for, or nothing on a hangar server. Until that is known, it waits.
function MatchServers.match(): string?
	while not isKnown do
		task.wait()
	end
	return match
end

-- The Roblox place with the hangar of this level, where everyone goes after a match.
function MatchServers.home(): number
	if isHangarPlace() then
		return game.PlaceId
	end
	return GameConfig.Levels[LevelMap.level()].placeId or game.PlaceId
end

-- The squads that were sent here when the match was made, without those who came later.
function MatchServers.expected(): { { number } }
	local squads: { { number } } = {}
	local known = plan
	if known then
		for _, ticket in known.tickets do
			table.insert(squads, ticket.users)
		end
	end
	return squads
end

return MatchServers
