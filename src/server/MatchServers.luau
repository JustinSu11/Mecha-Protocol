--!strict
-- Whether matches get servers of their own, and whether this is one of them. See "Matches on their own servers" in
-- docs/DESIGN.md. The attribute MatchServers on Workspace switches them on. The place of an arena map is only for them.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local GameConfig = require(ReplicatedStorage.Shared.GameConfig)
local Maps = require(ReplicatedStorage.Shared.Maps)
local LevelMap = require(script.Parent.LevelMap)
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

local function read(id: string)
	for try = 1, READ_TRIES do
		local found, couldRead = TicketStore.plan(id)
		if couldRead then
			plan = found
			if found then
				-- The match runs by the rules of the hangar it was filled from, whatever its own place says.
				workspace:SetAttribute("Level", found.level)
				workspace:SetAttribute("Bracket", if found.bracket ~= TicketStore.EVERYONE then found.bracket else nil)
			elseif not Maps.at(game.PlaceId) or workspace:GetAttribute("TestGame") then
				-- A reserved server without a match, such as the one of the admins' move test, is a hangar like any other. In
				-- the place of a map it isn't: whoever comes there after the match was over still gets a match.
				match = nil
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

-- Call before anything loads a save: a player whose save is there without `Arriving` stays in the hangar.
function MatchServers.start()
	-- Studio has no other servers, and a private server is only for those its owner lets in.
	isOn = (workspace:GetAttribute("MatchServers") == true or Maps.at(game.PlaceId) ~= nil)
		and game.PrivateServerOwnerId == 0
	local id = game.PrivateServerId
	-- Only in the test build: in Studio a server's own id says nothing, so the first player brings the match's. The Mechyard's
	-- matches run in the hangar's place, so every server has to ask.
	local isStudio = RunService:IsStudio()
	if isStudio then
		id = "studio"
	end
	if not isOn or id == "" then
		return
	end
	match, isKnown = id, false
	Players.PlayerAdded:Connect(mark)
	for _, player in Players:GetPlayers() do
		mark(player)
	end
	task.spawn(function()
		if isStudio then
			local first = Players:GetPlayers()[1] or Players.PlayerAdded:Wait()
			local data: any = first:GetJoinData().TeleportData
			id = if type(data) == "table" and type(data.match) == "string" then data.match else "none"
			print(`TESTGAME match {id}`)
			match = id
		end
		read(id)
	end)
end

-- For a map with airlocks, where players get ready by standing in one.
function MatchServers.stop()
	isOn, match, plan = false, nil, nil
	for _, player in Players:GetPlayers() do
		player:SetAttribute("Arriving", nil)
	end
end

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
	if not Maps.at(game.PlaceId) then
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
