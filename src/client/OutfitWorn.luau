--!strict
-- The panel at the left of the outfit editor: everything the pilot wears, what each thing costs, and the button that
-- buys all of it. Built to the frames in docs/screens/outfit.
local MarketplaceService = game:GetService("MarketplaceService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local BuyText = require(Shared:WaitForChild("BuyText"))
local Outfit = require(Shared:WaitForChild("Outfit"))
local UiText = require(Shared:WaitForChild("UiText"))
local OutfitCatalog = require(script.Parent:WaitForChild("OutfitCatalog"))
local ShopUi = require(script.Parent:WaitForChild("ShopUi"))

local OutfitWorn = {}

-- One thing to buy, as the server wants it.
export type Buy = { id: number, isBundle: boolean }
export type Calls = {
	takeOff: (pieces: { Outfit.Piece }) -> (),
	paint: (skin: string?) -> (),
	save: () -> (),
	reset: () -> (),
	buy: (items: { Buy }) -> (),
	isShown: () -> boolean,
}
export type Panel = { frame: Frame, show: (worn: Outfit.Outfit, own: Outfit.Outfit) -> () }

local pick, colors, fonts = ShopUi.pick, ShopUi.colors, ShopUi.fonts
-- The strip with the name, a line of the list, and the room around things.
local STRIP, LINE, GAP, PAD = pick(32, 24), pick(58, 44), pick(6, 3), pick(10, 5)
-- The X at the end of a line, the buttons below the list, and the price on a line.
local TAKE_OFF, SMALL, BIG = pick(40, 36), ShopUi.tall(pick(40, 32)), ShopUi.tall(pick(54, 38))
local PRICE_WIDE, PRICE_TALL = pick(74, 56), pick(24, 19)
-- Seconds before something Roblox didn't answer about is asked again.
local TRY_AGAIN = 10
-- What the player already had, where one line stands for all of it.
local OWN_NAMES: { [Outfit.Group]: string } = { Body = "Your body", Animations = "Your animations" }
local NAMES: { [Outfit.Group]: string } = { Body = "Body", Animations = "Animations" }

local function text(parent: Instance, content: string, size: number, phone: number, font: Font?): TextLabel
	local label = ShopUi.label(parent, content, size, font)
	label.TextSize = ShopUi.text(size, phone)
	label.TextWrapped = false
	label.TextTruncate = Enum.TextTruncate.SplitWord
	return label
end

-- What to buy to own a line.
local function itemOf(row: Outfit.Row): Buy
	return if row.bundle then { id = row.bundle, isBundle = true } else { id = row.pieces[1].id, isBundle = false }
end

function OutfitWorn.create(parent: Instance, calls: Calls): Panel
	local frame = ShopUi.panel(parent)
	frame.Active = true
	frame.ClipsDescendants = true
	local strip = ShopUi.tape(frame, STRIP)
	strip.BackgroundColor3 = colors.base
	local heading = text(strip, "WEARING", 15, 12, fonts.title)
	heading.Position, heading.Size = UDim2.fromOffset(PAD + 4, 0), UDim2.new(1, -2 * PAD, 1, 0)

	local list = ShopUi.scroll(frame, GAP)
	list.Position = UDim2.fromOffset(PAD, STRIP + GAP)
	list.Size = UDim2.new(1, -2 * PAD, 1, -STRIP - SMALL - BIG - 4 * GAP - PAD)
	-- The lines around the rows at the edge aren't cut off.
	ShopUi.pad(list, 1, 1)

	local save, reset = ShopUi.button(frame, "Save"), ShopUi.button(frame, "Reset")
	for at, button in { save, reset } do
		button.TextSize = ShopUi.text(16, 13)
		button.AnchorPoint = Vector2.new(at - 1, 1)
		button.Position = UDim2.new(at - 1, if at == 1 then PAD else -PAD, 1, -PAD - BIG - GAP - 2)
		button.Size = UDim2.new(0.5, -PAD - GAP / 2, 0, SMALL)
	end
	save.Activated:Connect(function()
		calls.save()
	end)
	reset.Activated:Connect(function()
		calls.reset()
	end)
	local all = ShopUi.button(frame, "")
	all.TextSize = ShopUi.text(25, 17)
	all.AnchorPoint = Vector2.new(0, 1)
	all.Position, all.Size = UDim2.new(0, PAD, 1, -PAD), UDim2.new(1, -2 * PAD, 0, BIG)

	local lastWorn: Outfit.Outfit? = nil
	local lastOwn: Outfit.Outfit? = nil
	local toBuy: { Buy } = {}
	-- The lines Roblox is being asked about.
	local asked: { [string]: boolean } = {}
	local render: () -> ()

	-- Asks Roblox for the name, the price and the owner of one line, until it answered.
	local function learn(row: Outfit.Row, isTheirs: boolean)
		local item = itemOf(row)
		local function isKnown(): boolean
			return OutfitCatalog.known(item.id, item.isBundle) ~= nil
				and (isTheirs or OutfitCatalog.owns(item.id, item.isBundle) ~= nil)
		end
		if isKnown() or asked[row.key] then
			return
		end
		asked[row.key] = true
		task.spawn(function()
			OutfitCatalog.look(item.id, item.isBundle)
			if not isTheirs then
				OutfitCatalog.checkOwned(item.id, item.isBundle)
			end
			render()
			if not isKnown() then
				task.wait(TRY_AGAIN)
			end
			asked[row.key] = nil
			if calls.isShown() and not isKnown() then
				render()
			end
		end)
	end

	-- One line: a picture, a name, a price or a word in its place, and the X that takes it off.
	local function line(order: number, name: string, image: string?, takeOff: () -> ()): Frame
		local row = Instance.new("Frame")
		row.LayoutOrder = order
		row.Size = UDim2.new(1, -pick(8, 6), 0, LINE)
		row.BackgroundColor3 = colors.plate
		row.BorderSizePixel = 0
		ShopUi.corner(row, 2)
		ShopUi.stroke(row)
		row.Parent = list
		local picture = Instance.new("ImageLabel")
		picture.Name = "Picture"
		picture.Position = UDim2.fromOffset(3, 3)
		picture.Size = UDim2.fromOffset(LINE - 6, LINE - 6)
		picture.BackgroundColor3 = Color3.fromHex("#5a626c")
		picture.BorderSizePixel = 0
		picture.Image = image or ""
		picture.ScaleType = Enum.ScaleType.Fit
		picture.Parent = row
		local left = LINE + pick(6, 3)
		local label = text(row, name, 16, 12)
		label.Position = UDim2.fromOffset(left, pick(4, 2))
		label.Size = UDim2.new(1, -left - TAKE_OFF, 0, pick(24, 18))
		local off = ShopUi.button(row, "X")
		off.Name = "TakeOff"
		off.TextSize = ShopUi.text(16, 13)
		off.AnchorPoint = Vector2.new(1, 0)
		off.Position, off.Size = UDim2.fromScale(1, 0), UDim2.new(0, TAKE_OFF, 1, 0)
		off.BackgroundTransparency = 1
		ShopUi.flat(off)
		local edge = off:FindFirstChild("Line")
		if edge then
			edge:Destroy()
		end
		off.Activated:Connect(function()
			takeOff()
		end)
		return row
	end
	local function word(row: Frame, content: string)
		local label = text(row, content, 13, 11)
		label.TextColor3 = colors.dim
		label.Position = UDim2.new(0, LINE + pick(6, 3), 1, -PRICE_TALL - pick(5, 3))
		label.Size = UDim2.new(1, -LINE - TAKE_OFF - pick(6, 3), 0, PRICE_TALL)
	end
	local function price(row: Frame, robux: number, item: Buy)
		local left = LINE + pick(6, 3)
		local button = ShopUi.button(row, if robux > 0 then `{BuyText.ROBUX} {UiText.number(robux)}` else "Free")
		button.Name = "Buy"
		button.TextSize = ShopUi.text(15, 12)
		button.Position = UDim2.new(0, left, 1, -PRICE_TALL - pick(5, 3))
		button.Size = UDim2.fromOffset(PRICE_WIDE, PRICE_TALL)
		ShopUi.tintBuy(button)
		local function buy()
			calls.buy({ item })
		end
		button.Activated:Connect(buy)
		-- A finger may also press the name, because the price alone is too small for one.
		local near = Instance.new("TextButton")
		near.Text = ""
		near.BackgroundTransparency = 1
		near.Selectable = false
		near.Position, near.Size = UDim2.fromOffset(left, 0), UDim2.new(1, -left - TAKE_OFF, 1, 0)
		near.ZIndex = 0
		near.Activated:Connect(buy)
		near.Parent = row
	end

	render = function()
		local worn, own = lastWorn, lastOwn
		if not worn or not own then
			return
		end
		for _, child in list:GetChildren() do
			if child:IsA("GuiObject") then
				child:Destroy()
			end
		end
		toBuy = {}
		local total, isWaiting = 0, false
		local rows = Outfit.rows(worn)
		for at, row in rows do
			local item = itemOf(row)
			local known = OutfitCatalog.known(item.id, item.isBundle)
			local isTheirs = Outfit.wears(own, row.pieces)
			-- One line for the whole body, which has no name of its own.
			local isWhole = row.bundle == nil and NAMES[row.group] ~= nil
			local name, image
			if isWhole then
				name = (if isTheirs then OWN_NAMES else NAMES)[row.group]
				image = if isTheirs
					then `rbxthumb://type=Avatar&id={math.max(Players.LocalPlayer.UserId, 1)}&w=100&h=100`
					else string.format("rbxthumb://type=Asset&id=%.0f&w=150&h=150", item.id)
			else
				name = if known then known.name else "..."
				image = OutfitWorn.picture(item.id, item.isBundle)
			end
			local made = line(at, name, image, function()
				calls.takeOff(row.pieces)
			end)
			local owns = isTheirs or OutfitCatalog.owns(item.id, item.isBundle)
			if owns then
				word(made, "Yours")
			elseif known and owns == false then
				if known.price then
					price(made, known.price, item)
					if #toBuy < Outfit.MOST_BOUGHT then
						table.insert(toBuy, item)
						total += known.price
					end
				else
					word(made, "Not for sale")
				end
			else
				word(made, "...")
				isWaiting = true
			end
		end
		if worn.skin then
			local made = line(#rows + 1, "Skin color", nil, function()
				calls.paint(nil)
			end)
			local picture = made:FindFirstChild("Picture")
			if picture and picture:IsA("ImageLabel") then
				picture.BackgroundColor3 = Color3.fromHex(worn.skin)
			end
			word(made, "Free")
		end
		if #toBuy > 0 then
			all.Text = if total > 0 then `Buy all  {BuyText.ROBUX} {UiText.number(total)}` else "Get all"
			ShopUi.tintBuy(all)
		else
			all.Text = if isWaiting then "One moment" else "All yours"
			ShopUi.tint(all, "Off")
		end
		-- Last, because an answer that is already here draws the list again.
		for _, row in rows do
			local isTheirs = Outfit.wears(own, row.pieces)
			if not isTheirs or row.bundle or not NAMES[row.group] then
				learn(row, isTheirs)
			end
		end
	end

	all.Activated:Connect(function()
		if #toBuy > 0 then
			calls.buy(toBuy)
		end
	end)
	-- Whatever was bought, Roblox knows it now.
	MarketplaceService.PromptBulkPurchaseFinished:Connect(function()
		OutfitCatalog.forgetMissing()
		render()
	end)

	return {
		frame = frame,
		show = function(worn: Outfit.Outfit, own: Outfit.Outfit)
			lastWorn, lastOwn = worn, own
			render()
		end,
	}
end

-- Roblox's own picture of a thing.
function OutfitWorn.picture(id: number, isBundle: boolean): string
	return string.format(
		if isBundle
			then "rbxthumb://type=BundleThumbnail&id=%.0f&w=150&h=150"
			else "rbxthumb://type=Asset&id=%.0f&w=150&h=150",
		id
	)
end

return OutfitWorn
