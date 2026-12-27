--!strict
-- The alerts in the hangar. Someone pulled or fused a rare part: a card at the top in the middle, without a sound. The
-- rest are small ones in the top right corner: a boost for the whole server, a squad, or a reward for the time they
-- played. A new level has its own card, LevelCard. Above the small ones stand the boosts that are on, with the time left.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local AlertLayout = require(Shared:WaitForChild("AlertLayout"))
local Crates = require(Shared:WaitForChild("Crates"))
local EdgeColumn = require(Shared:WaitForChild("EdgeColumn"))
local FirstSteps = require(Shared:WaitForChild("FirstSteps"))
local Grades = require(Shared:WaitForChild("Grades"))
local MatchRewards = require(Shared:WaitForChild("MatchRewards"))
local NoticeLayout = require(Shared:WaitForChild("NoticeLayout"))
local Parts = require(Shared:WaitForChild("Parts"))
local ServerBoost = require(Shared:WaitForChild("ServerBoost"))
local TimeRewards = require(Shared:WaitForChild("TimeRewards"))
local UiText = require(Shared:WaitForChild("UiText"))
local GameSounds = require(script.Parent:WaitForChild("GameSounds"))
local HangarMenu = require(script.Parent:WaitForChild("HangarMenu"))
local LevelCard = require(script.Parent:WaitForChild("LevelCard"))
local RareCard = require(script.Parent:WaitForChild("RareCard"))
local Ui = require(script.Parent:WaitForChild("ShopUi"))
local TipEdge = require(script.Parent:WaitForChild("TipEdge"))
local TopSlot = require(script.Parent:WaitForChild("TopSlot"))
local TopStrip = require(script.Parent:WaitForChild("TopStrip"))
local TouchButtons = require(script.Parent:WaitForChild("TouchButtons"))

local AlertBanner = {}

-- Seconds an alert stays. A card about the highest grade stays longer.
local SHOWN_FOR, HIGHEST_SHOWN_FOR = 6, 10
-- How many show at once, and how many more may wait. Older ones are dropped.
local MOST, MOST_WAITING = 2, 5
-- Between two alerts, how long one slides in, and the width of the line in its color.
local GAP, SLIDE_TIME, STRIPE = 4, 0.25, 3
-- A boost's chip.
local CHIP_HEIGHT = Ui.pick(30, 24)
local XP_COLOR = Color3.fromHex("5cc8ff")
local BOOST_COLORS: { [ServerBoost.Kind]: Color3 } = { Scrap = Ui.colors.scrap, XP = XP_COLOR }

-- `mark` stands in the alert's picture, in big letters.
type Alert = {
	text: string,
	detail: string,
	color: Color3,
	mark: string,
	lasts: number,
	sound: string?,
}
type Shown = { frame: Frame, hideAt: number }
type Rare = { part: string, who: string, facts: string, lasts: number }

