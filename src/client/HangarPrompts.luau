--!strict
-- Hides the hangar's prompts where they are no use: another pilot's rig and build controls, which only their owner can
-- use, and every prompt behind an open window or wheel or while the player watches a fight. PlayerMenu looks after its
-- own.
local Players = game:GetService("Players")
local ProximityPromptService = game:GetService("ProximityPromptService")
local HangarMenu = require(script.Parent:WaitForChild("HangarMenu"))
local Tablet = require(script.Parent:WaitForChild("Tablet"))
local Wheel = require(script.Parent:WaitForChild("Wheel"))

local HangarPrompts = {}

local REFRESH_EVERY = 0.1

function HangarPrompts.start()
	local player = Players.LocalPlayer
	-- The prompts hidden behind a window, with the distance to give back. The server switches Enabled itself, so this
	-- uses the distance instead: nobody is within 0 studs.
	local hidden: { [ProximityPrompt]: number } = {}
	local shown: { [ProximityPrompt]: true } = {}

	local function isCovered(): boolean
		-- E switches to the next mech while watching.
		local isWatching = player:GetAttribute("Watching") ~= nil
		return isWatching or HangarMenu.isOpen() or Tablet.isOpen() or Wheel.isOpen()
	end
	local function hide(prompt: ProximityPrompt)
		if not hidden[prompt] then
			hidden[prompt] = prompt.MaxActivationDistance
			prompt.MaxActivationDistance = 0
		end
	end

	ProximityPromptService.PromptShown:Connect(function(prompt)
		if prompt.Name == "Interact" then
			return
		end
		local owner = prompt:GetAttribute("Owner")
		if owner ~= nil and owner ~= player.UserId then
			prompt.MaxActivationDistance = 0
			return
		end
		shown[prompt] = true
		if isCovered() then
			hide(prompt)
		end
	end)
	ProximityPromptService.PromptHidden:Connect(function(prompt)
		shown[prompt] = nil
	end)
	while true do
		if isCovered() then
			for prompt in shown do
				hide(prompt)
			end
		elseif next(hidden) then
			for prompt, distance in hidden do
				prompt.MaxActivationDistance = distance
			end
			table.clear(hidden)
		end
		task.wait(REFRESH_EVERY)
	end
end

return HangarPrompts
