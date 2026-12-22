--!strict
-- The INVITE button of the hangar. It opens Roblox's own list of friends to invite.
local Players = game:GetService("Players")
local SocialService = game:GetService("SocialService")
local HangarMenu = require(script.Parent:WaitForChild("HangarMenu"))
local Track = require(script.Parent:WaitForChild("Track"))

local InviteButton = {}

local REFRESH_EVERY = 0.2

function InviteButton.start()
	local player = Players.LocalPlayer
	-- Roblox doesn't let every player or device send invites.
	local asked, canInvite = pcall(function()
		return SocialService:CanSendGameInviteAsync(player)
	end)
	if not asked or not canInvite then
		return
	end
	-- Only the button is used. Roblox shows the window.
	local menu = HangarMenu.create("Invite", 2)
	local options = Instance.new("ExperienceInviteOptions")
	-- True on every level: in Solo a friend is a rival, and only Duo and Trio have squads.
	options.PromptMessage = "Invite friends to build and fight mechs"
	-- The server reads this when the friend arrives, and puts them in this player's squad.
	options.LaunchData = tostring(player.UserId)
	menu.toggle.Activated:Connect(function()
		-- This button never calls menu.show, which is where the other windows report themselves. Count the visit even if
		-- the player closes Roblox's window without inviting anyone.
		Track.screen("Invite")
		pcall(function()
			SocialService:PromptGameInvite(player, options)
		end)
	end)
	while true do
		menu.update(true, true)
		task.wait(REFRESH_EVERY)
	end
end

return InviteButton
