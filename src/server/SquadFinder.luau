--!strict
-- Pilots who look for a squad in the hangar with the "Squad up" emote, and the pilots who walk up and team up with
-- them. Everyone sees it through the attributes on the player: "LookingForGroup", "SquadHave" and "SquadSize" for the
-- sign, and "LookingAbout" for the line under their name.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local GameConfig = require(ReplicatedStorage.Shared.GameConfig)
local UiText = require(ReplicatedStorage.Shared.UiText)
local Docks = require(script.Parent.Docks)
local Elevator = require(script.Parent.Elevator)
local PlayerData = require(script.Parent.PlayerData)
local SquadRides = require(script.Parent.SquadRides)
local Squads = require(script.Parent.Squads)

local SquadFinder = {}

local CHECK_EVERY = 0.25
-- A pilot who walks this far from where they started the emote stops looking, in studs.
local MOVED = 3
-- How far away the guest can stand, in studs. The wheel opens from much closer, so this leaves room for walking.
local REACH = 40
-- Seconds Roblox gets to move the two before they are told that it didn't work.
local TRAVEL_TIME = 15
-- Solo has no squads, so pilots who team up there go to this level.
local NEXT_LEVEL = "Duo"

-- Where each pilot who looks for a squad started to.
local looking: { [Player]: Vector3 } = {}
local rides: { SquadRides.Ride<Player> } = {}
local joined: RemoteEvent
local riding: RemoteEvent

local function isSolo(): boolean
	return Squads.size() == 1
end

-- Whether teaming up can lead anywhere on this server. In Studio the ride starts too, but can't arrive.
function SquadFinder.isOpen(): boolean
	return not isSolo() or GameConfig.Levels[NEXT_LEVEL].placeId ~= nil or RunService:IsStudio()
end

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
	player:SetAttribute("SquadHave", if isSolo() then 1 else Squads.chosen(player))
	player:SetAttribute("SquadSize", if isSolo() then GameConfig.Levels[NEXT_LEVEL].squadSize else Squads.size())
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
	if not SquadFinder.isOpen() then
		return false, `{NEXT_LEVEL} isn't open yet`
	elseif not place then
		return false, "Only on foot in the hangar"
	elseif SquadRides.of(rides, player) then
		return false, "You are about to ride"
	elseif not isSolo() and not Squads.hasRoom(player) then
		return false, "Your squad is full"
	end
	looking[player] = place
	publish(player)
	return true, nil
end

-- Brings two pilots together who both agreed: into one squad, or on the way to Duo from Solo, which has no squads.
function SquadFinder.team(host: Player, guest: Player): (boolean, string?)
	if isSolo() then
		if not SquadFinder.isOpen() then
			return false, `{NEXT_LEVEL} isn't open yet`
		elseif not placeOf(guest) then
			return false, "Only on foot in the hangar"
		elseif not placeOf(host) then
			return false, "They left the hangar"
		end
		local ride = SquadRides.start(rides, host, guest, workspace:GetServerTimeNow())
		if not ride then
			return false, "One of you is about to ride"
		end
		SquadFinder.stop(host)
		SquadFinder.stop(guest)
		riding:FireClient(host, { name = guest.DisplayName, ends = ride.ends })
		riding:FireClient(guest, { name = host.DisplayName, ends = ride.ends })
		return true, nil
	end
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

-- Calls off the ride of a pilot, who stays here. Without a ride it does nothing.
function SquadFinder.stay(player: Player)
	local ride = SquadRides.stop(rides, player)
	if ride then
		local other = if ride.host == player then ride.guest else ride.host
		riding:FireClient(player, nil, nil)
		riding:FireClient(other, nil, `{player.DisplayName} stayed in Solo`)
	end
end

local function send(ride: SquadRides.Ride<Player>)
	local level = GameConfig.Levels[NEXT_LEVEL]
	local pair = { ride.host, ride.guest }
	if Elevator.send(level.placeId or 0, level.squadSize, pair) then
		task.wait(TRAVEL_TIME)
	end
	for _, player in pair do
		if player.Parent then
			riding:FireClient(player, nil, `Couldn't reach {NEXT_LEVEL}. Try again`)
		end
	end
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
			if not place or (place - start).Magnitude > MOVED or not (isSolo() or Squads.hasRoom(player)) then
				SquadFinder.stop(player)
			else
				publish(player)
			end
		end)
	end
	for _, ride in table.clone(rides) do
		for _, player in { ride.host, ride.guest } do
			guard(player, function()
				if not placeOf(player) then
					SquadFinder.stay(player)
				end
			end)
		end
	end
	for _, ride in SquadRides.due(rides, workspace:GetServerTimeNow()) do
		task.spawn(send, ride)
	end
end

-- Call after Squads and Docks have started.
function SquadFinder.start()
	joined = Instance.new("RemoteEvent")
	joined.Name = "SquadJoined"
	joined.Parent = ReplicatedStorage
	riding = Instance.new("RemoteEvent")
	riding.Name = "SquadRide"
	riding.Parent = ReplicatedStorage
	-- The wheels show the emote and the squad invite in grey where they lead nowhere.
	ReplicatedStorage:SetAttribute("SquadUpOpen", SquadFinder.isOpen())
	Players.PlayerRemoving:Connect(function(player)
		looking[player] = nil
		SquadFinder.stay(player)
	end)
	task.spawn(function()
		while true do
			task.wait(CHECK_EVERY)
			check()
		end
	end)
end

return SquadFinder
