--!strict
-- A player asks to open one of their crates, or to buy one with Scrap. The server rolls what is inside.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local CrateFilms = require(ReplicatedStorage.Shared.CrateFilms)
local Crates = require(ReplicatedStorage.Shared.Crates)
local FilmPlace = require(ReplicatedStorage.Shared.FilmPlace)
local Alerts = require(script.Parent.Parent.Alerts)
local Docks = require(script.Parent.Parent.Docks)
local Funnels = require(script.Parent.Parent.Funnels)
local PlayerData = require(script.Parent.Parent.PlayerData)
local RandomItemPolicy = require(script.Parent.Parent.RandomItemPolicy)

local CrateOpening = {}

local SHORTEST_GAP = 0.3

-- Sends the player's device the part of the yard where their film plays. The pilot stands too far away for it.
local function loadYard(player: Player)
	local yard = workspace:FindFirstChild("SoloYard")
	local middle, dock = yard and yard:GetAttribute("HangarMiddle"), Docks.homeOf(player)
	if typeof(middle) == "Vector3" and dock then
		local spot = FilmPlace.landing(middle, dock).Position
		local worked, problem = pcall(function()
			player:RequestStreamAroundAsync(spot, CrateFilms.LONGEST_WAIT)
		end)
		if not worked then
			warn(`The yard didn't load for the film of {player.Name}: {problem}`)
		end
	end
end

function CrateOpening.start()
	local open = Instance.new("RemoteFunction")
	open.Name = "OpenCrate"
	open.Parent = ReplicatedStorage
	local buy = Instance.new("RemoteFunction")
	buy.Name = "BuyCrate"
	buy.Parent = ReplicatedStorage
	local last: { [Player]: number } = {}
	Players.PlayerRemoving:Connect(function(player)
		last[player] = nil
	end)
	-- Whether the player may open or buy something right now.
	local function isFree(player: Player): boolean
		local now = os.clock()
		if now - (last[player] or 0) < SHORTEST_GAP then
			return false
		end
		last[player] = now
		return Docks.isOutOfMatch(player)
	end
	-- Opens one crate, or several if `many` is true. Returns the parts that were inside, or nothing if none was opened.
	open.OnServerInvoke = function(player: Player, id: unknown, choice: unknown, many: unknown): { string }?
		if type(id) ~= "string" or type(choice) ~= "string" or not isFree(player) then
			return nil
		end
		local crate = Crates.list[id]
		if crate and crate.paid and not RandomItemPolicy.allows(player) then
			return nil
		end
		local parts, dryBefore = PlayerData.openCrates(player, id, choice, many == true)
		if parts then
			local dry = Crates.dryAtBest(parts, dryBefore)
			local best = Crates.best(parts)
			if CrateFilms.find(id, best) then
				task.spawn(loadYard, player)
			end
			task.delay(CrateFilms.openingTime(id, best), Alerts.opened, player, id, best, dry)
		end
		return parts
	end
	-- Returns whether the player got the crate.
	buy.OnServerInvoke = function(player: Player, id: unknown): boolean
		if type(id) ~= "string" or not isFree(player) or not RandomItemPolicy.allows(player) then
			return false
		end
		local worked = PlayerData.buyCrate(player, id)
		local crate = Crates.list[id]
		if crate then
			Funnels.shopping(player, id, worked, crate.price)
		end
		return worked
	end
end

return CrateOpening
