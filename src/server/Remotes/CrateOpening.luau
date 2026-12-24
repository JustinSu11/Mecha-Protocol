--!strict
-- A player asks to open one of their crates, or to buy one with Scrap. The server rolls what is inside.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local CrateFilm = require(ReplicatedStorage.Shared.CrateFilm)
local Crates = require(ReplicatedStorage.Shared.Crates)
local Parts = require(ReplicatedStorage.Shared.Parts)
local Alerts = require(script.Parent.Parent.Alerts)
local Docks = require(script.Parent.Parent.Docks)
local Funnels = require(script.Parent.Parent.Funnels)
local PlayerData = require(script.Parent.Parent.PlayerData)
local RandomItemPolicy = require(script.Parent.Parent.RandomItemPolicy)

local CrateOpening = {}

local SHORTEST_GAP = 0.3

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
			local dry, best = Crates.dryAtBest(parts, dryBefore), Crates.best(parts)
			-- The news waits for the film to end, so it never gives the part away.
			task.delay(CrateFilm.length(Parts.list[best].grade), Alerts.opened, player, id, best, dry)
		end
		return parts
	end
	-- Returns whether the player got the crate.
	buy.OnServerInvoke = function(player: Player, id: unknown): boolean
		if type(id) ~= "string" or not isFree(player) or not RandomItemPolicy.allows(player) then
			return false
		end
		local worked = PlayerData.buyCrate(player, id)
		Funnels.shopping(player, worked)
		return worked
	end
end

return CrateOpening
