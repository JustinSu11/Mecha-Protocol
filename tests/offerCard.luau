-- The words on an offer's card. The shop's window draws by ZIndex alone, whatever a piece sits in, so a text with a lower one than
-- the plate it stands on is never seen (the BEST strip was empty in Studio on 2026-12-27).
-- Run with: lune run tests/offerCard.luau
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")

local function nothing() end
-- Stands in for everything that doesn't matter here: a value of a list, the answer to a call and what an event gives.
local anything: any = nil
anything = setmetatable({}, {
	__index = function()
		return anything
	end,
	__call = function()
		return anything
	end,
})

local function make(class: string, parent: any?): any
	local item: any =
		{ ClassName = class, Parent = parent, ZIndex = 1, Text = "", Visible = true, Rotation = 0, Connect = nothing }
	return setmetatable(item, {
		__index = function(_, key: string)
			return if string.find(key, "Mouse") or string.find(key, "Signal") then anything else nil
		end,
	})
end
local texts: { any } = {}
-- How large the card is and whether it is on a phone. A ribbon is a square of 44 pixels on a phone and 56 on a PC, and
-- a flat tag is as high as its letters' line and 2 more.
local size, isPhone, tag = roblox.Vector2.new(180, 240), false, ""
local function text(parent: any, words: string?): any
	local label = make("TextLabel", parent)
	label.Text = words or ""
	table.insert(texts, label)
	return label
end

local modules: { [string]: any } = {
	BuyButton = setmetatable({ letters = text, price = tostring, corner = nothing }, { __index = roblox.Color3.new() }),
	ShopUi = {
		label = text,
		tag = text,
		RIBBON = 44,
		dealTag = function()
			tag = "ribbon"
		end,
		flatDealTag = function()
			tag = "flat"
		end,
		outline = nothing,
		stroke = nothing,
		art = nothing,
		paintArt = nothing,
		glow = nothing,
		colors = anything,
		fonts = anything,
	},
	OfferMotion = {
		glow = function()
			return {}
		end,
		shine = nothing,
		scale = nothing,
	},
	HoverFlip = { edge = nothing, watch = nothing, wipe = nothing },
	TvScale = {
		size = function()
			return size
		end,
	},
}
for _, name in { "OfferFit", "TextPx" } do
	modules[name] = luau.load(luau.compile(fs.readFile(`src/shared/{name}.luau`)), { debugName = name })()
end
modules.Ui = {
	text = function(design: number, phone: number?): number
		return modules.TextPx.size(design, isPhone, phone)
	end,
}
modules.BuyText = {}
modules.ScreenColors = { list = setmetatable({}, {
	__index = function()
		return "#ffffff"
	end,
}) }
local folder: any = {}
function folder.WaitForChild(_: any, name: string): any
	return if name == "Shared" then folder else name
end
local OfferCard = luau.load(luau.compile(fs.readFile("src/client/OfferCard.luau")), {
	debugName = "OfferCard",
	environment = {
		script = { Parent = folder },
		game = {
			GetService = function(_, name: string)
				return if name == "ReplicatedStorage" then folder else anything
			end,
		},
		require = function(name: string)
			return modules[name]
		end,
		Instance = { new = make },
		Enum = roblox.Enum,
		Color3 = roblox.Color3,
		UDim = roblox.UDim,
		UDim2 = roblox.UDim2,
		Vector2 = roblox.Vector2,
	},
})()

local card = OfferCard.create(make("Frame"), 1)
card.setPrice("100", "Robux")
card.setBest(true)
local isBestSeen = false
for _, label in texts do
	isBestSeen = isBestSeen or label.Text == "BEST"
	local plate = label.Parent
	while plate do
		assert(
			(plate.BackgroundTransparency or 0) == 1 or label.ZIndex >= plate.ZIndex,
			`"{label.Text}" lies behind its own plate {plate.Name}`
		)
		plate = plate.Parent
	end
end
assert(isBestSeen, "The best offer doesn't say so")

-- On a Galaxy A06 turned back onto its side, a crate's three offers are 64 by 90. "GOOD", "BETTER" and "10 CRATES" were 17
-- high in a line of 13.5, and the ribbon with -23% reached into the price (Danny's agent, 2026-12-28).
isPhone = true
local FOOT_SHARE, RIBBON, FLAT = 0.235, 44, 19
for _, case in { { 64, 90 }, { 78, 107 }, { 83, 107 }, { 100, 130 }, { 167, 237 } } do
	size = roblox.Vector2.new(case[1], case[2])
	for _, offer in { { "BETTER", "11%" }, { "10 CRATES", "23%" } } do
		local isBest = offer[1] == "10 CRATES"
		local one = OfferCard.create(make("Frame"), 1)
		one.setBest(isBest)
		one.name.Text = offer[1]
		one.setPrice("69", "Robux")
		one.setSticker("SAVE", offer[2])
		local where = `"{offer[1]}" on a card of {case[1]} by {case[2]}`
		local label = one.name
		local top = label.Position.Y.Scale * case[2] + label.Position.Y.Offset
		local high = label.Size.Y.Scale * case[2] + label.Size.Y.Offset
		assert(high >= label.TextSize, `{where} is {label.TextSize} high in a line of {high}`)
		local sticker: any = nil
		for _, other in texts do
			sticker = if other.Text == `-{offer[2]}` then other else sticker
		end
		local corner = sticker.Parent
		local from = corner.Position.Y.Scale * case[2] + corner.Position.Y.Offset
		local ends = from + (if tag == "flat" then FLAT else RIBBON)
		assert(ends <= case[2] * (1 - FOOT_SHARE), `The discount of {where} ends {ends} down, in the price`)
		if case[1] < 3 * RIBBON then
			assert(from >= top + high, `The discount lies on {where}`)
		end
		-- The ribbon of the design stays wherever it fits.
		assert(tag == (if case[1] == 64 then "flat" else "ribbon"), `{where} has a {tag} tag`)
	end
end
print("ok: every word on an offer's card lies on top of its plate, and no discount covers a name or a price")
