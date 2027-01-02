--!strict
-- Pilots who look for a squad in the hangar with the "Squad up" emote, and the pilots who walk up and team up with
-- them. Everyone sees it through the attributes on the player: "LookingForGroup", "SquadHave" and "SquadSize" for the
-- sign, and "LookingAbout" for the line under their name.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local UiText = require(ReplicatedStorage.Shared.UiText)
local Docks = require(script.Parent.Docks)
local PlayerData = require(script.Parent.PlayerData)
local Squads = require(script.Parent.Squads)

local SquadFinder = {}

local CHECK_EVERY = 0.25
-- A pilot who walks this far from where they started the emote stops looking, in studs.
local MOVED = 3
-- How far away the guest can stand, in studs. The wheel opens from much closer, so this leaves room for walking.
local REACH = 40

-- Where each pilot who looks for a squad started to.
local looking: { [Player]: Vector3 } = {}
local joined: RemoteEvent

-- Where a pilot stands, if they are alive, on foot and in the hangar.
local function placeOf(player: Player): Vector3?
	local character = player.Character
	local root = character and character:FindFirstChild("HumanoidRootPart")
	local humanoid = character and character:FindFirstChildOfClass("Humanoid")
	if not root or not root:IsA("BasePart") or not humanoid or humanoid.Health <= 0 or not Docks.isDocked(player) then
		return nil
	end
	return root.Position
end

-- "Level 17 · 3,340 Power", so a guest knows who they team up with.
local function about(player: Player): string?
	local save = PlayerData.get(player)
	local mechs = workspace:FindFirstChild("Mechs")
	local mech = mechs and mechs:FindFirstChild(tostring(player.UserId))
	local power = mech and mech:GetAttribute("Power")
	local words: { string } = {}
	if save then
		table.insert(words, `Level {save.level}`)
	end
	if type(power) == "number" then
		table.insert(words, `{UiText.number(power)} Power`)
	end
	return if #words > 0 then table.concat(words, " · ") else nil
end

local function publish(player: Player)
	player:SetAttribute("SquadHave", Squads.chosen(player))
	player:SetAttribute("SquadSize", Squads.size())
	player:SetAttribute("LookingAbout", about(player))
	player:SetAttribute("LookingForGroup", true)
end

function SquadFinder.stop(player: Player)
	looking[player] = nil
	for _, name in { "LookingForGroup", "SquadHave", "SquadSize", "LookingAbout" } do
		player:SetAttribute(name, nil)
	end
end

-- Puts up the sign. Returns whether it worked, and what to tell the player if it didn't.
function SquadFinder.look(player: Player): (boolean, string?)
	local place = placeOf(player)
	if not place then
		return false, "Only on foot in the hangar"
	elseif not Squads.hasRoom(player) then
		return false, "Your squad is full"
	end
	looking[player] = place
	publish(player)
	return true, nil
end

-- Brings two pilots together who both agreed.
function SquadFinder.team(host: Player, guest: Player): (boolean, string?)
	local worked, problem = Squads.team(host, guest)
	if worked then
		SquadFinder.stop(guest)
		joined:FireClient(guest, host.DisplayName, false)
		joined:FireClient(host, guest.DisplayName, true)
	end
	return worked, problem
end

-- The guest walks up to a pilot with the sign and joins them. Putting up the sign was the host's yes.
function SquadFinder.join(guest: Player, host: Player): (boolean, string?)
	local mine, theirs = placeOf(guest), placeOf(host)
	if not looking[host] or not theirs then
		return false, "They stopped looking"
	elseif not mine or (mine - theirs).Magnitude > REACH then
		return false, "They are too far away"
	end
	return SquadFinder.team(host, guest)
end

local function check()
	-- An error for one player is logged, or squad finding would stop for everybody.
	local function guard(player: Player, run: () -> ())
		xpcall(run, function(problem)
			warn(`Squad finding for {player.UserId} failed: {debug.traceback(tostring(problem))}`)
		end)
	end
	for player, start in looking do
		guard(player, function()
			local place = placeOf(player)
			if not place or (place - start).Magnitude > MOVED or not Squads.hasRoom(player) then
				SquadFinder.stop(player)
			else
				publish(player)
			end
		end)
	end
end

-- Call after Squads and Docks have started.
function SquadFinder.start()
	joined = Instance.new("RemoteEvent")
	joined.Name = "SquadJoined"
	joined.Parent = ReplicatedStorage
	Players.PlayerRemoving:Connect(function(player)
		looking[player] = nil
	end)
	task.spawn(function()
		while true do
			task.wait(CHECK_EVERY)
			check()
		end
	end)
end

return SquadFinder
