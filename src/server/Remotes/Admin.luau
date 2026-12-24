--!strict
-- The admin panel asks the server to do something. Only admins may, and every request is read with AdminActions.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local AdminActions = require(ReplicatedStorage.Shared.AdminActions)
local Admins = require(script.Parent.Parent.Admins)
local AdminTools = require(script.Parent.Parent.AdminTools)

local Admin = {}

-- Seconds between two requests from one admin. Pressing a button twice by accident does it once.
local SHORTEST_GAP = 0.25

local function run(player: Player, request: AdminActions.Request): AdminTools.Result
	if request.action == "give" then
		return AdminTools.give(request.target, request.kind, request.id, request.count)
	elseif request.action == "heal" then
		return AdminTools.heal(request.target)
	elseif request.action == "goto" then
		return AdminTools.meet(player, request.target, false)
	elseif request.action == "bring" then
		return AdminTools.meet(player, request.target, true)
	elseif request.action == "god" then
		return AdminTools.god(request.target, request.on)
	elseif request.action == "freeze" then
		return AdminTools.freeze(request.target, request.on)
	elseif request.action == "kick" then
		return AdminTools.kick(request.target, request.reason)
	elseif request.action == "ban" then
		return AdminTools.ban(player, request.target, request.days, request.reason)
	elseif request.action == "unban" then
		return AdminTools.unban(request.target)
	elseif request.action == "wipe" then
		return AdminTools.wipe(request.target)
	elseif request.action == "announce" then
		return AdminTools.announce(player, request.text, request.everywhere)
	elseif request.action == "match" then
		return AdminTools.match(request.step)
	elseif request.action == "move" then
		return AdminTools.move(player, request.step)
	elseif request.action == "bots" then
		return AdminTools.bots(request.squads)
	elseif request.action == "hide" then
		return AdminTools.hide(player, request.on)
	elseif request.action == "refill" then
		return AdminTools.refill(player)
	elseif request.action == "newPlayer" then
		return AdminTools.newPlayer(player)
	elseif request.action == "shutdown" then
		return AdminTools.shutdown()
	elseif request.action == "bans" then
		return AdminTools.bans()
	end
	return AdminTools.players()
end

function Admin.start()
	AdminTools.start()
	local remote = Instance.new("RemoteFunction")
	remote.Name = "Admin"
	remote.Parent = ReplicatedStorage
	local last: { [Player]: number } = {}
	local function join(player: Player)
		-- Only shows the button. The server checks again on every request.
		if Admins.mayUsePanel(player.UserId) then
			player:SetAttribute("Admin", true)
		end
	end
	Players.PlayerAdded:Connect(join)
	for _, player in Players:GetPlayers() do
		join(player)
	end
	Players.PlayerRemoving:Connect(function(player)
		last[player] = nil
	end)
	remote.OnServerInvoke = function(player: Player, raw: unknown): AdminTools.Result
		if not Admins.mayUsePanel(player.UserId) then
			return { ok = false, message = "Only admins can do that" }
		end
		local now = os.clock()
		if now - (last[player] or 0) < SHORTEST_GAP then
			return { ok = false, message = "Too fast, try again" }
		end
		last[player] = now
		local request = AdminActions.read(raw)
		if not request then
			return { ok = false, message = "The panel sent something the server doesn't understand" }
		end
		return run(player, request)
	end
end

return Admin
