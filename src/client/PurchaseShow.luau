--!strict
-- Thanks the player for every Robux purchase. In the hangar the pad in their dock bursts, sized to the part's grade, and
-- a bought part then shows itself. Anywhere else, such as in the builder, only a few words appear at the top.
local Players = game:GetService("Players")
local ProximityPromptService = game:GetService("ProximityPromptService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local Products = require(Shared:WaitForChild("Products"))
local Celebration = require(Shared:WaitForChild("Celebration"))
local PurchaseText = require(Shared:WaitForChild("PurchaseText"))
local CrateScene = require(script.Parent:WaitForChild("CrateScene"))
local HangarMenu = require(script.Parent:WaitForChild("HangarMenu"))
local RevealScreen = require(script.Parent:WaitForChild("RevealScreen"))
local Ui = require(script.Parent:WaitForChild("ShopUi"))
local TvScale = require(script.Parent:WaitForChild("TvScale"))

local PurchaseShow = {}

-- How long the words stay, in seconds, and how far from the top edge they are, in pixels.
local WORDS_TIME, WORDS_TOP = 2.5, 60
-- The thanks in the dock says "TAP ANYWHERE TO SKIP" at the bottom. The line stands this far above the bottom edge, in
-- pixels, clear of that plate. See SkipCover.
local ABOVE_SKIP = 12 + Ui.pick(34, 28) + 2

-- Where what was bought is found, or when it starts. A part needs no line: it shows itself, and a gift is the friend's.
local WHERE: { [string]: string } = {
	Palette = "Use it in the builder: Paint",
	Finish = "Use it in the builder: Paint",
	Look = "Wear it: Shop, Extras, Looks",
	Banner = "It is on already",
	MechSlot = "Find it: Your parts, Mechs",
	Crate = "Open it: Shop, Crates",
	Overtime = "Starts with your next fight",
	StarterPack = "Find the parts in Your parts",
	PackWelder = "Colors in Paint, slot in Your parts",
	PackLooks = "Wear them: Shop, Extras, Looks",
	Clan = "See it in the Clan window",
	ServerBoost = "Adds 30 minutes for everyone here",
}

-- A small plate with the thanks' words on it, in a ScreenGui of its own.
local function plate(text: string): (ScreenGui, TextLabel)
	local gui = Instance.new("ScreenGui")
	TvScale.fit(gui)
	gui.Name = "PurchaseThanks"
	gui.DisplayOrder = 11
	gui.ResetOnSpawn = false
	local words = Ui.label(gui, text, 16, Ui.fonts.title)
	words.AutomaticSize = Enum.AutomaticSize.X
	words.Size = UDim2.fromOffset(0, 40)
	words.BackgroundColor3 = Ui.colors.steel
	words.BackgroundTransparency = Ui.PANEL_FADE
	words.TextColor3 = Ui.colors.head
	words.TextWrapped = false
	Ui.pad(words, 16, 0)
	Ui.corner(words, 2)
	Ui.stroke(words)
	words.TextXAlignment = Enum.TextXAlignment.Center
	gui.Parent = Players.LocalPlayer:WaitForChild("PlayerGui")
	return gui, words
end

local function showWords(what: string, where: string?)
	local gui, words = plate(`THANK YOU!  {string.upper(what)}{if where then `\n{where}` else ""}`)
	words.AnchorPoint = Vector2.new(0.5, 0)
	-- The builder has its bar and its line of help up there, so it says where there is room.
	local top = Players.LocalPlayer:GetAttribute("ThanksTop")
	words.Position = UDim2.new(0.5, 0, 0, if typeof(top) == "number" then top else WORDS_TOP)
	if where then
		words.Size = UDim2.fromOffset(0, 56)
	end
	Ui.pop(words)
	task.wait(WORDS_TIME)
	gui:Destroy()
end

local function show(product: Products.Product, isGift: boolean)
	local name = PurchaseText.name(product)
	local where = if isGift then nil else WHERE[if product.kind == "Pack" then `Pack{product.id}` else product.kind]
	-- The builder and every other scene turn prompts off. A new clan needs its name next, so its window stays open.
	local isFree = ProximityPromptService.Enabled and product.kind ~= "Clan"
	if isFree then
		local restore = HangarMenu.tuck()
		local grade = if isGift then nil else PurchaseText.grade(product)
		-- The dock's show has no room for a second line of its own, so this one comes with its words, below them.
		local line: ScreenGui? = nil
		local isOver = false
		if where then
			task.delay(Celebration.thanks.show, function()
				if not isOver then
					local gui, words = plate(where)
					gui.IgnoreGuiInset = true
					words.AnchorPoint = Vector2.new(0.5, 1)
					words.Position = UDim2.new(0.5, 0, 1, -ABOVE_SKIP)
					-- Small, because a low phone has little room between the part's name and the skip plate.
					words.TextSize = Ui.text(14, 12)
					words.Size = UDim2.fromOffset(0, 22)
					line = gui
				end
			end)
		end
		local played = CrateScene.thank(if isGift then `Gift sent: {name}` else name, grade)
		isOver = true
		if line then
			line:Destroy()
		end
		restore()
		if played then
			if product.kind == "Part" and not isGift then
				RevealScreen.show(table.create(product.count, product.id))
			end
			return
		end
	end
	showWords(if isGift then `Gift sent: {name}` else name, where)
end

function PurchaseShow.start()
	local done = ReplicatedStorage:WaitForChild("PurchaseDone", math.huge)
	if not done or not done:IsA("RemoteEvent") then
		return
	end
	-- One after the other, when several arrive at once.
	local queue: { () -> () } = {}
	local isBusy = false
	done.OnClientEvent:Connect(function(id: unknown, isGift: unknown)
		local product = if type(id) == "number" then Products.list[id] else nil
		if not product then
			return
		end
		table.insert(queue, function()
			show(product, isGift == true)
		end)
		if isBusy then
			return
		end
		isBusy = true
		while #queue > 0 do
			local nextShow = table.remove(queue, 1)
			if nextShow then
				nextShow()
			end
		end
		isBusy = false
	end)
end

return PurchaseShow
