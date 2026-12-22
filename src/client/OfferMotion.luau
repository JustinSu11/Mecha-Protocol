--!strict
-- The motion of everything the shop sells. Justin asked for it on 2026-12-22, after the starter pack's. On each screen
-- one thing keeps moving, and the rest lands once and then takes short turns, as in Brawl Stars' pass offer. The timing
-- is in MotionSteps, and every screen uses the same few durations from here.
local GuiService = game:GetService("GuiService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")
local MotionSteps = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("MotionSteps"))

local OfferMotion = {}

export type Show = {
	-- Names the page that shows now, or nothing. Another name starts the opening again.
	page: () -> string?,
	-- Whether the player can see it. Time stands still while they can't, so a row further down opens when they get there.
	isSeen: (() -> boolean)?,
	-- Hides what the opening is about to bring in.
	ready: () -> (),
	-- Runs on every frame, with the seconds since the page opened.
	move: ((time: number) -> ())?,
}

-- When a page opens: seconds until the first thing lands, between two of them, and until the price.
OfferMotion.FIRST, OfferMotion.BETWEEN, OfferMotion.PRICE_AT = 0.2, 0.18, 1
-- How far a price or a name grows for a beat.
OfferMotion.BEAT = 1.07
-- Something needs to show at least this share of itself to count as seen.
local SEEN = 0.4
local POP = TweenInfo.new(0.3, Enum.EasingStyle.Back, Enum.EasingDirection.Out)
local RISE = TweenInfo.new(0.3, Enum.EasingStyle.Quad, Enum.EasingDirection.Out)
local DROP = TweenInfo.new(0.3, Enum.EasingStyle.Quad, Enum.EasingDirection.In)
local FADE = TweenInfo.new(0.3, Enum.EasingStyle.Linear)
local LIGHT = TweenInfo.new(0.15, Enum.EasingStyle.Linear, Enum.EasingDirection.Out, 0, false, 0.15)
local THERE_AND_BACK = TweenInfo.new(0.16, Enum.EasingStyle.Sine, Enum.EasingDirection.Out, 0, true)
local TWICE = TweenInfo.new(0.16, Enum.EasingStyle.Sine, Enum.EasingDirection.Out, 1, true)
local SHINE = TweenInfo.new(0.64, Enum.EasingStyle.Linear)
local RATTLE = TweenInfo.new(0.64, Enum.EasingStyle.Elastic, Enum.EasingDirection.Out)
-- A stamp comes down from this size, or a small one if it lands beside words that have to stay readable, and a rattle
-- starts at this angle.
local STAMP_FROM, SMALL_STAMP_FROM, RATTLE_FROM = 2.4, 1.3, 7
-- A glow is this many discs on top of each other, so it is brightest in its middle.
local GLOW_COLOR, GLOW_FADE, GLOW_RINGS = Color3.fromHex("#fff0a8"), 0.72, 5
-- The hero of a screen swings this far to both sides of `SWING_MIDDLE`, in this many seconds for there and back.
local SWING_MIDDLE, SWING, SWING_TIME = math.rad(141), math.rad(28), 6

-- Plays `plan` for as long as `owner` exists. Players who asked for less movement see everything in place at once.
function OfferMotion.play(owner: GuiObject, plan: MotionSteps.Plan, show: Show)
	if GuiService.ReducedMotionEnabled then
		return
	end
	local time = 0
	local current: string? = nil
	local connection = RunService.PreRender:Connect(function(step)
		local page = show.page()
		if page ~= current then
			current = page
			time = 0
			if page then
				show.ready()
			end
		end
		if not page or (show.isSeen and not show.isSeen()) then
			return
		end
		local before = time
		time += step
		for _, due in MotionSteps.due(plan, before, time) do
			due.run()
		end
		if show.move then
			show.move(time)
		end
	end)
	owner.Destroying:Once(function()
		connection:Disconnect()
	end)
end

-- Whether enough of a row shows in the list that scrolls it.
function OfferMotion.isIn(row: GuiObject, list: ScrollingFrame): boolean
	local top, windowTop = row.AbsolutePosition.Y, list.AbsolutePosition.Y
	return MotionSteps.seen(top, row.AbsoluteSize.Y, windowTop, list.AbsoluteWindowSize.Y) >= SEEN