-- Returns a function to call often. It takes whether the player is in a match, where alerts never show, whether alerts
-- have to wait, the size of the screen, and how far down the match text and other alerts in the corner reach.
function AlertBanner.create(parent: Instance): (boolean, boolean, Vector2, number, number) -> ()
	local corner = Instance.new("Frame")
	corner.Name = "Alerts"
	corner.AnchorPoint = Vector2.new(1, 0)
	corner.BackgroundTransparency = 1
	corner.Parent = parent
	local column = Ui.list(corner, GAP)
	column.HorizontalAlignment = Enum.HorizontalAlignment.Right

	local chips = Instance.new("Frame")
	chips.BackgroundTransparency = 1
	chips.Parent = corner
	Ui.hug(chips, Ui.list(chips, GAP, true), Enum.AutomaticSize.XY)
	local timers: { [ServerBoost.Kind]: TextLabel } = {}
	for order, kind in ServerBoost.KINDS do
		local chip = Ui.label(chips, "", 14, Ui.fonts.number)
		chip.AutomaticSize = Enum.AutomaticSize.X
		chip.Size = UDim2.fromOffset(0, CHIP_HEIGHT)
		chip.BackgroundColor3 = Ui.colors.steel
		chip.BackgroundTransparency = Ui.PANEL_FADE
		chip.RichText = true
		chip.TextWrapped = false
		chip.LayoutOrder = order
		chip.Visible = false
		Ui.corner(chip, 2)
		Ui.stroke(chip)
		Ui.pad(chip, 8, 0)
		timers[kind] = chip
	end

	local waiting: { Alert } = {}
	local shown: { Shown } = {}
	-- The cards for rare parts wait in their own line, and show one at a time.
	local rareWaiting: { Rare } = {}
	local card: { view: RareCard.Card, hideAt: number, waited: number }? = nil
	local added, lastCall = 0, os.clock()
	local function add(alert: Alert)
		table.insert(waiting, alert)
		if #waiting > MOST_WAITING then
			table.remove(waiting, 1)
		end
	end

	local function show(alert: Alert, layout: AlertLayout.Layout, now: number)
		-- The list places the slot, and the panel slides into it.
		local slot = Instance.new("Frame")
		slot.BackgroundTransparency = 1
		slot.Size = UDim2.fromOffset(layout.width, layout.height)
		added += 1
		slot.LayoutOrder = added
		slot.Parent = corner
		local panel = Ui.panel(slot)
		panel.Size = UDim2.fromScale(1, 1)
		panel.ClipsDescendants = true
		local stripe = Instance.new("Frame")
		stripe.Size = UDim2.new(0, STRIPE, 1, 0)
		stripe.BackgroundColor3 = alert.color
		stripe.BorderSizePixel = 0
		stripe.Parent = panel
		local art = Instance.new("Frame")
		art.Position = UDim2.fromOffset(STRIPE, 0)
		art.Size = UDim2.new(0, layout.height, 1, 0)
		art.BackgroundColor3 = alert.color:Lerp(Ui.colors.steel, 0.7)
		art.BorderSizePixel = 0
		art.Parent = panel
		local mark = Ui.label(art, alert.mark, layout.text + 1, Ui.fonts.title)
		mark.Size = UDim2.fromScale(1, 1)
		mark.TextColor3 = alert.color
		mark.TextXAlignment = Enum.TextXAlignment.Center
		local left = STRIPE + layout.height + 8
		for line, words in { alert.text, alert.detail } do
			local label = Ui.label(
				panel,
				words,
				if line == 1 then layout.text else layout.small,
				if line == 1 then Ui.fonts.strong else Ui.fonts.body
			)
			label.Position = UDim2.new(0, left, (line - 1) * 0.5, if line == 1 then 2 else -2)
			label.Size = UDim2.new(1, -left - 6, 0.5, 0)
			label.RichText = true
			label.TextWrapped = false
			label.TextTruncate = Enum.TextTruncate.AtEnd
			label.TextColor3 = if line == 1 then Ui.colors.bone else Ui.colors.dim
		end
		panel.Position = UDim2.fromOffset(layout.width + layout.right, 0)
		TweenService:Create(panel, TweenInfo.new(SLIDE_TIME, Enum.EasingStyle.Quad), { Position = UDim2.new() }):Play()
		table.insert(shown, { frame = slot, hideAt = now + alert.lasts })
		if alert.sound then
			GameSounds.play(alert.sound)
		end
	end

	local function listen(name: string, heard: (...any) -> ())
		task.spawn(function()
			local event = ReplicatedStorage:WaitForChild(name, math.huge)
			if event and event:IsA("RemoteEvent") then
				event.OnClientEvent:Connect(heard)
			end
		end)
	end
	listen("Alert", function(name: string, partId: string, crateId: string?, everywhere: boolean?, dry: number?)
		local part = Parts.list[partId]
		local crate = if crateId then Crates.list[crateId] else nil
		if not part or (crateId and not crate) then
			return
		end
		local who, facts = `{UiText.escape(name)} made it from 10 parts`, {}
		if crate then
			who =
				`{UiText.escape(name)} pulled it from {if string.find(crate.name, "^[AEIOU]") then "an" else "a"} {crate.name}`
			-- The odds that crate had on its odds screen, so everyone sees how rare it was.
			local odds = Crates.oddsText(crate, part.grade, dry)
			if odds then
				table.insert(facts, `{odds} chance`)
			end
			if everywhere then
				table.insert(facts, "all servers")
			end
		end
		table.insert(rareWaiting, {
			part = partId,
			who = who,
			facts = table.concat(facts, " · "),
			lasts = if part.grade == #Grades.names then HIGHEST_SHOWN_FOR else SHOWN_FOR,
		})
		if #rareWaiting > MOST_WAITING then
			table.remove(rareWaiting, 1)
		end
	end)
	listen("SquadJoined", function(name: string, isHost: boolean)
		add({
			text = if isHost then `{UiText.escape(name)} joined your squad` else "You joined the squad",
			detail = `{UiText.escape(name)} is your squadmate now`,
			color = Ui.colors.head,
			mark = string.upper(string.sub(name, 1, (utf8.offset(name, 2) or #name + 1) - 1)),
			lasts = SHOWN_FOR,
		})
	end)
	listen("ServerBoosted", function(name: string, kind: ServerBoost.Kind)
		add({
			text = `{UiText.escape(name)} boosted the server`,
			detail = `{ServerBoost.MULTIPLIER}x {kind} for everyone · {ServerBoost.LASTS // 60} min`,
			color = BOOST_COLORS[kind],
			mark = `{ServerBoost.MULTIPLIER}x`,
			lasts = SHOWN_FOR,
		})
	end)

	-- The player's own rewards wait for the end of a match, unlike other people's news.
	local player = Players.LocalPlayer
	local timeRewards: { TimeRewards.Reward } = {}
	player:GetAttributeChangedSignal("EarnedTimeReward"):Connect(function()
		local minutes = player:GetAttribute("EarnedTimeReward")
		local reward = if type(minutes) == "number" then TimeRewards.at(minutes) else nil
		if reward then
			table.insert(timeRewards, reward)
		end
	end)
	-- The IDs of all first steps done on this visit, in one text. The ones after `stepsSeen` are new.
	local firstSteps: { FirstSteps.Step } = {}
	local stepsSeen = 0
	local function readSteps()
		local ids = player:GetAttribute("EarnedSteps")
		local list = if type(ids) == "string" then string.split(ids, " ") else {}
		for at = stepsSeen + 1, #list do
			local step = FirstSteps.get(list[at])
			if step then
				table.insert(firstSteps, step)
			end
		end
		stepsSeen = #list
	end
	player:GetAttributeChangedSignal("EarnedSteps"):Connect(readSteps)
	readSteps()

	return function(inMatch: boolean, mustWait: boolean, screen: Vector2, textEnds: number, cornerEnds: number)
		-- The card after a level up stands in the same corner, so alerts wait for it too.
		mustWait = mustWait or LevelCard.isShown()
		local now = os.clock()
		local passed = now - lastCall
		lastCall = now
		corner.Visible = not inMatch and not mustWait
		-- On a phone the tip and the lines make room for a card first, so it comes one call after its part.
		local hasRoom = TopSlot.hasCard
		TopSlot.hasCard = false
		if inMatch then
			-- Missed alerts aren't shown later.
			table.clear(waiting)
			for _, one in shown do
				one.frame:Destroy()
			end
			table.clear(shown)
			table.clear(rareWaiting)
			if card then
				card.view.destroy()
				card = nil
			end
			return
		elseif mustWait then
			-- Time stands still for the ones that were on screen.
			for _, one in shown do
				one.hideAt += passed
			end
			if card then
				card.hideAt += passed
				card.view.frame.Visible = false
			end
			return
		end
		-- The card for a rare part, below the banner and everything else at the top.
		local blockers = TopSlot.blockers(parent :: any)
		if TopSlot.banner then
			table.insert(blockers, TopSlot.banner)
		end
		if card and now >= card.hideAt then
			card.view.leave()
			card = nil
		elseif not card and hasRoom and #rareWaiting > 0 then
			local rare = table.remove(rareWaiting, 1) :: Rare
			card = {
				view = RareCard.create(parent, rare.part, rare.who, rare.facts),
				hideAt = now + rare.lasts,
				waited = 0,
			}
		end
		local slot: NoticeLayout.Rect? = nil
		if card then
			slot = card.view.place(screen, TopStrip.height(), EdgeColumn.topRight(screen.X, screen.Y), blockers)
			-- Without room above the crosshair it waits for a while, and its time stands still.
			if slot then
				card.waited = 0
			else
				card.hideAt += passed
				card.waited += passed
				if card.waited > NoticeLayout.MOST_WAIT then
					card.view.destroy()
					card = nil
				end
			end
		end
		TopSlot.hasCard = card ~= nil or #rareWaiting > 0
		local layout = AlertLayout.of(screen.X, screen.Y)
		local tipEnds = if parent:IsA("GuiBase2d") then TipEdge.of(parent) else 0
		-- An upright phone has no room for them beside the menu either.
		local menuEnds = if screen.X < screen.Y
			then math.max(EdgeColumn.rowEnds(screen.X, screen.Y), HangarMenu.foldEnds())
			else 0
		local above = math.max(tipEnds, if layout.isBelow then textEnds else 0, cornerEnds, menuEnds)
		local top = math.max(EdgeColumn.topRight(screen.X, screen.Y), above + GAP)
		-- The small ones move down where the banner or the card reaches into their corner.
		for _, one in { TopSlot.banner, slot } do
			if one and one.right > screen.X - layout.right - layout.width and one.bottom + GAP > top then
				top = one.bottom + GAP
			end
		end
		-- In a mech on a phone the thumb buttons can be right there. Then the small ones wait, and their time stands still.
		local from = screen.X - layout.right - layout.width
		local ends = top + math.max(#shown, 1) * (layout.height + GAP) + if chips.Visible then CHIP_HEIGHT else 0
		for _, box in if parent:IsA("GuiBase2d") then TouchButtons.boxes(parent.AbsolutePosition) else {} do
			if box.right > from and box.top < ends and box.bottom > top then
				corner.Visible = false
				for _, one in shown do
					one.hideAt += passed
				end
				return
			end
		end
		for _, reward in timeRewards do
			add({
				text = `{reward.minutes} minutes played`,
				detail = `You got {if reward.crate then "a " else ""}{MatchRewards.describe(reward)}`,
				color = if reward.crate then Ui.colors.head else Ui.colors.scrap,
				mark = tostring(reward.minutes),
				lasts = SHOWN_FOR,
				sound = "Reward",
			})
		end
		table.clear(timeRewards)
		for _, step in firstSteps do
			add({
				text = `{step.name}: done`,
				detail = `First steps. You got {if step.crate then "a " else ""}{MatchRewards.describe(step)}`,
				color = if step.crate then Ui.colors.head else Ui.colors.scrap,
				mark = "✓",
				lasts = SHOWN_FOR,
				sound = "Reward",
			})
		end
		table.clear(firstSteps)
		corner.Position = UDim2.new(1, -layout.right, 0, top)
		corner.Size = UDim2.fromOffset(layout.width, 0)
		local isAnyOn = false
		for kind, chip in timers do
			local name = ServerBoost.attribute(kind)
			local endsAt =
				ServerBoost.later(ReplicatedStorage:GetAttribute(name), Players.LocalPlayer:GetAttribute(name))
			local left = ServerBoost.left(endsAt, os.time())
			chip.Visible = left > 0
			isAnyOn = isAnyOn or left > 0
			chip.TextSize = Ui.text(layout.small)
			chip.Text =
				`{UiText.colored(`{ServerBoost.MULTIPLIER}x {kind}`, BOOST_COLORS[kind]:ToHex())}  {UiText.clock(left)}`
		end
		chips.Visible = isAnyOn
		for at = #shown, 1, -1 do
			if now >= shown[at].hideAt then
				shown[at].frame:Destroy()
				table.remove(shown, at)
			else
				-- The player can turn the phone.
				shown[at].frame.Size = UDim2.fromOffset(layout.width, layout.height)
			end
		end
		while #shown < MOST and #waiting > 0 do
			local alert = table.remove(waiting, 1)
			if alert then
				show(alert, layout, now)
			end
		end
	end
end

return AlertBanner
