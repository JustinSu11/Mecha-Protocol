--!strict
-- A player asks which parts they own and can spare, or to fuse ten of them into one of the next grade.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Fusing = require(ReplicatedStorage.Shared.Fusing)
local Alerts = require(script.Parent.Parent.Alerts)
local Docks = require(script.Parent.Parent.Docks)
local PlayerData = require(script.Parent.Parent.PlayerData)

local FuseParts = {}

local SHORTEST_GAP = 0.3

local function readUsed(raw: unknown): { [string]: number }?
	if type(raw) ~= "table" then
		return nil
	end
	local used: { [string]: number } = {}
	local kinds = 0
	for id, count in raw :: { [unknown]: unknown } do
		kinds += 1
		if kinds > Fusing.COUNT or type(id) ~= "string" or type(count) ~= "number" then
			return nil
		end
		used[id] = count
	end
	return used
end

function FuseParts.start()
	local spares = Instance.new("RemoteFunction")
	spares.Name = "SpareParts"
	spares.Parent = ReplicatedStorage
	local fuse = Instance.new("RemoteFunction")
	fuse.Name = "FuseParts"
	fuse.Parent = ReplicatedStorage
	local last: { [Player]: number } = {}
	Players.PlayerRemoving:Connect(function(player)
		last[player] = nil
	end)
	local function isTooSoon(player: Player): boolean
		local now = os.clock()
		if now - (last[player] or 0) < SHORTEST_GAP then
			return true
		end
		last[player] = now
		return false
	end
	-- Maps each part the player can spare to how many, and then each part they own to how many, for the
	-- inventory window. Nothing if they asked too soon or their save hasn't loaded.
	spares.OnServerInvoke = function(player: Player): ({ [string]: number }?, { [string]: number }?)
		local save = PlayerData.get(player)
		if isTooSoon(player) or not save then
			return nil, nil
		end
		return PlayerData.spares(player), save.owned
	end
	-- Returns what went wrong, or nothing if the part was made.
	fuse.OnServerInvoke = function(player: Player, target: unknown, raw: unknown): string?
		if isTooSoon(player) then
			return "Please try again in a moment"
		end
		local used = readUsed(raw)
		if type(target) ~= "string" or not used then
			return "That can't be fused"
		end
		if not Docks.isDocked(player) then
			return "Your mech has to be in its dock"
		end
		local problem = PlayerData.fuse(player, target, used)
		if not problem then
			Alerts.fused(player, target)
		end
		return problem
	end
end

return FuseParts