end

-- Where the hero of a screen is turned to, in radians.
function OfferMotion.swing(time: number): number
	return SWING_MIDDLE + SWING * math.sin(time / SWING_TIME * math.pi * 2)
end

function OfferMotion.scale(item: GuiObject): UIScale
	local scale = Instance.new("UIScale")
	scale.Parent = item
	return scale
end

function OfferMotion.pop(scale: UIScale)
	scale.Scale = 0
	TweenService:Create(scale, POP, { Scale = 1 }):Play()
end

-- The same for something as wide as its card. It never gets larger than its place, so it can't touch the next card.
function OfferMotion.rise(scale: UIScale)
	scale.Scale = 0
	TweenService:Create(scale, RISE, { Scale = 1 }):Play()
end

-- Comes down onto the card like a rubber stamp.
function OfferMotion.stamp(scale: UIScale, isSmall: boolean?)
	scale.Scale = if isSmall then SMALL_STAMP_FROM else STAMP_FROM
	TweenService:Create(scale, DROP, { Scale = 1 }):Play()
end

function OfferMotion.beat(scale: UIScale, size: number?)
	TweenService:Create(scale, THERE_AND_BACK, { Scale = size or OfferMotion.BEAT }):Play()
end

function OfferMotion.beatTwice(scale: UIScale, size: number)
	TweenService:Create(scale, TWICE, { Scale = size }):Play()
end

-- Shows for a moment and goes again.
function OfferMotion.blink(scale: UIScale)
	scale.Scale = 0
	TweenService:Create(scale, THERE_AND_BACK, { Scale = 1 }):Play()
end

-- `home` is where the item belongs, so a hop that starts early can't leave it higher.
function OfferMotion.hop(item: GuiObject, home: UDim2, up: UDim2)
	item.Position = home
	TweenService:Create(item, THERE_AND_BACK, { Position = home - up }):Play()
end

function OfferMotion.slide(item: GuiObject, from: UDim2, home: UDim2)
	item.Position = from
	TweenService:Create(item, POP, { Position = home }):Play()
end

-- Falls into its place and lands hard.
function OfferMotion.drop(item: GuiObject, from: UDim2, home: UDim2)
	item.Position = from
	TweenService:Create(item, DROP, { Position = home }):Play()
end

function OfferMotion.rattle(item: GuiObject)
	item.Rotation = RATTLE_FROM
	TweenService:Create(item, RATTLE, { Rotation = 0 }):Play()
end

-- A 3D picture starts as a black shape and then gets its colors.
function OfferMotion.light(view: ViewportFrame)
	view.ImageColor3 = Color3.new()
	TweenService:Create(view, LIGHT, { ImageColor3 = Color3.new(1, 1, 1) }):Play()
end

-- The pictures of a page light up from dark shapes, one after the other. Then they are still.
function OfferMotion.lightUp(owner: GuiObject, views: { ViewportFrame }, page: () -> string?)
	local opening: { MotionSteps.Step } = {}
	for order, view in views do
		table.insert(opening, {
			at = OfferMotion.FIRST + (order - 1) * OfferMotion.BETWEEN,
			run = function()
				OfferMotion.light(view)
			end,
		})
	end
	OfferMotion.play(owner, { opening = opening, wave = {} }, {
		page = page,
		ready = function()
			for _, view in views do
				view.ImageColor3 = Color3.new()
			end
		end,
	})
end

-- Brings something from nothing to its size in the moment the picture lights up.
function OfferMotion.burst(scale: UIScale)
	scale.Scale = 0
	TweenService:Create(scale, LIGHT, { Scale = 1 }):Play()
end

-- A frame of light over something. It starts at `from`, how see-through it is, and fades out.
function OfferMotion.flash(cover: Frame, from: number)
	cover.BackgroundTransparency = from
	TweenService:Create(cover, FADE, { BackgroundTransparency = 1 }):Play()
end

