--!strict
-- Thanks the player for every Robux purchase. In the hangar the pad in their dock bursts, sized to the part's grade, and
-- a bought part then shows itself. Anywhere else, such as in the builder, only a few words appear at the top.
local Players = game:GetService("Players")
local ProximityPromptService = game:GetService("ProximityPromptService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local Products = require(Shared:WaitForChild("Products"))
local PurchaseText = require(Shared:WaitForChild("PurchaseText"))
local CrateScene = require(script.Parent:WaitForChild("CrateScene"))
local HangarMenu = require(script.Parent:WaitForChild("HangarMenu"))
local RevealScreen = require(script.Parent:WaitForChild("RevealScreen"))
local Ui = require(script.Parent:WaitForChild("ShopUi"))
local UiSounds = require(script.Parent:WaitForChild("UiSounds"))
local TvScale = require(script.Parent:WaitForChild("TvScale"))

local PurchaseShow = {}

-- How long the words stay, in seconds, and how far from the top edge they are, in pixels.
local WORDS_TIME, WORDS_TOP = 2.5, 60

local function showWords(what: string)
	local gui = Instance.new("ScreenGui")
	TvScale.fit(gui)
	gui.Name = "PurchaseThanks"
	gui.DisplayOrder = 10
	gui.ResetOnSpawn = false
	local words = Ui.label(gui, `THANK YOU!  {string.upper(what)}`, 16, Ui.fonts.title)
	words.AnchorPoint = Vector2.new(0.5, 0)
	-- The builder has its bar and its line of help up there, so it says where there is room.
	local top = Players.LocalPlayer:GetAttribute("ThanksTop")
	words.Position = UDim2.new(0.5, 0, 0, if typeof(top) == "number" then top else WORDS_TOP)
	words.AutomaticSize = Enum.AutomaticSize.X
	words.Size = UDim2.fromOffset(0, 40)
	words.BackgroundColor3 = Ui.colors.steel
	words.BackgroundTransparency = Ui.PANEL_FADE
	words.TextColor3 = Ui.colors.head
	words.TextWrapped = false
	Ui.pad(words, 16, 0)
	Ui.corner(words, 2)
	Ui.stroke(words)
	gui.Parent = Players.LocalPlayer:WaitForChild("PlayerGui")
	Ui.pop(words)
	UiSounds.play("Success")
	task.wait(WORDS_TIME)
	gui:Destroy()
end

local function show(product: Products.Product, isGift: boolean)
	local name = PurchaseText.name(product)
	-- The builder and every other scene turn prompts off. A new clan needs its name next, so its window stays open.
	local isFree = ProximityPromptService.Enabled and product.kind ~= "Clan"
	if isFree then
		local restore = HangarMenu.tuck()
		local grade = if isGift then nil else PurchaseText.grade(product)
		local played = CrateScene.thank(if isGift then `Gift sent: {name}` else name, grade)
		restore()
		if played then
			if product.kind == "Part" and not isGift then
				RevealScreen.show(table.create(product.count, product.id))
			end
			return
		end
	end
	showWords(if isGift then `Gift sent: {name}` else name)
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
