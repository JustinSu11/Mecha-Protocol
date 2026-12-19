--!strict
-- A player asks to fire at a point, or sends no point when they let go of the trigger.
-- The server owns the cooldowns, the hits and the damage.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Barrel = require(ReplicatedStorage.Shared.Barrel)
local Weapons = require(script.Parent.Parent.Weapons)

local Fire = {}

-- The client sends 10 a second while the trigger is held. Anything much faster is dropped.
local SHORTEST_GAP = 0.05
local FARTHEST = 1e5
-- Roblox drops an unreliable message that is too big, so a mech with many guns sends several.
local SHOTS_PER_MESSAGE = 10

local shown = Instance.new("UnreliableRemoteEvent")
shown.Name = "Shots"

-- Shows shots on every device.
function Fire.show(shots: { Barrel.Shot })
	for first = 1, #shots, SHOTS_PER_MESSAGE do
		local final = math.min(first + SHOTS_PER_MESSAGE - 1, #shots)
		shown:FireAllClients(table.move(shots, first, final, 1, {}))
	end
end

-- `mechOf` says which mech a player is piloting, so nobody can fire someone else's.
function Fire.start(mechOf: (Player) -> Model?)
	local ask = Instance.new("RemoteEvent")
	ask.Name = "Fire"
	ask.Parent = ReplicatedStorage
	shown.Parent = ReplicatedStorage

	local last: { [Player]: number } = {}
	-- Who holds the trigger. Letting go only counts once for each time they fired.
	local holding: { [Player]: true } = {}
	Players.PlayerRemoving:Connect(function(player)
		last[player], holding[player] = nil, nil
	end)
	ask.OnServerEvent:Connect(function(player: Player, target: unknown, press: unknown)
		if target == nil then
			local mech = if holding[player] then mechOf(player) else nil
			holding[player] = nil
			if mech then
				Weapons.release(mech)
			end
			return
		end
		local now = os.clock()
		if now - (last[player] or 0) < SHORTEST_GAP then
			return
		end
		last[player] = now
		-- This comparison is also false for a target that isn't a number.
		if typeof(target) ~= "Vector3" or not (target.Magnitude < FARTHEST) then
			return
		end
		-- It only tells one press from the next. Not a number is the one number that differs from itself.
		if type(press) ~= "number" or press ~= press then
			return
		end
		local mech = mechOf(player)
		if not mech then
			return
		end
		holding[player] = true
		Fire.show(Weapons.fire(mech, target, press))
	end)
end

return Fire
