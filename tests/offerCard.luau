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
		outline = nothing,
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
			return roblox.Vector2.new(180, 240)
		end,
	},
	Ui = {
		text = function(size: number): number
			return size
		end,
	},
}
for _, name in { "OfferFit", "TextPx" } do
	modules[name] = luau.load(luau.compile(fs.readFile(`src/shared/{name}.luau`)), { debugName = name })()
end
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
print("ok: every word on an offer's card lies on top of its plate")
