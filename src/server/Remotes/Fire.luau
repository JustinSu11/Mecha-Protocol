--!strict
-- A player asks to fire at a point, or sends no point when they let go of the trigger. For a point on a mech they also say
-- which block it is on and where on it.
-- The server owns the cooldowns, the hits and the damage.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Barrel = require(ReplicatedStorage.Shared.Barrel)
local Weapons = require(script.Parent.Parent.Weapons)

local Fire = {}

-- The client sends 10 a second while the trigger is held. Anything much faster is dropped.
local SHORTEST_GAP = 0.05
local FARTHEST = 1e5
-- How far a mech can be from where a player sees it, in studs: the way it goes during a slow connection, and the bounce
-- of its body.
local MOST_BEHIND = 100
-- A hit can lie this far outside its block, because of rounding.
local ROUNDING = 0.1

local shown = Instance.new("UnreliableRemoteEvent")
shown.Name = "Shots"

-- Shows shots on every device.
function Fire.show(shots: { Barrel.Shot })
	for _, message in Barrel.messages(shots) do
		shown:FireAllClients(message)
	end
end

-- Where the player aims, as the server sees it. Every device lets a mech's body bounce and lean with its steps, and shows
-- it a moment late, so the same spot in the world is on another block here. The place on the block is the same.
local function aimedAt(target: Vector3, block: unknown, place: unknown): Vector3
	if typeof(block) ~= "Instance" or not block:IsA("BasePart") or typeof(place) ~= "Vector3" then
		return target
	end
	-- A part that broke off meanwhile lies somewhere else.
	if block:GetAttribute("Index") == nil or not block:FindFirstAncestor("Mechs") then
		return target
	end
	local most = block.Size / 2 + Vector3.one * ROUNDING
	-- Written this way around, so a place that isn't a number fails too.
	if not (math.abs(place.X) <= most.X and math.abs(place.Y) <= most.Y and math.abs(place.Z) <= most.Z) then
		return target
	end
	local spot = block.CFrame * place
	return if (spot - target).Magnitude <= MOST_BEHIND then spot else target
end

-- `mechOf` says which mech a player is piloting, so nobody can fire someone else's.
function Fire.start(mechOf: (Player) -> Model?)
	local ask = Instance.new("RemoteEvent")
	ask.Name = "Fire"
	ask.Parent = ReplicatedStorage
	shown.Parent = ReplicatedStorage
	-- Where a missile's damage went past a shield, so every device shows the hit on the armor too.
	local spills = Instance.new("UnreliableRemoteEvent")
	spills.Name = "Spills"
	spills.Parent = ReplicatedStorage
	Weapons.onPunch(function(shot: Barrel.Shot)
		Fire.show({ shot })
	end)
	Weapons.onSpill(function(gun: BasePart, at: Vector3, soaked: number)
		spills:FireAllClients(gun, at, soaked)
	end)

	local last: { [Player]: number } = {}
	-- Who holds the trigger. Letting go only counts once for each time they fired.
	local holding: { [Player]: true } = {}
	Players.PlayerRemoving:Connect(function(player)
		last[player], holding[player] = nil, nil
	end)
	ask.OnServerEvent:Connect(function(player: Player, target: unknown, press: unknown, block: unknown, place: unknown)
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
		-- It only tells one press from the next. Written this way around, so not a number fails too.
		if type(press) ~= "number" or not (math.abs(press) < math.huge) then
			return
		end
		local mech = mechOf(player)
		if not mech then
			return
		end
		holding[player] = true
		Fire.show(Weapons.fire(mech, aimedAt(target, block, place), press))
	end)
end

return Fire
