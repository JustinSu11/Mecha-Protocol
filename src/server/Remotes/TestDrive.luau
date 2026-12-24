--!strict
-- A player asks to test their build in the yard and to come back, or to try a part that is for sale.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TryPart = require(ReplicatedStorage.Shared.TryPart)
local TryDrive = require(script.Parent.Parent.TryDrive)

local TestDrive = {}

-- Seconds between two starts of one player, and between two returns, because each builds the mech again for everyone.
local START_GAP, BACK_GAP = 2, 1
local AGAIN = "Please try again in a moment"

function TestDrive.start()
	local test = Instance.new("RemoteFunction")
	test.Name = "TestDrive"
	test.Parent = ReplicatedStorage
	local try = Instance.new("RemoteFunction")
	try.Name = "TryPart"
	try.Parent = ReplicatedStorage
	local started: { [Player]: number } = {}
	local returned: { [Player]: number } = {}
	Players.PlayerRemoving:Connect(function(player)
		started[player], returned[player] = nil, nil
		TryDrive.forget(player)
	end)
	local function mayStart(player: Player): boolean
		local now = os.clock()
		if now - (started[player] or -math.huge) < START_GAP then
			return false
		end
		started[player] = now
		return true
	end
	-- True drives the saved build in the yard, false goes back. Returns whether it worked, and why not.
	test.OnServerInvoke = function(player: Player, on: unknown): (boolean, string?)
		if on == true then
			if not mayStart(player) then
				return false, AGAIN
			end
			local problem = TryDrive.test(player)
			return problem == nil, problem
		elseif on == false then
			local now = os.clock()
			if now - (returned[player] or -math.huge) < BACK_GAP then
				return false, AGAIN
			end
			returned[player] = now
			return TryDrive.stop(player), nil
		end
		return false, nil
	end
	-- `id` is a part that the store or a Robux page sells. Returns whether it worked, and why not.
	try.OnServerInvoke = function(player: Player, id: unknown): (boolean, string?)
		if type(id) ~= "string" or not TryPart.isSold(id) then
			return false, "That part can't be tried"
		elseif not mayStart(player) then
			return false, AGAIN
		end
		local problem = TryDrive.try(player, id)
		return problem == nil, problem
	end
end

return TestDrive
