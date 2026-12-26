--!strict
-- The Outfit window: the pilot in the middle, what they wear at the left, and everything on Roblox's Marketplace at the
-- right. Justin asked on 2026-12-25 for outfits the way Brookhaven does them: anyone wears anything here for free, and
-- buys what they want to keep. Built to the frames in docs/screens/outfit.
local AvatarEditorService = game:GetService("AvatarEditorService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local Outfit = require(Shared:WaitForChild("Outfit"))
local OutfitBody = require(Shared:WaitForChild("OutfitBody"))
local PadPick = require(Shared:WaitForChild("PadPick"))
local HangarMenu = require(script.Parent:WaitForChild("HangarMenu"))
local KeyNames = require(script.Parent:WaitForChild("KeyNames"))
local OutfitBrowse = require(script.Parent:WaitForChild("OutfitBrowse"))
local OutfitCatalog = require(script.Parent:WaitForChild("OutfitCatalog"))
local OutfitFigure = require(script.Parent:WaitForChild("OutfitFigure"))
local OutfitLink = require(script.Parent:WaitForChild("OutfitLink"))
local OutfitSaved = require(script.Parent:WaitForChild("OutfitSaved"))
local OutfitWorn = require(script.Parent:WaitForChild("OutfitWorn"))
local OwnPilot = require(script.Parent:WaitForChild("OwnPilot"))
local Pad = require(script.Parent:WaitForChild("Pad"))
local ShopUi = require(script.Parent:WaitForChild("ShopUi"))
local Tablet = require(script.Parent:WaitForChild("Tablet"))
local TvScale = require(script.Parent:WaitForChild("TvScale"))

local OutfitScreen = {}

local REFRESH_EVERY = 0.2
local SAVED = "Saved"
local GROUPS: { Outfit.Group } = { "Body", "Clothes", "Accessories", "Animations" }
local TABS = { "Body", "Clothes", "Accessories", "Animations", SAVED }
local FIRST_TAB = 3
local TAB_KEYS = { Enum.KeyCode.One, Enum.KeyCode.Two, Enum.KeyCode.Three, Enum.KeyCode.Four, Enum.KeyCode.Five }
local pick, colors = ShopUi.pick, ShopUi.colors
-- The room between the window's name and its tabs, and what the close button takes at the right.
local TITLE_GAP, CLOSE_WIDTH = pick(16, 10), 60
-- The panels at the left and the right: how wide they are, and their most as a share of the screen.
local LEFT, RIGHT = pick(290, 200), pick(500, 376)
local LEFT_SHARE, RIGHT_SHARE = 0.27, 0.48
-- The room around the panels at the sides, above and below.
local SIDE, TOP, END = pick(16, 8), pick(10, 8), pick(16, 8)
-- On an upright phone the list and the pilot share the top, and the cards get the rest. On a small one the list ends in
-- the middle of its third line, which shows that it scrolls.
local UPRIGHT_TOP, UPRIGHT_LEFT = 0.475, 0.56
-- Seconds a message stays.
local STAYS = 4

type Opened = { own: Outfit.Outfit, worn: Outfit.Outfit, saved: { string } }

-- Reads what the server says when the window opens.
local function readOpened(raw: unknown): Opened?
	if type(raw) ~= "table" then
		return nil
	end
	local from = raw :: { [unknown]: unknown }
	local own = Outfit.read(from.own)
	if not own then
		return nil
	end
	return { own = own, worn = Outfit.read(from.worn) or own, saved = Outfit.readSaved(from.saved) }
end

function OutfitScreen.start()
	local menu = HangarMenu.create("Outfit", -2, true, true)
	local window, body = menu.window, menu.window.body
	-- The hangar stays clear behind the pilot.
	window.frame.BackgroundTransparency = 1
	window.frame.Active = false
	menu.panel.Visible = false

	-- Whether the screen is higher than wide, as on an upright phone.
	local function isUpright(): boolean
		local size = TvScale.size(body)
		return size.X < size.Y
	end

	local tabs = ShopUi.tabs(window.header, TABS)
	local tabRow = tabs[SAVED].Parent :: ScrollingFrame
	local title = window.title
	local named = ShopUi.textWidth(title.Text, title.FontFace, title.TextSize) or title.TextSize * 3
	local keys: { [string]: string } = {}
	for at, name in TABS do
		keys[name] = tostring(at)
	end
	-- The tabs stand beside the window's name, and shrink until all of them show. An upright phone has no room for them
	-- there, so they get a line of their own below it.
	local function placeTabs()
		local left = title.Position.X.Offset
		local wide = TvScale.size(window.frame).X - left - CLOSE_WIDTH
		local isBelow = isUpright() and wide - named - TITLE_GAP < ShopUi.leastTabs(TABS)
		if isBelow then
			tabRow.Parent = body
			left, wide = SIDE, TvScale.size(body).X - 2 * SIDE
		else
			tabRow.Parent = window.header
			left += named + TITLE_GAP
			wide -= named + TITLE_GAP
		end
		tabRow.Position = UDim2.fromOffset(left, 0)
		tabRow.Size = UDim2.fromOffset(wide, if isBelow then ShopUi.TABS_HEIGHT else ShopUi.HEADER_HEIGHT - 2)
		ShopUi.fitTabs(tabs, wide, if KeyNames.onKeys() then keys else nil)
	end
	title:GetPropertyChangedSignal("Position"):Connect(placeTabs)
	window.frame:GetPropertyChangedSignal("AbsoluteSize"):Connect(placeTabs)
	KeyNames.follow(tabRow, placeTabs)
	placeTabs()

	local tab = TABS[FIRST_TAB]
	-- Their Roblox avatar, what they wear, what the server says they wear, and what they kept.
	local own: Outfit.Outfit? = nil
	local worn: Outfit.Outfit = { pieces = {} }
	local confirmed = ""
	local saved: { string } = {}
	local isSending = false

	local stage = Instance.new("Frame")
	stage.BackgroundTransparency = 1
	stage.Parent = body
	local figure: OutfitFigure.Figure
	local stand = ShopUi.stand(stage, function(view: ViewportFrame, turn: number)
		figure.aim(view, turn)
	end)
	stand.paint(colors.line)
	figure = OutfitFigure.create(stand.view, true)
	-- What the figure shows, as text.
	local figured: string? = nil

	-- One line over the pilot, for what went wrong or worked.
	local message = ShopUi.label(body, "", 16)
	message.TextSize = ShopUi.text(16, 13)
	message.AnchorPoint = Vector2.new(0.5, 0)
	message.TextXAlignment = Enum.TextXAlignment.Center
	message.BackgroundColor3 = colors.steel
	message.BackgroundTransparency = ShopUi.PANEL_FADE
	message.ZIndex = 5
	ShopUi.pad(message, 10, 4)
	message.Visible = false
	ShopUi.fitText(message, pick(30, 24))
	local said = 0
	local function say(text: string, stays: boolean?)
		said += 1
		local this = said
		message.Text, message.Visible = text, text ~= ""
		if not stays then
			task.delay(STAYS, function()
				if this == said then
					message.Visible = false
				end
			end)
		end
	end
	local function sayProblem(answer: unknown)
		say(if type(answer) == "string" then answer else "That didn't work. Try again in a minute.")
	end

	local wornPanel: OutfitWorn.Panel
	local browse: OutfitBrowse.Panel
	local savedPanel: OutfitSaved.Panel

	-- Shows the outfit everywhere.
	local function show()
		local avatar = own
		if not avatar then
			return
		end
		wornPanel.show(worn, avatar)
		browse.show(worn)
		if tab == SAVED then
			savedPanel.show(worn, saved)
		end
		local text = Outfit.write(worn)
		if figured ~= text then
			figured = text
			task.spawn(function()
				if not figure.show(worn) and figured == text then
					figured = nil
					say("Something in it didn't load")
				end
			end)
		end
	end

	-- Tells the server, one outfit after the other. What it turns down comes off again.
	local function send()
		local avatar = own
		if isSending or not avatar then
			return
		end
		isSending = true
		while Outfit.write(worn) ~= confirmed do
			local wanted = worn
			local whole = OutfitCatalog.complete(wanted, avatar)
			if worn ~= wanted then
				continue
			end
			worn = whole
			show()
			local text = Outfit.write(whole)
			local ok, answer = OutfitLink.ask("wear", if text == Outfit.write(avatar) then nil else text)
			if ok then
				confirmed = text
			elseif worn == whole then
				worn = Outfit.read(confirmed) or avatar
				show()
				sayProblem(answer)
			end
		end
		isSending = false
	end
	local function put(outfit: Outfit.Outfit)
		if not own then
			return
		end
		worn = outfit
		show()
		task.spawn(send)
	end

	-- Asks for the outfit and the kept ones until they are here.
	local isOpening = false
	local function load()
		if own or isOpening then
			return
		end
		isOpening = true
		while menu.isShown() and not own do
			local ok, answer = OutfitLink.ask("open", nil)
			local opened = if ok then readOpened(answer) else nil
			if opened then
				own, worn, saved = opened.own, opened.worn, opened.saved
				confirmed = Outfit.write(opened.worn)
				say("")
				show()
			else
				say(if type(answer) == "string" then answer else "Loading...", true)
				task.wait(1)
			end
		end
		isOpening = false
	end

	local function save()
		if not own then
			return
		end
		local ok, answer = OutfitLink.ask("save", Outfit.write(worn))
		if ok then
			saved = Outfit.readSaved(answer)
			say("Saved")
			show()
		else
			sayProblem(answer)
		end
	end

	wornPanel = OutfitWorn.create(body, {
		takeOff = function(pieces)
			put(Outfit.takeOff(worn, pieces))
		end,
		paint = function(skin)
			put(Outfit.paint(worn, skin))
		end,
		save = save,
		reset = function()
			if own then
				put(own)
			end
		end,
		buy = function(items)
			local ok, answer = OutfitLink.ask("buy", items)
			if not ok then
				sayProblem(answer)
			end
		end,
		isShown = menu.isShown,
	})
	browse = OutfitBrowse.create(body, {
		put = function(pieces)
			put(Outfit.wear(worn, pieces))
		end,
		takeOff = function(pieces)
			put(Outfit.takeOff(worn, pieces))
		end,
		paint = function(skin)
			put(Outfit.paint(worn, skin))
		end,
	})
	savedPanel = OutfitSaved.create(body, {
		put = function(text)
			local outfit = Outfit.read(text)
			if outfit then
				put(outfit)
			end
		end,
		save = save,
		drop = function(at)
			local ok, answer = OutfitLink.ask("drop", at)
			if ok then
				saved = Outfit.readSaved(answer)
				show()
			else
				sayProblem(answer)
			end
		end,
		find = function(code)
			local ok, answer = OutfitLink.ask("find", code)
			local outfit = if ok then Outfit.read(answer) else nil
			if outfit then
				put(outfit)
			else
				sayProblem(answer)
			end
		end,
		share = function()
			local ok, answer = OutfitLink.ask("share", Outfit.write(worn))
			if ok and type(answer) == "string" then
				return answer
			end
			sayProblem(answer)
			return nil
		end,
		keep = function()
			local avatar = OutfitFigure.own()
			local ok = avatar ~= nil
				and pcall(function()
					AvatarEditorService:PromptSaveAvatar(OutfitBody.dress(avatar, worn), Enum.HumanoidRigType.R15)
				end)
			if not ok then
				sayProblem(nil)
			end
		end,
	})
	AvatarEditorService.PromptSaveAvatarCompleted:Connect(function(result)
		if result == Enum.AvatarPromptResult.Success then
			say("Your Roblox avatar wears it now")
		elseif result == Enum.AvatarPromptResult.Failed then
			sayProblem(nil)
		end
	end)

	local function place()
		local size, upright = TvScale.size(body), isUpright()
		local top = TOP + if tabRow.Parent == body then ShopUi.TABS_HEIGHT else 0
		local left = if upright then size.X * UPRIGHT_LEFT - SIDE else math.min(LEFT, size.X * LEFT_SHARE)
		local right = if upright then size.X - 2 * SIDE else math.min(RIGHT, size.X * RIGHT_SHARE)
		left, right = math.floor(left), math.floor(right)
		local tall = if upright then math.floor(size.Y * UPRIGHT_TOP) - top else size.Y - top - END
		wornPanel.frame.Position, wornPanel.frame.Size = UDim2.fromOffset(SIDE, top), UDim2.fromOffset(left, tall)
		local from = if upright then top + tall + SIDE else top
		for _, panel in { browse.frame, savedPanel.frame } do
			panel.Position = UDim2.fromOffset(size.X - SIDE - right, from)
			panel.Size = UDim2.fromOffset(right, size.Y - from - END)
		end
		-- The pilot gets what is left between the panels.
		local first, last = SIDE + left, if upright then size.X else size.X - SIDE - right
		local above = if upright then top else 0
		stage.Position = UDim2.fromOffset(first, above)
		stage.Size = UDim2.fromOffset(last - first, if upright then tall else size.Y)
		message.Position = UDim2.fromOffset((first + last) / 2, top)
		message.Size = UDim2.fromOffset(math.max(last - first - 16, 100), message.Size.Y.Offset)
	end
	body:GetPropertyChangedSignal("AbsoluteSize"):Connect(place)
	tabRow:GetPropertyChangedSignal("Parent"):Connect(place)

	local function open(name: string)
		tab = name
		menu.show()
		place()
		for each, button in tabs do
			ShopUi.pickTab(button, each == name)
		end
		browse.frame.Visible, savedPanel.frame.Visible = name ~= SAVED, name == SAVED
		for _, group in GROUPS do
			if group == name then
				browse.open(group)
			end
		end
		figure.move(name == "Animations")
		show()
		task.spawn(load)
	end
	for _, name in TABS do
		tabs[name].Activated:Connect(function()
			open(name)
		end)
	end
	UserInputService.InputBegan:Connect(function(input, taken)
		local at = table.find(TAB_KEYS, input.KeyCode)
		if at and not taken and menu.isShown() then
			open(TABS[at])
		end
	end)
	Pad.tabs(window.frame, function(step)
		open(TABS[PadPick.step(table.find(TABS, tab) or FIRST_TAB, step, #TABS)])
	end)
	-- The top left button of SAVED takes something off the pilot, which a quick press would do by mistake.
	Pad.first(window.frame, function()
		return if tab == SAVED then savedPanel.first() else nil
	end)
	menu.toggle.Activated:Connect(function()
		open(tab)
	end)
	Pad.onBack(menu.close, function()
		menu.hide()
	end)

	local wasShown = false
	-- After the camera, which sets how see-through the pilot is each frame.
	RunService:BindToRenderStep("OutfitView", Enum.RenderPriority.Camera.Value + 1, function(step: number)
		local isShown = menu.isShown()
		if isShown or wasShown then
			OwnPilot.hide(isShown)
			wasShown = isShown
		end
		if isShown then
			stand.turn(step)
		end
	end)

	while true do
		menu.update(true)
		if Tablet.isOpen() then
			menu.update(false)
		end
		task.wait(REFRESH_EVERY)
	end
end

return OutfitScreen
