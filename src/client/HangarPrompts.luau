--!strict
-- Shows the hangar's prompts, such as CLIMB IN, side by side at the bottom of the screen, as in the design's hangar
-- frames. Hides them where they are no use: another pilot's rig and build controls, which only their owner can
-- use, and every prompt behind an open window, menu or wheel, behind the match results or while the player watches a fight.
-- PlayerMenu looks after its own.
local CollectionService = game:GetService("CollectionService")
local Players = game:GetService("Players")
local ProximityPromptService = game:GetService("ProximityPromptService")
local UserInputService = game:GetService("UserInputService")
local AfterDeath = require(script.Parent:WaitForChild("AfterDeath"))
local Builder = require(script.Parent:WaitForChild("Builder"))
local FightButton = require(script.Parent:WaitForChild("FightButton"))
local HangarMenu = require(script.Parent:WaitForChild("HangarMenu"))
local MatchRewardPopup = require(script.Parent:WaitForChild("MatchRewardPopup"))
local PromptPanel = require(script.Parent:WaitForChild("PromptPanel"))
local ShopUi = require(script.Parent:WaitForChild("ShopUi"))
local Tablet = require(script.Parent:WaitForChild("Tablet"))
local TvScale = require(script.Parent:WaitForChild("TvScale"))
local Wheel = require(script.Parent:WaitForChild("Wheel"))

local HangarPrompts = {}

-- The room below the row, on a PC and on a phone held sideways. An upright phone, less wide than NARROW, has its
-- thumbstick and jump button there.
local BOTTOM, ABOVE_THUMBS, NARROW = ShopUi.pick(96, 54), 170, 600
local GAP = 8

-- How much of the screen's bottom the prompts take up now.
local taken = 0
function HangarPrompts.room(): number
	return taken
end

function HangarPrompts.start()
	local player = Players.LocalPlayer
	local gui = Instance.new("ScreenGui")
	TvScale.fit(gui)
	gui.Name = "HangarPrompts"
	gui.ResetOnSpawn = false
	local row = Instance.new("Frame")
	row.AnchorPoint = Vector2.new(0.5, 1)
	row.BackgroundTransparency = 1
	row.Size = UDim2.new(1, -2 * GAP, 0, 0)
	row.Parent = gui
	local layout = ShopUi.list(row, GAP, true)
	layout.HorizontalAlignment = Enum.HorizontalAlignment.Center
	layout.Wraps = true
	ShopUi.hug(row, layout, Enum.AutomaticSize.Y)
	gui.Parent = player:WaitForChild("PlayerGui")
	local panels: { [ProximityPrompt]: TextButton } = {}
	-- The prompts hidden behind a window, with the distance to give back. The server switches Enabled itself, so this
	-- uses the distance instead: nobody is within 0 studs.
	local hidden: { [ProximityPrompt]: number } = {}
	local shown: { [ProximityPrompt]: true } = {}

	local function isCovered(): boolean
		-- E switches to the next mech while watching.
		local isWatching = player:GetAttribute("Watching") ~= nil
		local hasWindow = HangarMenu.isOpen() or HangarMenu.showsResults() or Tablet.isOpen() or Wheel.isOpen()
		-- On a small phone held sideways the open menu reaches down to the row.
		local top = TvScale.size(gui).Y + row.Position.Y.Offset - PromptPanel.HEIGHT
		return isWatching or hasWindow or MatchRewardPopup.isOpen() or HangarMenu.foldEnds() > top
	end
	local function hide(prompt: ProximityPrompt)
		if not hidden[prompt] then
			hidden[prompt] = prompt.MaxActivationDistance
			prompt.MaxActivationDistance = 0
		end
	end

	local function drop(prompt: ProximityPrompt)
		local panel = panels[prompt]
		if panel then
			panel:Destroy()
			panels[prompt] = nil
		end
	end

	local function put(prompt: ProximityPrompt, input: Enum.ProximityPromptInputType): TextButton
		drop(prompt)
		local panel = PromptPanel.create(prompt, input)
		-- Getting into the mech comes first. A lift's floors go from its highest to its lowest one.
		panel.LayoutOrder = if prompt.Name == "PilotPrompt" then -1000 else math.round(prompt.UIOffset.Y)
		panel:AddTag(ShopUi.CONTROL)
		panel.Parent = row
		panels[prompt] = panel
		return panel
	end

	-- Roblox hides a prompt while its place is off the screen. On an upright phone, which only shows about 4 studs to
	-- each side of the pilot, BUILD went away right beside its console. This is the player's own one in that case.
	local function hiddenBuild(): ProximityPrompt?
		local character = player.Character
		local body = character and character.PrimaryPart
		local onTouch = UserInputService.PreferredInput == Enum.PreferredInput.Touch
		if not body or not onTouch or isCovered() or not ProximityPromptService.Enabled then
			return nil
		end
		for _, prompt in CollectionService:GetTagged("BuildPrompt") do
			local place = prompt.Parent
			if
				prompt:IsA("ProximityPrompt")
				and prompt.Enabled
				and not shown[prompt]
				and prompt:GetAttribute("Owner") == player.UserId
				and place
				and place:IsA("BasePart")
				and (place.Position - body.Position).Magnitude <= prompt.MaxActivationDistance
			then
				return prompt
			end
		end
		return nil
	end

	ProximityPromptService.PromptShown:Connect(function(prompt, input)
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
			return
		end
		put(prompt, input)
	end)
	ProximityPromptService.PromptHidden:Connect(function(prompt)
		shown[prompt] = nil
		drop(prompt)
	end)
	while true do
		local room = if TvScale.size(gui).X < NARROW then ABOVE_THUMBS else BOTTOM
		-- Above the FIGHT button, or above the card of a destroyed mech.
		local under = math.max(AfterDeath.room(), FightButton.room())
		local below = if under > 0 then math.max(room, under + GAP) else room
		row.Position = UDim2.new(0.5, 0, 1, -below)
		taken = if next(panels) then below + TvScale.size(row).Y else 0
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
		local build = hiddenBuild()
		for prompt in panels do
			if not shown[prompt] and prompt ~= build then
				drop(prompt)
			end
		end
		if build and not panels[build] then
			-- Roblox doesn't take a press for a prompt that it hides, so this opens the builder itself.
			put(build, Enum.ProximityPromptInputType.Touch).Activated:Connect(function()
				Builder.open()
			end)
		end
		-- Every frame, because what comes up below them must not cover them for even a moment.
		task.wait()
	end
end

return HangarPrompts
