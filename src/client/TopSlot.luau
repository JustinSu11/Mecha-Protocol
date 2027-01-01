--!strict
-- What stands at the top of the screen right now, so the card for a rare part and the announcement banner never cover
-- it. See NoticeLayout for where they go.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local EdgeColumn = require(Shared:WaitForChild("EdgeColumn"))
local NoticeLayout = require(Shared:WaitForChild("NoticeLayout"))
local HangarMenu = require(script.Parent:WaitForChild("HangarMenu"))
local TvScale = require(script.Parent:WaitForChild("TvScale"))

local TopSlot = {}

-- Pieces of other screens, by the screen they are on.
local PIECES: { [string]: { string } } = {
	MatchHud = {
		"MatchPlate",
		"SquadScores",
		"NextMatch",
		"LevelAndScrap",
		"PartGoal",
		"Tip",
		"StarterOffer",
		"Fight",
		"Skip",
	},
	WeaponBar = { "Kinds" },
	AbilityDials = { "Dials" },
	LeaveMech = { "Leave" },
}
-- How wide the invites in the top right corner are at most.
local INVITE_WIDTH = 300

-- The announcement while it is up. It has the top slot, so the card goes below it.
TopSlot.banner = nil :: NoticeLayout.Rect?
-- Whether a card for a rare part is up, or waits for its turn.
TopSlot.hasCard = false

-- A phone has no room for these and for the tip, the goal and the lines in the middle, so those make way for a moment.
function TopSlot.takesRoom(screen: Vector2): boolean
	return (TopSlot.banner ~= nil or TopSlot.hasCard) and EdgeColumn.isSmall(screen.X, screen.Y)
end

local function isShown(item: GuiObject): boolean
	local at: Instance? = item
	while at and at:IsA("GuiObject") do
		if not at.Visible then
			return false
		end
		at = at.Parent
	end
	return at == nil or not at:IsA("ScreenGui") or at.Enabled
end

-- Whether an invite shows in the top right corner.
function TopSlot.hasInvite(): boolean
	local screens = Players.LocalPlayer:FindFirstChildOfClass("PlayerGui")
	for _, name in { "ClanAlert", "SquadAlert" } do
		local bottom = screens
			and screens:FindFirstChild(name)
			and (screens:FindFirstChild(name) :: Instance):GetAttribute("Bottom")
		if type(bottom) == "number" and bottom > 0 then
			return true
		end
	end
	return false
end

-- Everything that is in the way, in the offsets of `over`.
function TopSlot.blockers(over: GuiBase2d): { NoticeLayout.Rect }
	local found: { NoticeLayout.Rect } = {}
	local screens = Players.LocalPlayer:FindFirstChildOfClass("PlayerGui")
	if not screens then
		return found
	end
	local function add(item: Instance)
		if item:IsA("GuiObject") and isShown(item) and item.AbsoluteSize.X > 0 and item.AbsoluteSize.Y > 0 then
			local at, size = TvScale.at(item.AbsolutePosition - over.AbsolutePosition), TvScale.size(item)
			table.insert(found, { left = at.X, top = at.Y, right = at.X + size.X, bottom = at.Y + size.Y })
		end
	end
	for name, pieces in PIECES do
		local screen = screens:FindFirstChild(name)
		for _, piece in pieces do
			local item = screen and screen:FindFirstChild(piece, true)
			if item then
				add(item)
			end
		end
	end
	local feed = screens:FindFirstChild("KillFeed")
	if feed then
		for _, line in feed:GetChildren() do
			add(line)
		end
	end
	-- The thumb buttons of a phone or tablet.
	local buttons = screens:FindFirstChild("PilotButtons")
	if buttons then
		for _, button in buttons:GetDescendants() do
			if button:IsA("ImageButton") then
				add(button)
			end
		end
	end
	-- The shop, the menu and the settings. A phone on its side has them at the top left.
	for _, button in HangarMenu.column() do
		add(button)
	end
	local screen = TvScale.size(over)
	for _, name in { "ClanAlert", "SquadAlert" } do
		local invite = screens:FindFirstChild(name)
		local bottom = invite and invite:GetAttribute("Bottom")
		if type(bottom) == "number" and bottom > 0 then
			table.insert(found, { left = screen.X - INVITE_WIDTH, right = screen.X, top = 0, bottom = bottom })
		end
	end
	-- An upright phone has the menu's buttons at the top too.
	if screen.X < screen.Y then
		local ends = math.max(EdgeColumn.rowEnds(screen.X, screen.Y), HangarMenu.foldEnds())
		if ends > 0 then
			table.insert(found, { left = 0, right = screen.X, top = 0, bottom = ends })
		end
	end
	return found
end

return TopSlot
