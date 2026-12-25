--!strict
-- The card for a rare part that someone pulled or fused: the grade, the part and who got it, in a border of the grade's
-- color with a light running around it. The higher the grade, the louder. It has no sound and takes no clicks. Justin
-- asked for this on 2026-12-25.
local GuiService = game:GetService("GuiService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local Grades = require(Shared:WaitForChild("Grades"))
local NoticeLayout = require(Shared:WaitForChild("NoticeLayout"))
local Parts = require(Shared:WaitForChild("Parts"))
local TextPx = require(Shared:WaitForChild("TextPx"))
local PartPreview = require(script.Parent:WaitForChild("PartPreview"))
local Ui = require(script.Parent:WaitForChild("ShopUi"))

local RareCard = {}

local SLIDE_TIME = 0.25
-- By step: how thick the border is, and how many seconds its light takes to go around once. Slow, so nothing flashes.
local BORDER, AROUND = { 4, 5, 6 }, { 4, 3.2, 2.8 }
-- How white the light is at each step, and how far the highest step glows.
local LIGHT, GLOW = { 0.55, 0.75, 0.9 }, 18
-- How long the highest step's shine takes to cross the card.
local SHINE_TIME = 2.8

export type Card = {
	frame: Frame,
	-- Puts it in the first free place. Returns that place, or nothing while there is none, and hides it then.
	place: (
		screen: Vector2,
		strip: number,
		start: number,
		blockers: { NoticeLayout.Rect }
	) -> NoticeLayout.Rect?,
	leave: () -> (),
	destroy: () -> (),
}

local function loop(item: Instance, seconds: number, style: Enum.EasingStyle, goal: { [string]: any })
	TweenService:Create(item, TweenInfo.new(seconds, style, Enum.EasingDirection.InOut, -1), goal):Play()
end

function RareCard.create(parent: Instance, partId: string, who: string, facts: string): Card
	local part = Parts.list[partId]
	local step = NoticeLayout.step(part.grade)
	local color = Ui.gradeColor(part.grade)
	local isStill = GuiService.ReducedMotionEnabled

	local frame = Instance.new("Frame")
	frame.Name = "RareCard"
	frame.BackgroundTransparency = 1
	frame.Active = false
	frame.Visible = false
	frame.Parent = parent
	local panel = Ui.panel(frame)
	panel.Size = UDim2.fromScale(1, 1)
	panel.Active = false

	local edge = assert(panel:FindFirstChildOfClass("UIStroke"))
	edge.Thickness = BORDER[step]
	edge.Color = Color3.new(1, 1, 1)
	local light = Instance.new("UIGradient")
	local white = color:Lerp(Color3.new(1, 1, 1), LIGHT[step])
	light.Color = ColorSequence.new({
		ColorSequenceKeypoint.new(0, color),
		ColorSequenceKeypoint.new(0.35, color),
		ColorSequenceKeypoint.new(0.5, white),
		ColorSequenceKeypoint.new(0.65, color),
		ColorSequenceKeypoint.new(1, color),
	})
	light.Parent = edge
	if not isStill then
		loop(light, AROUND[step], Enum.EasingStyle.Linear, { Rotation = 360 })
	end
	if step == 3 then
		Ui.glow(panel, color, GLOW, false, 0.25)
	end

	local art = Instance.new("Frame")
	art.BackgroundColor3 = color:Lerp(Ui.colors.steel, 0.65)
	art.BorderSizePixel = 0
	art.Parent = panel
	local view = Ui.view(art)
	view.BackgroundTransparency = 1
	view.Size = UDim2.fromScale(1, 1)
	PartPreview.part(view, partId)

	local head = Ui.label(panel, "", nil, Ui.fonts.title)
	head.RichText = true
	head.TextWrapped = false
	local detail = Ui.label(panel, "", nil, Ui.fonts.body)
	detail.RichText = true
	detail.TextColor3 = Ui.colors.bone
	detail.TextYAlignment = Enum.TextYAlignment.Top

	-- The highest grade has a band of light that crosses the whole card as well.
	if step == 3 then
		local band = Instance.new("Frame")
		band.Name = "Shine"
		band.Size = UDim2.fromScale(1, 1)
		band.BackgroundColor3 = white
		band.BorderSizePixel = 0
		band.ZIndex = 3
		local shine = Instance.new("UIGradient")
		shine.Rotation = 20
		shine.Transparency = NumberSequence.new({
			NumberSequenceKeypoint.new(0, 1),
			NumberSequenceKeypoint.new(0.4, 1),
			NumberSequenceKeypoint.new(0.5, 0.82),
			NumberSequenceKeypoint.new(0.6, 1),
			NumberSequenceKeypoint.new(1, 1),
		})
		shine.Offset = Vector2.new(-1, 0)
		shine.Parent = band
		band.Parent = panel
		if not isStill then
			loop(shine, SHINE_TIME, Enum.EasingStyle.Sine, { Offset = Vector2.new(1, 0) })
		end
	end

	local isIn, away = false, UDim2.new()
	return {
		frame = frame,
		place = function(screen: Vector2, strip: number, start: number, blockers: { NoticeLayout.Rect })
			local sizes = NoticeLayout.card(screen.X, screen.Y)
			-- The border stands outside of the card, so it starts that much lower.
			local slot = NoticeLayout.placeCard(screen.X, screen.Y, strip, start + BORDER[step], blockers, who, facts)
			frame.Visible = slot.fits
			if not slot.fits then
				return nil
			end
			frame.Position = UDim2.fromOffset(slot.left, slot.top)
			frame.Size = UDim2.fromOffset(slot.width, slot.height)
			local side, pad = 2 * sizes.pad + TextPx.size(sizes.big, false) + TextPx.size(sizes.small, false), sizes.pad
			art.Size = UDim2.new(0, side, 1, 0)
			local left = side + pad + 6
			local first = TextPx.size(sizes.big, false)
			head.TextSize = first
			head.Position = UDim2.fromOffset(left, pad)
			head.Size = UDim2.new(1, -left - pad, 0, first)
			head.Text = `<font color="#{Ui.gradeText(part.grade):ToHex()}">{string.upper(Grades.shown[part.grade])}</font>  `
				.. `<font size="{TextPx.size(sizes.name, false)}">{part.name}</font>`
			detail.TextSize = TextPx.size(sizes.small, false)
			detail.Position = UDim2.fromOffset(left, pad + first)
			detail.Size = UDim2.new(1, -left - pad, 1, -first - pad)
			detail.Text = slot.detail
			away = UDim2.fromOffset(0, -(slot.top + strip + slot.height + BORDER[step] + GLOW))
			if not isIn then
				isIn = true
				if not isStill then
					panel.Position = away
					TweenService
						:Create(panel, TweenInfo.new(SLIDE_TIME, Enum.EasingStyle.Quad), { Position = UDim2.new() })
						:Play()
				end
			end
			return {
				left = slot.left - BORDER[step],
				right = slot.left + slot.width + BORDER[step],
				top = slot.top - BORDER[step],
				bottom = slot.top + slot.height + BORDER[step],
			}
		end,
		leave = function()
			if isStill or not frame.Visible then
				frame:Destroy()
				return
			end
			TweenService:Create(panel, TweenInfo.new(SLIDE_TIME, Enum.EasingStyle.Quad), { Position = away }):Play()
			task.delay(SLIDE_TIME, function()
				frame:Destroy()
			end)
		end,
		destroy = function()
			frame:Destroy()
		end,
	}
end

return RareCard
