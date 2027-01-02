--!strict
-- The INVITE button of the hangar. It opens Roblox's own list of friends to invite.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local SocialService = game:GetService("SocialService")
local UserInputService = game:GetService("UserInputService")
local FriendBonus = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("FriendBonus"))
local HangarMenu = require(script.Parent:WaitForChild("HangarMenu"))
local ShopUi = require(script.Parent:WaitForChild("ShopUi"))
local Track = require(script.Parent:WaitForChild("Track"))

local InviteButton = {}

local REFRESH_EVERY = 0.2

local isOpen = false

-- Whether Roblox's window to invite friends is open.
function InviteButton.isOpen(): boolean
	return isOpen
end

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
	-- True on every level: in Solo a friend is a rival, and in Teams they fight on one side.
	options.PromptMessage =
		`Each friend here adds {FriendBonus.PER_FRIEND}% match Scrap for you both, up to {FriendBonus.MOST}%`
	-- The server reads this when the friend arrives, and puts them in this player's squad.
	options.LaunchData = tostring(player.UserId)
	menu.toggle.Activated:Connect(function()
		-- This button never calls menu.show, which is where the other windows report themselves. Count the visit even if
		-- the player closes Roblox's window without inviting anyone.
		Track.screen("Invite")
		isOpen = pcall(function()
			SocialService:PromptGameInvite(player, options)
		end)
	end)
	SocialService.GameInvitePromptClosed:Connect(function()
		isOpen = false
	end)
	-- A click that reaches the game means that the window is gone, also if Roblox didn't say so. Else the mouse would never
	-- steer again.
	UserInputService.InputBegan:Connect(function(input, onScreen)
		if input.UserInputType == Enum.UserInputType.MouseButton1 and not onScreen then
			isOpen = false
		end
	end)
	while true do
		menu.update(true, true)
		-- What friends here add now, or in grey what the first one would.
		local friends = player:GetAttribute(FriendBonus.ATTRIBUTE)
		local count = if type(friends) == "number" then friends else 0
		local color = if count > 0 then ShopUi.colors.scrap else ShopUi.colors.dim
		HangarMenu.note(menu.toggle, `+{FriendBonus.percent(math.max(count, 1))}%`, color)
		task.wait(REFRESH_EVERY)
	end
end

return InviteButton
