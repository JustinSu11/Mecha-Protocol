--!strict
-- The FEEDBACK button in the hangar's menu. It opens Roblox's own form, one message per player and day. The answers are in
-- the Creator Dashboard under Audience > Feedback. Roblox itself tells a player who can't send one, such as the game's
-- owner. The form doesn't open in Studio.
local Players = game:GetService("Players")
local SocialService = game:GetService("SocialService")
local HangarMenu = require(script.Parent:WaitForChild("HangarMenu"))
local Track = require(script.Parent:WaitForChild("Track"))
local TvScale = require(script.Parent:WaitForChild("TvScale"))

local FeedbackButton = {}

local REFRESH_EVERY = 0.2
-- After the leaderboard and before ADMIN, which is the last.
local MENU_ORDER = 6

function FeedbackButton.start()
	local gui = Instance.new("ScreenGui")
	TvScale.fit(gui)
	gui.Name = "Feedback"
	-- In front of the menu's panel, like its other buttons.
	gui.DisplayOrder = 2
	gui.ResetOnSpawn = false
	local button = HangarMenu.edgeButton(gui, "FEEDBACK")
	local setWanted = HangarMenu.addEdge(button, MENU_ORDER)
	gui.Parent = Players.LocalPlayer:WaitForChild("PlayerGui")
	local isOpen = false
	button.Activated:Connect(function()
		if isOpen then
			return
		end
		isOpen = true
		Track.screen("Feedback")
		-- Waits until the player sends or closes the form.
		local worked, problem = pcall(function()
			SocialService:PromptFeedbackSubmissionAsync()
		end)
		isOpen = false
		if not worked then
			warn(`Roblox's feedback form didn't open: {problem}`)
		end
	end)
	while true do
		setWanted(HangarMenu.isOnFoot() and not HangarMenu.showsResults())
		task.wait(REFRESH_EVERY)
	end
end

return FeedbackButton
