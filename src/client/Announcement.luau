--!strict
-- An admin's announcement: a thin strip near the top of everyone's screen, also in a match, with the word ANNOUNCEMENT
-- before the text. It has no sound, because Justin asked on 2026-12-25 for a banner only.
local GuiService = game:GetService("GuiService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local EdgeColumn = require(Shared:WaitForChild("EdgeColumn"))
local NoticeLayout = require(Shared:WaitForChild("NoticeLayout"))
local TextPx = require(Shared:WaitForChild("TextPx"))
local TopSlot = require(script.Parent:WaitForChild("TopSlot"))
local TopStrip = require(script.Parent:WaitForChild("TopStrip"))
local TvScale = require(script.Parent:WaitForChild("TvScale"))
local Ui = require(script.Parent:WaitForChild("ShopUi"))

local Announcement = {}

local SLIDE_TIME = 0.25
-- How often it looks again for what is in its way, in seconds.
local REPLACE_EVERY = 0.2

function Announcement.start(player: Player)
	local event = ReplicatedStorage:WaitForChild("AdminAnnounce", math.huge)
	if not event or not event:IsA("RemoteEvent") then
		return
	end
	local gui = Instance.new("ScreenGui")
	TvScale.fit(gui)
	gui.Name = "AdminAnnouncement"
	gui.DisplayOrder = 5
	gui.ResetOnSpawn = false
	-- The slot is where it belongs, and the panel slides into it.
	local slot = Instance.new("Frame")
	slot.BackgroundTransparency = 1
	slot.Visible = false
	slot.Parent = gui
	local panel = Ui.panel(slot)
	panel.Size = UDim2.fromScale(1, 1)
	local tag = Ui.label(panel, "ANNOUNCEMENT", nil, Ui.fonts.strong)
	tag.BackgroundTransparency = 0
	tag.BackgroundColor3 = Ui.colors.bone
	tag.TextColor3 = Ui.colors.ink
	tag.TextXAlignment = Enum.TextXAlignment.Center
	tag.TextWrapped = false
	Ui.corner(tag, 2)
	local label = Ui.label(panel, "", nil, Ui.fonts.strong)
	gui.Parent = player:WaitForChild("PlayerGui")

	local latest = 0
	local function place(text: string): NoticeLayout.BannerSlot
		local screen = TvScale.size(gui)
		local sizes = NoticeLayout.banner(screen.X, screen.Y)
		local at = NoticeLayout.placeBanner(
			screen.X,
			screen.Y,
			TopStrip.height(),
			EdgeColumn.topRight(screen.X, screen.Y),
			TopSlot.blockers(gui),
			text
		)
		slot.Position = UDim2.fromOffset(at.left, at.top)
		slot.Size = UDim2.fromOffset(at.width, at.height)
		local tagWide, tagTall = TextPx.boldCapitals(tag.Text, sizes.tag) + 16, TextPx.size(sizes.tag, false)
		tag.TextSize = tagTall
		tag.Size = UDim2.fromOffset(tagWide, tagTall)
		label.TextSize = TextPx.size(sizes.text, false)
		if at.isStacked then
			tag.Position = UDim2.fromOffset(12, 6)
			label.Position = UDim2.fromOffset(12, 10 + tagTall)
			label.Size = UDim2.new(1, -24, 1, -16 - tagTall)
		else
			tag.Position = UDim2.new(0, 12, 0.5, -math.floor(tagTall / 2))
			label.Position = UDim2.fromOffset(22 + tagWide, 0)
			label.Size = UDim2.new(1, -34 - tagWide, 1, 0)
		end
		TopSlot.banner = { left = at.left, right = at.left + at.width, top = at.top, bottom = at.top + at.height }
		return at
	end

	local function slide(to: UDim2)
		if GuiService.ReducedMotionEnabled then
			panel.Position = to
		else
			TweenService:Create(panel, TweenInfo.new(SLIDE_TIME, Enum.EasingStyle.Quad), { Position = to }):Play()
		end
	end

	event.OnClientEvent:Connect(function(from: unknown, text: unknown)
		if type(from) ~= "string" or type(text) ~= "string" then
			return
		end
		-- Plain text, so a message can't change how the banner looks.
		local said = `{from}: {text}`
		label.Text = said
		latest += 1
		local this = latest
		local at = place(said)
		local away = UDim2.fromOffset(0, -(at.top + TopStrip.height() + at.height))
		panel.Position = away
		slot.Visible = true
		slide(UDim2.new())
		local ends = os.clock() + NoticeLayout.readFor(said)
		while latest == this and os.clock() < ends do
			task.wait(REPLACE_EVERY)
			if latest == this then
				place(said)
			end
		end
		if latest ~= this then
			return
		end
		TopSlot.banner = nil
		slide(away)
		task.wait(SLIDE_TIME)
		if latest == this then
			slot.Visible = false
		end
	end)
end

return Announcement
