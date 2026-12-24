--!strict
-- Looking up a pilot who isn't remembered reads the data stores, and saving and joining need the same reads. So each
-- player gets a few lookups a minute, and nobody gets one while the server has few reads left.
local DataStoreService = game:GetService("DataStoreService")
local Players = game:GetService("Players")

local LookupBudget = {}

-- A lookup is paid off after this many seconds, and a player can be this many seconds ahead: 10 at once, then one
-- every 3 seconds.
local COSTS, AHEAD = 3, 30
-- Reads left alone for saves and joins: this many, and this many for each player. Everyone is saved at once when a
-- server shuts down.
local KEPT_BACK, KEPT_FOR_EACH = 20, 2

-- When each user's lookups so far are paid off. Kept after they leave, so rejoining doesn't start over.
local paid: { [number]: number } = {}

-- Whether this player may read the stores for a lookup now. Counts it if so.
function LookupBudget.take(player: Player): boolean
	local left = DataStoreService:GetRequestBudgetForRequestType(Enum.DataStoreRequestType.StandardRead)
	if left <= KEPT_BACK + KEPT_FOR_EACH * #Players:GetPlayers() then
		return false
	end
	local now = os.clock()
	local from = math.max(paid[player.UserId] or 0, now)
	if from + COSTS - now > AHEAD then
		return false
	end
	paid[player.UserId] = from + COSTS
	return true
end

return LookupBudget
