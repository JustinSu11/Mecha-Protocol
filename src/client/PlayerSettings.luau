--!strict
-- This player's settings on their device: what they are now, and applying them. The server keeps them in the save and
-- hands them back as attributes on the player. See Settings for the list.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local SoundService = game:GetService("SoundService")
local Settings = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("Settings"))

local PlayerSettings = {}

-- Longer than the server's shortest gap, so a change never gets lost by coming too soon after another.
local SEND_AFTER = 1
-- The SoundGroups that GameSounds and UiSounds make, and the setting for each.
local VOLUMES: { [string]: string } = { Game = "GameVolume", Screens = "MenuVolume" }

local values: Settings.Values = {}
-- The volume the game gave each group. The player's share multiplies it and never replaces it.
local usual: { [SoundGroup]: number } = {}
local sending = false

function PlayerSettings.get(id: string): number
	return Settings.get(values, id)
end

-- How fast the view turns, as a share of the usual speed.
function PlayerSettings.lookSpeed(): number
	return PlayerSettings.get("LookSpeed") / 100
end

function PlayerSettings.hasFewerFlashes(): boolean
	return PlayerSettings.get("FewerFlashes") == 1
end

-- How strong a flash of `strength` shows.
function PlayerSettings.flash(strength: number): number
	return Settings.flash(strength, PlayerSettings.hasFewerFlashes())
end

local function setVolume(group: Instance)
	local id = VOLUMES[group.Name]
	if id and group:IsA("SoundGroup") then
		usual[group] = usual[group] or group.Volume
		group.Volume = usual[group] * PlayerSettings.get(id) / 100
	end
end

local function apply()
	for _, child in SoundService:GetChildren() do
		setVolume(child)
	end
end

local function send()
	if sending then
		return
	end
	sending = true
	task.delay(SEND_AFTER, function()
		sending = false
		local ask = ReplicatedStorage:WaitForChild("SaveSettings") :: RemoteEvent
		ask:FireServer(values)
	end)
end

-- Changes one setting, at once on this device and soon in the save. A value out of range is ignored.
function PlayerSettings.set(id: string, value: number)
	local valid = Settings.read({ [id] = value })[id]
	if valid == nil then
		return
	end
	values[id] = valid
	apply()
	send()
end

-- Takes what the save has, once it has loaded. A change made before that stays.
local function restore(player: Player, id: string)
	local name = `Setting{id}`
	local function read(): boolean
		local value = Settings.read({ [id] = player:GetAttribute(name) })[id]
		if value == nil then
			return false
		end
		if values[id] == nil then
			values[id] = value
			apply()
		end
		return true
	end
	if not read() then
		local waiting: RBXScriptConnection
		waiting = player:GetAttributeChangedSignal(name):Connect(function()
			if read() then
				waiting:Disconnect()
			end
		end)
	end
end

function PlayerSettings.start()
	-- A group made later, with the first sound, gets the player's volume too.
	SoundService.ChildAdded:Connect(setVolume)
	apply()
	for _, setting in Settings.list do
		restore(Players.LocalPlayer, setting.id)
	end
end

return PlayerSettings
