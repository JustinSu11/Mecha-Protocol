--!strict
-- Tells everyone who isn't in a match when a player gets something good from a crate or by fusing. A Forbidden part
-- from a crate goes to every server.
local MessagingService = game:GetService("MessagingService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Crates = require(ReplicatedStorage.Shared.Crates)
local Parts = require(ReplicatedStorage.Shared.Parts)
local Docks = require(script.Parent.Docks)

local Alerts = {}

local FUSED_FROM_GRADE = 7
local TOPIC = "RareDrop"

local event = Instance.new("RemoteEvent")
event.Name = "Alert"
event.Parent = ReplicatedStorage

-- `everywhere` says that every server got this alert, so the banner can say so.
-- `dry` is how many Kingpin Crates in a row came before the part, for its true odds.
local function send(name: string, partId: string, crateId: string?, everywhere: boolean, dry: number?)
	for _, player in Players:GetPlayers() do
		if Docks.isOutOfMatch(player) then
			event:FireClient(player, name, partId, crateId, everywhere, dry)
		end
	end
end

-- Call once after opening crates, with the best part.
function Alerts.opened(owner: Player, crateId: string, partId: string, dry: number)
	local grade = Parts.list[partId].grade
	if not Crates.deservesAlert(Crates.list[crateId], grade) then
		return
	end
	if Crates.goesToEveryServer(grade) then
		local ok = pcall(function()
			MessagingService:PublishAsync(
				TOPIC,
				{ name = owner.DisplayName, part = partId, crate = crateId, dry = dry }
			)
		end)
		-- This server hears it through the subscription too. If no server could be reached, it still shows here.
		if ok then
			return
		end
	end
	send(owner.DisplayName, partId, crateId, false, dry)
end

function Alerts.fused(owner: Player, partId: string)
	if Parts.list[partId].grade >= FUSED_FROM_GRADE then
		send(owner.DisplayName, partId, nil, false)
	end
end

-- Listens for Forbidden parts pulled on any server, this one included.
function Alerts.start()
	task.spawn(function()
		local ok, problem = pcall(function()
			MessagingService:SubscribeAsync(TOPIC, function(message)
				local data = message.Data
				if type(data) ~= "table" or type(data.name) ~= "string" then
					return
				end
				local part, crate = Parts.list[data.part], Crates.list[data.crate]
				if part and crate and Crates.goesToEveryServer(part.grade) then
					send(data.name, data.part, data.crate, true, if type(data.dry) == "number" then data.dry else nil)
				end
			end)
		end)
		if not ok then
			warn(`Rare drops from other servers won't arrive: {problem}`)
		end
	end)
end

return Alerts
