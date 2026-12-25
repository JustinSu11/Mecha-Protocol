--!strict
-- The card a player gets once their mech is destroyed: what the match already paid, and what to do until the next one.
-- Built to the "Mech destroyed" frames in docs/screens/daily/.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local HudText = require(Shared:WaitForChild("HudText"))
local TouchLayout = require(Shared:WaitForChild("TouchLayout"))
local UiText = require(Shared:WaitForChild("UiText"))
local FightButton = require(script.Parent:WaitForChild("FightButton"))
local FightQueue = require(script.Parent:WaitForChild("FightQueue"))
local KeyNames = require(script.Parent:WaitForChild("KeyNames"))
local PadKeys = require(script.Parent:WaitForChild("PadKeys"))
local Ui = require(script.Parent:WaitForChild("ShopUi"))

local AfterDeath = {}

-- Below this many pixels of width, or of height, everything is smaller. A TV is 590 high.
local SMALL, SHORT = 600, 500
local WIDE, HIGH, SMALL_WIDE, SMALL_HIGH = 560, 178, 400, 118
-- From the bottom of the screen. An upright phone has its thumbstick and jump button there.
local BOTTOM, SMALL_BOTTOM, ABOVE_THUMBS = 30, 10, 170
-- What a controller's button takes at the left of a choice on a small screen.
local KEY_ROOM, WIDE_KEY_ROOM = 28, 34
local XP_COLOR = Color3.fromHex("#4fb3ff")
-- Each has a button of its own on a controller, which is free while the player walks around.
-- An arrow of the D-pad is the same on every controller, so it is written here.
-- The first one queues for the next match, on the same button as FIGHT.
local AGAIN = "Fight again"
local CHOICES: { { name: string, detail: string, code: Enum.KeyCode, pad: string? } } = {
	{ name = AGAIN, detail = "Next match", code = FightButton.PAD },
	{ name = "Watch", detail = "See who wins", code = Enum.KeyCode.DPadLeft, pad = "◀" },
	{ name = "Hangar", detail = "Build and shop", code = Enum.KeyCode.ButtonB },
}

-- Whether the card was on screen since the player's mech was destroyed.
local wasShown = false

-- Whether the player already saw here what their last match paid.
function AfterDeath.wasShown(): boolean
	return wasShown
end

-- How much of the screen's bottom the card takes up now.
local room = 0
function AfterDeath.room(): number
	return room
end

type Choice = { button: TextButton, name: TextLabel, detail: TextLabel, key: TextLabel }

-- Whether the player stands in the hangar, awake and out of their mech.
local function isOnFoot(player: Player): boolean
	local humanoid = player.Character and player.Character:FindFirstChildOfClass("Humanoid")
	local mechs = workspace:FindFirstChild("Mechs")
	local mech = mechs and mechs:FindFirstChild(tostring(player.UserId))
	local isPiloting = mech ~= nil and mech:GetAttribute("Piloted") == true
	return humanoid ~= nil and humanoid.Health > 0 and not isPiloting and player:GetAttribute("Watching") == nil
end

