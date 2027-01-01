--!strict
-- The page of a mech look in the shop's Extras tab: the player's own mech wears it at the left, with a button for each of
-- its moments, and the panel at the right says what it does. Built to the frames in docs/screens/extras.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local BuildRules = require(Shared:WaitForChild("BuildRules"))
local Looks = require(Shared:WaitForChild("Looks"))
local Products = require(Shared:WaitForChild("Products"))
local MechLayout = require(Shared:WaitForChild("MechLayout"))
local HangarMenu = require(script.Parent:WaitForChild("HangarMenu"))
local LookStage = require(script.Parent:WaitForChild("LookStage"))
local RobuxPrices = require(script.Parent:WaitForChild("RobuxPrices"))
local Track = require(script.Parent:WaitForChild("Track"))
local Ui = require(script.Parent:WaitForChild("ShopUi"))

local LookPage = {}

export type Page = {
	-- Opens the page of a look, or closes it with nothing.
	open: (look: Looks.Look?) -> (),
	-- The look whose page is open.
	look: () -> Looks.Look?,
	-- Writes the page again. `price` is in Robux, or nothing while there is none. `problem` says why the last press
	-- bought nothing.
	refresh: (price: string?, problem: string?) -> (),
	step: (passed: number) -> (),
}

local MOMENTS: { { moment: LookStage.Moment, label: string } } = {
	{ moment = "Fight", label = "IN A FIGHT" },
	{ moment = "Arrival", label = "ARRIVAL" },
	{ moment = "Destroyed", label = "DESTROYED" },
}
-- What a look does in each moment, and its colors.
local GIVES: { [string]: { [LookStage.Moment]: string } } = {
	Overgrown = {
		Fight = "Moss, flowers and vines on its body",
		Arrival = "A cage of vines when it arrives",
		Destroyed = "Flowers burst and a tree grows when it's destroyed",
	},
	Blueprint = {
		Fight = "White edges, a fine grid and its real sizes in studs",
		Arrival = "Drawn on the ground, then built from the feet up",
		Destroyed = "Folds into its own drawing and gets stamped SCRAPPED",
	},
}
local BUTTONS_TALL, BUTTONS_WIDE, BUTTONS_GAP = Ui.tall(34), 124, Ui.pick(4, 3)
-- The button that buys or wears the look.
local BIG = Ui.pick(56, 44)
local LOADING, FAILED = "Loading your mech...", "Your mech didn't load."

-- A small diamond in front of a line, white for the moment on the stage.
local function mark(isShown: boolean): string
	local color = if isShown then Ui.colors.head else Ui.colors.raised
	return `<font color="#{color:ToHex()}">{utf8.char(0x25C6)}</font>`
end

-- The player's mech as it is saved now, or nothing if it can't be shown. Waits for the server.
function LookPage.load(): BuildRules.Build?
	local load = ReplicatedStorage:WaitForChild("LoadBuild", math.huge)
	if not load or not load:IsA("RemoteFunction") then
		return nil
	end
	local ok, _, raw = pcall(function()
		return load:InvokeServer()
	end)
	local build = if ok then MechLayout.read(raw) else nil
	return if build and #build > 0 and #MechLayout.problems(build) == 0 then build else nil
end