-- One color turns lighter for a moment.
function OfferMotion.gleam(swatch: Frame, home: Color3)
	swatch.BackgroundColor3 = home
	TweenService:Create(swatch, THERE_AND_BACK, { BackgroundColor3 = home:Lerp(Color3.new(1, 1, 1), 0.7) }):Play()
end

local function layer(parent: Instance, zIndex: number): Frame
	local frame = Instance.new("Frame")
	frame.BorderSizePixel = 0
	frame.Size = UDim2.fromScale(1, 1)
	frame.ZIndex = zIndex
	frame.BackgroundColor3 = Color3.new(1, 1, 1)
	frame.Parent = parent
	return frame
end

local function round(item: GuiObject, radius: UDim)
	local corner = Instance.new("UICorner")
	corner.CornerRadius = radius
	corner.Parent = item
end

-- Turns a white item into a band of light that crosses it when the result is called. The band is a gradient, so it keeps
-- the item's shape.
function OfferMotion.band(item: GuiObject): () -> ()
	local band = Instance.new("UIGradient")
	band.Transparency = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 1),
		NumberSequenceKeypoint.new(0.4, 1),
		NumberSequenceKeypoint.new(0.5, 0.15),
		NumberSequenceKeypoint.new(0.6, 1),
		NumberSequenceKeypoint.new(1, 1),
	})
	band.Rotation = 15
	band.Offset = Vector2.new(-1, 0)
	band.Parent = item
	return function()
		band.Offset = Vector2.new(-1, 0)
		TweenService:Create(band, SHINE, { Offset = Vector2.new(1, 0) }):Play()
	end
end

-- With `isBehind` it crosses behind the words and pictures that were added after it.
function OfferMotion.shine(parent: Instance, radius: number, isBehind: boolean?): () -> ()
	local shine = layer(parent, if isBehind then 1 else 5)
	round(shine, UDim.new(0, radius))
	return OfferMotion.band(shine)
end

-- A small star of two crossed streaks. It shows for a moment when the result is called. `size` is a share of the
-- parent's height.
function OfferMotion.glint(parent: Instance, x: number, y: number, size: number): () -> ()
	local star = layer(parent, 5)
	star.AnchorPoint = Vector2.new(0.5, 0.5)
	star.Position = UDim2.fromScale(x, y)
	star.Size = UDim2.fromScale(size, size)
	star.SizeConstraint = Enum.SizeConstraint.RelativeYY
	star.BackgroundTransparency = 1
	local scale = OfferMotion.scale(star)
	scale.Scale = 0
	for _, turn in { 0, 90 } do
		local streak = layer(star, 5)
		streak.AnchorPoint = Vector2.new(0.5, 0.5)
		streak.Position = UDim2.fromScale(0.5, 0.5)
		streak.Size = UDim2.fromScale(1, 0.12)
		streak.Rotation = turn
		local fade = Instance.new("UIGradient")
		fade.Transparency = NumberSequence.new({
			NumberSequenceKeypoint.new(0, 1),
			NumberSequenceKeypoint.new(0.5, 0),
			NumberSequenceKeypoint.new(1, 1),
		})
		fade.Parent = streak
	end
	return function()
		OfferMotion.blink(scale)
	end
end

-- A round glow, as wide as the parent is along the side that `constraint` names.
function OfferMotion.glow(parent: Instance, position: UDim2, constraint: Enum.SizeConstraint): UIScale
	local glow = layer(parent, 1)
	glow.AnchorPoint = Vector2.new(0.5, 0.5)
	glow.Position = position
	glow.SizeConstraint = constraint
	glow.BackgroundTransparency = 1
	for ring = 1, GLOW_RINGS do
		local disc = layer(glow, 1)
		disc.AnchorPoint = Vector2.new(0.5, 0.5)
		disc.Position = UDim2.fromScale(0.5, 0.5)
		disc.Size = UDim2.fromScale(ring / GLOW_RINGS, ring / GLOW_RINGS)
		disc.BackgroundColor3 = GLOW_COLOR
		disc.BackgroundTransparency = GLOW_FADE
		round(disc, UDim.new(0.5, 0))
	end
	return OfferMotion.scale(glow)
end

return OfferMotion
