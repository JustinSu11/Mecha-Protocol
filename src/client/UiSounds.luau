--!strict
-- Plays the sounds of the screens, one at a time. Every button gets its hover and press by itself. Windows call `play`
-- when they open and close, and a screen plays "Success" or "Failure" only after the server answered.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local SoundService = game:GetService("SoundService")
local UserInputService = game:GetService("UserInputService")
local UiSound = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("UiSound"))

local UiSounds = {}

-- The tag of a button that can be pressed although it doesn't light up by itself. The others without
-- AutoButtonColor are plain rows or cover the screen, and stay silent.
UiSounds.PRESSABLE = "Pressable"
-- Sounds heard all the time vary this much in pitch, so they don't tire the ear.
local VARY = 0.04

local asked: { [UiSound.Name]: boolean } = {}
local waiting = false
local made: { [UiSound.Name]: Sound } = {}
local playing: UiSound.Name? = nil
local startedAt = 0
local random = Random.new()

-- The player's volume in Roblox's own menu covers these. The group is for a slider of our own.
local function group(): SoundGroup
	local found = SoundService:FindFirstChild("Screens")
	if found and found:IsA("SoundGroup") then
		return found
	end
	local new = Instance.new("SoundGroup")
	new.Name = "Screens"
	new.Parent = SoundService
	return new
end

local function soundOf(name: UiSound.Name): Sound?
	local entry = UiSound.list[name]
	if entry.asset == 0 then
		return nil
	end
	local found = made[name]
	if found then
		return found
	end
	local sound = Instance.new("Sound")
	sound.Name = `Ui{name}`
	sound.SoundId = `rbxassetid://{entry.asset}`
	sound.Volume = entry.volume
	sound.SoundGroup = group()
	sound.Parent = SoundService
	made[name] = sound
	return sound
end

local function flush()
	waiting = false
	local name = UiSound.pick(asked, playing, os.clock() - startedAt)
	table.clear(asked)
	local sound = name and soundOf(name)
	if not name or not sound then
		return
	end
	local last = playing and made[playing]
	if last then
		last:Stop()
	end
	playing, startedAt = name, os.clock()
	sound.PlaybackSpeed = if name == "Hover" or name == "Press" then 1 + random:NextNumber(-VARY, VARY) else 1
	sound:Play()
end

-- Asks for a sound. Everything asked in one frame becomes one sound.
function UiSounds.play(name: UiSound.Name)
	asked[name] = true
	if not waiting then
		waiting = true
		RunService.Heartbeat:Once(flush)
	end
end

-- What the server said. Call it only with its answer, never when the button is pressed.
function UiSounds.result(worked: boolean)
	UiSounds.play(if worked then "Success" else "Failure")
end

-- Whether pressing it does something.
function UiSounds.isPressable(button: GuiButton): boolean
	return button.Active and (button.AutoButtonColor or button:HasTag(UiSounds.PRESSABLE))
end

function UiSounds.start()
	-- Loads the files before the first press.
	for name in UiSound.list do
		soundOf(name)
	end
	local pointer = Vector2.new(-1, -1)
	local function watch(item: Instance)
		-- Roblox's own thumbstick and jump button have no sound.
		if not item:IsA("GuiButton") or item:FindFirstAncestor("TouchGui") then
			return
		end
		item.MouseEnter:Connect(function()
			-- A list that scrolls or a window that opens under a resting pointer isn't a hover, and neither is a tap.
			local at = UserInputService:GetMouseLocation()
			local isTouch = UserInputService:GetLastInputType() == Enum.UserInputType.Touch
			if at ~= pointer and not isTouch and UiSounds.isPressable(item) then
				UiSounds.play("Hover")
			end
			pointer = at
		end)
		item.SelectionGained:Connect(function()
			if UiSounds.isPressable(item) then
				UiSounds.play("Hover")
			end
		end)
		item.Activated:Connect(function()
			if UiSounds.isPressable(item) then
				UiSounds.play("Press")
			end
		end)
	end
	local screens = Players.LocalPlayer:WaitForChild("PlayerGui")
	screens.DescendantAdded:Connect(watch)
	for _, item in screens:GetDescendants() do
		watch(item)
	end
end

return UiSounds
