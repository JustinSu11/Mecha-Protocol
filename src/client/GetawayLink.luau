--!strict
-- What this device knows about the Getaway: the ride that runs, and what the player has. It also sends what they ask for.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Getaway = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("Getaway"))

local GetawayLink = {}

-- `left` is in seconds, and `ends` the server's time when it is over.
export type Ride = { owner: string, isMine: boolean, ends: number, left: number }

local player = Players.LocalPlayer

function GetawayLink.ride(): Ride?
	local board = ReplicatedStorage:FindFirstChild("Getaway")
	local owner, ends = board and board:GetAttribute("Owner"), board and board:GetAttribute("EndsAt")
	if not board or type(owner) ~= "string" or type(ends) ~= "number" then
		return nil
	end
	local left = math.max(ends - workspace:GetServerTimeNow(), 0)
	return { owner = owner, isMine = board:GetAttribute("OwnerId") == player.UserId, ends = ends, left = left }
end

-- How many of one entry of the save the player has.
function GetawayLink.count(key: string): number
	local value = player:GetAttribute(key)
	return if type(value) == "number" then value else 0
end

-- Everything of the save that Getaway and Looks ask about.
function GetawayLink.extras(): { [string]: number }
	local extras: { [string]: number } = {}
	for key, value in player:GetAttributes() do
		if type(value) == "number" then
			extras[key] = value
		end
	end
	return extras
end

function GetawayLink.ask(what: "Call" | "HopOn" | "HopOff")
	local remote = ReplicatedStorage:FindFirstChild("GetawayAsk")
	if remote and remote:IsA("RemoteEvent") then
		remote:FireServer(what)
	end
end

-- Whether today's gift is still open.
function GetawayLink.hasGift(): boolean
	return Getaway.hasGift(GetawayLink.extras(), os.time() // 86400)
end

return GetawayLink
