--!strict
-- Knows who may buy random items. Some countries don't allow it, and Roblox says who that applies to.
local Players = game:GetService("Players")
local PolicyService = game:GetService("PolicyService")
local Tracking = require(script.Parent.Tracking)

local RandomItemPolicy = {}

-- After this many failed checks, nobody waits for the answer any more.
local TRIES = 3
-- The first pause after a failed check, in seconds. It doubles each time, up to the longest.
local TRY_AGAIN_AFTER = 5
local LONGEST_PAUSE = 60

-- Nothing while Roblox hasn't answered.
local allowed: { [Player]: boolean } = {}
local gaveUp: { [Player]: boolean } = {}

-- False until Roblox has said yes, so a failed check never sells a crate to a restricted player.
function RandomItemPolicy.allows(player: Player): boolean
	return allowed[player] == true
end

-- Waits for Roblox's answer: whether the player may have crates. Nothing if it isn't known after the first checks, or
-- the player leaves first. That is no restriction, so never turn anything paid for into something else on it.
function RandomItemPolicy.wait(player: Player): boolean?
	while allowed[player] == nil and not gaveUp[player] and player.Parent do
		task.wait(0.1)
	end
	return allowed[player]
end

function RandomItemPolicy.start()
	local function join(player: Player)
		local tries, pause = 0, TRY_AGAIN_AFTER
		while player.Parent do
			local ok, policy = pcall(function()
				return PolicyService:GetPolicyInfoForPlayerAsync(player)
			end)
			if not player.Parent then
				return
			end
			if ok then
				allowed[player] = policy.ArePaidRandomItemsRestricted == false
				-- The crate screen hides its prices from everyone else.
				player:SetAttribute("CanBuyCrates", allowed[player])
				Tracking.event(player, "CrateRules", 1, if allowed[player] then "Allowed" else "Restricted")
				return
			end
			warn(`Checking the policy for {player.UserId} failed: {policy}`)
			tries += 1
			if tries == TRIES then
				gaveUp[player] = true
				Tracking.event(player, "CrateRules", 1, "Unknown")
			end
			task.wait(pause)
			pause = math.min(pause * 2, LONGEST_PAUSE)
		end
	end
	Players.PlayerAdded:Connect(join)
	for _, player in Players:GetPlayers() do
		task.spawn(join, player)
	end
	Players.PlayerRemoving:Connect(function(player)
		allowed[player] = nil
		gaveUp[player] = nil
	end)
end

return RandomItemPolicy