-- `ask` buys a look.
function LookPage.create(menu: HangarMenu.Menu, order: number, ask: (id: string) -> ()): Page
	local player = Players.LocalPlayer
	local wear = assert(ReplicatedStorage:WaitForChild("WearLook", math.huge))
	local current: Looks.Look? = nil
	local moment: LookStage.Moment = "Fight"
	local written: string? = nil

	local stand = Ui.stand(menu.side)
	stand.view.Size = UDim2.new(1, 0, 1, -(BUTTONS_TALL + 68))
	stand.paint(Ui.colors.ink)
	local stage = LookStage.create(stand.view)
	local row = Instance.new("Frame")
	row.BackgroundTransparency = 1
	row.AnchorPoint = Vector2.new(0.5, 1)
	-- Above the hint, and above the BACK button in the corner.
	row.Position = UDim2.new(0.5, 0, 1, -60)
	row.Size = UDim2.new(1, 0, 0, BUTTONS_TALL)
	row.Parent = menu.side
	local list = Ui.list(row, BUTTONS_GAP, true)
	list.HorizontalAlignment = Enum.HorizontalAlignment.Center

	-- Stands in for the mech while it loads, with a button if that failed.
	local note = Ui.label(menu.side, "", 16)
	note.AnchorPoint = Vector2.new(0.5, 1)
	-- Both stand above the middle, clear of the buttons for the moments on a low screen.
	note.Position = UDim2.new(0.5, 0, 0.5, -28)
	note.Size = UDim2.fromOffset(0, 32)
	Ui.plate(note, true)
	Ui.outline(note)
	local again = Ui.button(menu.side, "TRY AGAIN", 1)
	again.AnchorPoint = Vector2.new(0.5, 0)
	again.Position = UDim2.new(0.5, 0, 0.5, -22)
	again.Size = UDim2.fromOffset(BUTTONS_WIDE, BUTTONS_TALL)
	again.TextSize = Ui.text(15, 12)

	local title = Ui.section(menu.panel, "Mech look", order - 1)
	local info, card = Ui.card(menu.panel, order + 1)
	-- The words stand on the page's one panel, with no box of their own.
	card.BackgroundTransparency = 1
	local edge = card:FindFirstChildOfClass("UIStroke")
	if edge then
		edge.Enabled = false
	end
	local go = Ui.button(menu.actions, "", 1)
	go.Size = UDim2.new(1, 0, 0, BIG)
	go.TextSize = Ui.text(22, 16)

	local buttons: { [LookStage.Moment]: TextButton } = {}
	local price: string? = nil
	local problem: string? = nil
	local function has(): boolean
		return current ~= nil and player:GetAttribute(Looks.key(current.id)) ~= nil
	end
	local function isWorn(): boolean
		return current ~= nil and has() and player:GetAttribute(Looks.WORN) == current.number
	end
	local function write()
		local look = current
		local isOpen = look ~= nil
		title.Visible, card.Visible, go.Visible = isOpen, isOpen, isOpen
		if not look then
			return
		end
		local lines = {
			Ui.headline(look.name),
			"This is your mech. Works on all your mechs. Others see it.",
			"",
		}
		for _, each in MOMENTS do
			local text = GIVES[look.id][each.moment]
			local isShown = each.moment == moment
			table.insert(lines, `{mark(isShown)} {if isShown then `<b>{text}</b>` else text}`)
			Ui.pickTab(buttons[each.moment], isShown)
		end
		table.insert(lines, `{mark(false)} Its own {#look.coat} colors`)
		table.insert(lines, "")
		table.insert(lines, "It never changes health or damage. Your own colors come back when you take it off.")
		if isWorn() then
			table.insert(lines, "<b>Your mech wears it now.</b>")
			go.Text = "TAKE IT OFF"
			Ui.tint(go, "Plain")
		elseif has() then
			table.insert(lines, "<b>You own this look.</b>")
			go.Text = "WEAR IT"
			Ui.tint(go, "Main")
		elseif price then
			table.insert(lines, "<b>One price, yours for good.</b>")
			go.Text = `BUY FOR {price} ROBUX`
			Ui.tint(go, "Hot")
		else
			local offer = Products.offers("Look", look.id)[1]
			go.Text = RobuxPrices.without(offer and offer.product)
			Ui.tint(go, "Off")
		end
		if problem and not has() then
			table.insert(lines, `<b>{problem}</b>`)
		end
		local text = table.concat(lines, "\n")
		-- Writing the same text again would lay out the whole page every time.
		if text ~= written then
			written = text
			info.Text = text
		end
	end
	for at, each in MOMENTS do
		local button = Ui.button(row, each.label, at)
		button.Size = UDim2.new(1 / #MOMENTS, -BUTTONS_GAP, 1, 0)
		button.TextSize = Ui.text(15, 11)
		button.TextWrapped = false
		local limit = Instance.new("UISizeConstraint")
		limit.MaxSize = Vector2.new(BUTTONS_WIDE, BUTTONS_TALL)
		limit.Parent = button
		buttons[each.moment] = button
		button.Activated:Connect(function()
			moment = each.moment
			stage.play(moment)
			write()
		end)
	end
	go.Activated:Connect(function()
		local look = current
		if not look then
			return
		end
		if not has() then
			ask(look.id)
		elseif wear:IsA("RemoteEvent") then
			-- The page follows once the server has changed what the player wears.
			wear:FireServer(if isWorn() then "" else look.id)
		end
	end)

	-- Counts the loads, so only the newest one may change the page.
	local newest = 0
	local function show(look: Looks.Look)
		newest += 1
		local mine = newest
		-- The look they saw before must not stay under this one's name.
		stage.clear()
		note.Text, note.Visible, again.Visible = LOADING, true, false
		local build = LookPage.load()
		-- They may have closed the page by now, or opened it again.
		if mine ~= newest or current ~= look then
			return
		end
		if build then
			stage.show(build, look)
			note.Visible = false
		else
			note.Text, again.Visible = FAILED, true
		end
	end
	again.Activated:Connect(function()
		if current then
			show(current)
		end
	end)

	write()
	return {
		open = function(look)
			current, moment, written, problem = look, "Fight", nil, nil
			menu.panel.CanvasPosition = Vector2.zero
			write()
			menu.split(look ~= nil)
			if look then
				Track.item(look.id)
				stage.play("Fight")
				task.spawn(show, look)
			end
		end,
		look = function()
			return current
		end,
		refresh = function(now, why)
			price, problem = now, why
			write()
		end,
		step = function(passed)
			if current then
				stand.turn(passed)
				stage.step(passed)
			end
		end,
	}
end

return LookPage
