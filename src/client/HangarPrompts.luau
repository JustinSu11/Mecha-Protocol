--!strict
-- Shows the hangar's prompts, such as CLIMB IN, side by side at the bottom of the screen, as in the design's hangar
-- frames. Hides them where they are no use: another pilot's rig and build controls, which only their owner can
-- use, and every prompt behind an open window or wheel, behind the match results or while the player watches a fight.
-- PlayerMenu looks after its own.
local Players = game:GetService("Players")
local ProximityPromptService = game:GetService("ProximityPromptService")
local AfterDeath = require(script.Parent:WaitForChild("AfterDeath"))
local FightButton = require(script.Parent:WaitForChild("FightButton"))
local HangarMenu = require(script.Parent:WaitForChild("HangarMenu"))
local PromptPanel = require(script.Parent:WaitForChild("PromptPanel"))
local ShopUi = require(script.Parent:WaitForChild("ShopUi"))
local Tablet = require(script.Parent:WaitForChild("Tablet"))
local TvScale = require(script.Parent:WaitForChild("TvScale"))
local Wheel = require(script.Parent:WaitForChild("Wheel"))

local HangarPrompts = {}

local REFRESH_EVERY = 0.1
-- The room below the row, on a PC and on a phone held sideways. An upright phone, less wide than NARROW, has its
-- thumbstick and jump button there.
local BOTTOM, ABOVE_THUMBS, NARROW = ShopUi.pick(96, 54), 170, 600
local GAP = 8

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
		return isWatching or HangarMenu.isOpen() or HangarMenu.showsResults() or Tablet.isOpen() or Wheel.isOpen()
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
		drop(prompt)
		local panel = PromptPanel.create(prompt, input)
		-- Getting into the mech comes first. A lift's floors go from its highest to its lowest one.
		panel.LayoutOrder = if prompt.Name == "PilotPrompt" then -1000 else math.round(prompt.UIOffset.Y)
		panel:AddTag(ShopUi.CONTROL)
		panel.Parent = row
		panels[prompt] = panel
	end)
	ProximityPromptService.PromptHidden:Connect(function(prompt)
		shown[prompt] = nil
		drop(prompt)
	end)
	while true do
		local room = if TvScale.size(gui).X < NARROW then ABOVE_THUMBS else BOTTOM
		-- Above the FIGHT button, or above the card of a destroyed mech.
		local below = math.max(AfterDeath.room(), FightButton.room())
		row.Position = UDim2.new(0.5, 0, 1, -(if below > 0 then math.max(room, below + GAP) else room))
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