-- Returns a function to call often. It takes the phase of the match, what the player's last match paid, whether
-- something else needs the screen, and the size of the screen. `fight` asks the server through FightQueue.
function AfterDeath.create(
	parent: Instance,
	fight: (join: boolean | "home") -> ()
): (string, HudText.Earned?, boolean, Vector2) -> ()
	local player = Players.LocalPlayer
	local card = Ui.panel(parent)
	card.Name = "AfterDeath"
	card.AnchorPoint = Vector2.new(0.5, 1)
	-- Taps between the buttons do nothing else.
	card.Active = true
	card.Visible = false
	card:AddTag(Ui.CONTROL)
	local edge = Instance.new("Frame")
	edge.Size = UDim2.new(1, 0, 0, 4)
	edge.BorderSizePixel = 0
	edge.BackgroundColor3 = Ui.colors.bad
	edge.Parent = card
	local title = Ui.label(card, "MECH DESTROYED", 24, Ui.fonts.title)
	local isIn = Ui.label(card, "Your pay is in", 15)
	isIn.AnchorPoint = Vector2.new(1, 0)
	isIn.TextXAlignment = Enum.TextXAlignment.Right
	isIn.TextColor3 = Ui.colors.good
	local pay = Ui.label(card, "", 22, Ui.fonts.number)
	pay.RichText = true
	pay.TextWrapped = false
	pay.TextTruncate = Enum.TextTruncate.AtEnd

	-- It stays away until the next time the player's mech is destroyed.
	local isDone = false
	local choices: { Choice } = {}
	local onPad: { [Enum.KeyCode]: () -> () } = {}
	for at, choice in CHOICES do
		local button = Ui.button(card, "")
		Ui.tint(button, if at == 1 then "Main" else "Plain")
		local name = Ui.label(button, string.upper(choice.name), 20, Ui.fonts.title)
		local detail = Ui.label(button, choice.detail, 13)
		for _, label in { name, detail } do
			label.TextXAlignment = Enum.TextXAlignment.Center
			label.TextColor3 = button.TextColor3
			label.TextWrapped = false
		end
		local function choose()
			isDone = true
			card.Visible = false
			local ask = ReplicatedStorage:FindFirstChild("Downtime")
			-- Hangar changes nothing on the server, which only counts it. On a match's server it also goes to a hangar.
			if choice.name == AGAIN then
				fight(true)
				return
			end
			if ask and ask:IsA("RemoteEvent") then
				ask:FireServer(choice.name)
			end
			if choice.name == "Hangar" and FightQueue.isMatchServer() then
				fight("home")
			end
		end
		button.Activated:Connect(choose)
		onPad[choice.code] = choose
		local key = Ui.key(button, choice.pad or "", 22)
		key.AnchorPoint = Vector2.new(0, 0.5)
		choices[at] = { button = button, name = name, detail = detail, key = key }
	end
	local listen = PadKeys.create("AfterDeath", onPad)

	return function(phase: string, earned: HudText.Earned?, isBusy: boolean, screen: Vector2)
		if not earned then
			-- A new match started for them.
			isDone, wasShown = false, false
		elseif phase ~= "Fight" then
			-- The results card says it all, and the next match may go on without them.
			isDone = true
		end
		-- Queued another way, such as with Enter: the card has nothing left to offer.
		isDone = isDone or (earned ~= nil and player:GetAttribute("Queued") == true)
		card.Visible = earned ~= nil and not isDone and not isBusy and isOnFoot(player)
		wasShown = wasShown or card.Visible
		listen(card.Visible)
		room = 0
		if not card.Visible or not earned then
			return
		end
		local isNarrow = screen.X < SMALL
		local isSmall = isNarrow or screen.Y < SHORT
		local width, height = if isSmall then SMALL_WIDE else WIDE, if isSmall then SMALL_HIGH else HIGH
		width = math.min(width, screen.X - 20)
		if isSmall and not isNarrow then
			-- A short phone has it between the thumbs, and the emote button is there too.
			width = math.min(width, TouchLayout.middleWide(screen.X))
		end
		local isTight = isNarrow or width < SMALL_WIDE
		card.Size = UDim2.fromOffset(width, height)
		local below = if isNarrow then ABOVE_THUMBS elseif isSmall then SMALL_BOTTOM else BOTTOM
		card.Position = UDim2.new(0.5, 0, 1, -below)
		room = below + height
		local side, gap = if isSmall then 10 else 16, if isSmall then 6 else 8
		title.TextSize, isIn.TextSize = Ui.text(24, 16), Ui.text(15, 12)
		title.Position = UDim2.fromOffset(side, if isSmall then 7 else 12)
		title.Size = UDim2.new(0.6, -side, 0, if isSmall then 20 else 30)
		isIn.Position = UDim2.new(1, -side, 0, if isSmall then 7 else 12)
		isIn.Size = UDim2.new(0.4, -side, 0, if isSmall then 20 else 30)
		local gains = HudText.gains(earned)
		pay.Text = UiText.colored(`+{UiText.number(earned.scrap)} Scrap`, Ui.colors.scrap:ToHex())
			.. `   {UiText.colored(`+{UiText.number(earned.xp)} XP`, XP_COLOR:ToHex())}`
			.. (if gains == "" then "" else `   {UiText.escape(gains)}`)
		pay.TextSize = Ui.text(if isSmall then 14 else 20)
		pay.Position = UDim2.fromOffset(side, if isSmall then 29 else 48)
		pay.Size = UDim2.new(1, -2 * side, 0, if isSmall then 24 else 36)
		local tall = if isSmall then 46 else 64
		local each = (width - 2 * side - gap * (#choices - 1)) / #choices
		for at, choice in choices do
			choice.button.Position =
				UDim2.new(0, side + (at - 1) * (each + gap), 1, -tall - (if isSmall then 10 else 16))
			choice.button.Size = UDim2.fromOffset(each, tall)
			choice.key.Visible = PadKeys.isUsed()
			-- Controllers call this one differently, such as B on an Xbox and Circle on a PlayStation.
			local of = CHOICES[at]
			if not of.pad then
				choice.key.Text = KeyNames.pad(of.code)
			end
			local isWide = #choice.key.Text > 3
			choice.key.TextSize = if isSmall then 17 else 22
			choice.key.Position = UDim2.new(0, if isWide then -6 elseif isSmall then 4 else 8, 0.5, 0)
			-- On a small screen the words stand in the middle of what the controller's button leaves free.
			local left = 0
			if isSmall and choice.key.Visible then
				left = if isWide then WIDE_KEY_ROOM else KEY_ROOM
			end
			-- "FIGHT AGAIN" needs smaller letters to fit a third of a narrow card.
			choice.name.TextSize = if isTight then Ui.text(17, 13) else Ui.text(20, 15)
			choice.detail.TextSize = Ui.text(13, 11)
			-- Beside a wide name a narrow card has no room for the second line.
			choice.detail.Visible = not (isTight and left == WIDE_KEY_ROOM)
			choice.name.Position = UDim2.new(0, left, if choice.detail.Visible then 0.1 else 0.275, 0)
			choice.name.Size = UDim2.new(1, -left, 0.45, 0)
			choice.detail.Position, choice.detail.Size = UDim2.new(0, left, 0.54, 0), UDim2.new(1, -left, 0.34, 0)
		end
	end
end

return AfterDeath
