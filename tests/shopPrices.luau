-- What a player reads about prices in the shop. The real Featured tab, Black Market tab and buy button run here against
-- stand-ins for Roblox.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local BlackMarket = require("../src/shared/BlackMarket")
local BuyText = require("../src/shared/BuyText")
local Parts = require("../src/shared/Parts")
local TextPx = require("../src/shared/TextPx")

-- A stand-in for anything on the screen. It takes every property and remembers who listens to a press.
local function thing(): any
	local made: any = { AbsolutePosition = { X = 0, Y = 0 }, AbsoluteSize = { X = 360, Y = 700 } }
	made.Activated = {
		Connect = function(_, run)
			made.press = run
		end,
	}
	made.GetAttributeChangedSignal = function()
		return { Connect = function() end }
	end
	made.GetPropertyChangedSignal = made.GetAttributeChangedSignal
	made.FindFirstChild = function() end
	made.FindFirstChildOfClass = made.FindFirstChild
	made.GetDescendants = function()
		return {}
	end
	-- Arithmetic on sizes and places gives another stand-in.
	local function another()
		return thing()
	end
	return setmetatable(made, { __add = another, __sub = another })
end

local color = {
	ToHex = function()
		return "ffffff"
	end,
	Lerp = function(self)
		return self
	end,
}
local red = {
	ToHex = function()
		return "ff0000"
	end,
}

-- What the player has, and what stands on the screen.
local scrap = 100
local labels: { any }, buttons: { any }, cards: { any } = {}, {}, {}
local prices: { any } = {}
local info = thing()
local tracked: { string } = {}
local asked: { { n: number, id: string? } } = {}
local waiting: { [number]: boolean } = {}
local deals: { any } = {}

local offer: BlackMarket.Offer = { id = "SiegeScattergun", price = 1334, normal = 2000 } :: any
assert(Parts.list[offer.id], "The test's part is gone")
local bought: { [string]: number } = {}

local Ui = {
	colors = setmetatable({ short = red }, {
		__index = function()
			return color
		end,
	}),
	fonts = setmetatable({}, {
		__index = function()
			return {}
		end,
	}),
	gradeColor = function()
		return color
	end,
	gradeText = function()
		return color
	end,
	label = function()
		local label = thing()
		label.Text, label.TextColor3, label.Size = "", color, { Y = { Offset = 20 } }
		table.insert(labels, label)
		return label
	end,
	button = function()
		local button = thing()
		button.Size = { X = { Offset = 200 } }
		table.insert(buttons, button)
		return button
	end,
	item = function()
		local card = {
			button = thing(),
			view = thing(),
			name = thing(),
			detail = thing(),
			tag = thing(),
			stripe = thing(),
			price = "",
		}
		table.insert(cards, card)
		return card
	end,
	card = function()
		return info, thing()
	end,
	setPrice = function(card, text: string)
		card.price = text
	end,
	scrap = function()
		return scrap
	end,
	pick = function(_, phone: number)
		return phone
	end,
	text = function(design: number, phone: number?)
		return TextPx.size(design, true, phone)
	end,
	headline = function(name: string)
		return name
	end,
	brief = function()
		return ""
	end,
	clock = function()
		return ""
	end,
	textWidth = function()
		return 100
	end,
}
for _, name in
	{
		"panel",
		"art",
		"view",
		"cards",
		"list",
		"section",
		"stroke",
		"pad",
		"tint",
		"tintBuy",
		"grade",
		"pickItem",
		"dealTag",
		"countTag",
		"dealPlate",
		"countPlate",
		"paintArt",
		"glow",
		"writePrice",
	}
do
	(Ui :: any)[name] = (Ui :: any)[name] or thing
end

local nothing = function() end
local function anything(): any
	return setmetatable({}, {
		__index = function()
			return thing
		end,
	})
end
local player = thing()
player.GetAttribute = function() end
local ask = {
	IsA = function()
		return true
	end,
	InvokeServer = function(_, id: string?)
		table.insert(asked, { n = #asked, id = id })
		return true, { offer }, bought, 1000, deals
	end,
}
local function named()
	return {
		WaitForChild = function(_, name: string)
			return name
		end,
	}
end
local services: { [string]: any } = {
	Players = { LocalPlayer = player },
	ReplicatedStorage = {
		WaitForChild = function(_, name: string)
			return if name == "Shared" then named() else ask
		end,
	},
}
local stubs: { [string]: any } = {
	ShopUi = Ui,
	HangarMenu = {
		create = function()
			local panel = thing()
			return {
				panel = panel,
				toggle = { Destroy = nothing },
				close = thing(),
				show = nothing,
				hide = nothing,
				update = nothing,
				isShown = function()
					return true
				end,
			}
		end,
		addTab = nothing,
		open = nothing,
		markNew = nothing,
	},
	Pad = { onBack = nothing },
	Track = {
		item = nothing,
		short = function(id: string)
			table.insert(tracked, id)
		end,
	},
	PartSheet = {
		row = function()
			return { show = nothing }
		end,
	},
	PartPreview = anything(),
	OfferMotion = setmetatable({ FIRST = 0, BETWEEN = 0, PRICE_AT = 0 }, {
		__index = function()
			return thing
		end,
	}),
	BuyButton = anything(),
	RevealScreen = anything(),
	RobuxPrices = {
		get = function() end,
		isWaiting = function(product: number)
			return waiting[product] == true
		end,
		without = function(product: number?)
			return if product and waiting[product] then "LOADING PRICE" else "COMING SOON"
		end,
	},
	TvScale = {
		size = function()
			return { X = 360, Y = 700 }
		end,
		limit = nothing,
	},
}

-- A size in pixels, whose parts a screen reads back.
local function offsets(x: number, y: number): any
	local size = thing()
	size.X, size.Y = { Offset = x }, { Offset = y }
	return size
end

local function load(file: string, own: { [string]: any }): any
	local run
	local screen = luau.load(fs.readFile(`src/client/{file}.luau`), {
		environment = {
			game = {
				GetService = function(_, name: string)
					return services[name]
				end,
			},
			script = { Parent = named() },
			require = function(name: string): any
				return own[name] or stubs[name] or (require :: any)(`../src/shared/{name}`)
			end,
			task = {
				spawn = function(f, ...)
					f(...)
				end,
				wait = function()
					coroutine.yield()
				end,
			},
			Instance = { new = thing },
			UDim2 = { new = thing, fromOffset = offsets, fromScale = thing },
			UDim = { new = thing },
			Vector2 = { new = thing, zero = { X = 0, Y = 0 } },
			Color3 = {
				new = function()
					return color
				end,
			},
			ColorSequence = { new = thing },
			ColorSequenceKeypoint = { new = thing },
			Enum = setmetatable({}, {
				__index = function()
					return setmetatable({}, {
						__index = function()
							return {}
						end,
					})
				end,
			}),
		},
	})()
	run = coroutine.create(screen.start)
	assert(coroutine.resume(run))
	return {
		screen = screen,
		draw = function()
			assert(coroutine.resume(run))
		end,
	}
end

local function reads(words: string): boolean
	for _, label in labels do
		if label.Text and string.find(label.Text, words, 1, true) then
			return true
		end
	end
	return info.Text ~= nil and string.find(info.Text, words, 1, true) ~= nil
end
local function buys(): number
	local count = 0
	for _, question in asked do
		if question.id then
			count += 1
		end
	end
	return count
end

-- The Black Market: one offer of 1,334 Scrap, and the player has 100.
deals = { { id = offer.id, product = 1, normal = 2 } }
waiting[1] = true
local market = load("MarketScreen", {})
local buy = buttons[1]
cards[1].button.press()
assert(reads("You need 1,234 more Scrap."), "The market page doesn't say how much Scrap is missing")
assert(buy.Text == "BUY FOR 1,334 SCRAP", `The market's button says {buy.Text}`)
buy.press()
assert(buys() == 0, "A buy that must fail was sent from the market page")
assert(tracked[1] == offer.id and reads("You need 1,234 more Scrap."), "A press on the grey button says nothing")
-- The first Robux card's price is on its way, and the other four have no deal.
local robux = cards[BlackMarket.SCRAP_OFFERS + 1]
assert(string.find(robux.price, "LOADING PRICE", 1, true), "A price on its way reads as coming soon")
assert(string.find(cards[BlackMarket.SCRAP_OFFERS + 2].price, "COMING SOON", 1, true))
waiting[1] = false
market.draw()
assert(string.find(robux.price, "COMING SOON", 1, true), "A product that isn't for sale still loads")

-- Enough Scrap: nothing is missing, and the press buys.
scrap = 2000
market.draw()
assert(not reads("more Scrap"), "A player who can pay is told to get more")
buy.press()
assert(buys() == 1, "The buy button bought nothing")

-- A deal this player bought isn't sold out for everyone.
bought[offer.id] = 1
market.draw()
assert(cards[1].tag.Text == "BOUGHT", `A bought deal says {cards[1].tag.Text}`)
bought[offer.id] = nil

-- The Featured tab, with the same deal.
scrap = 100
labels, buttons, cards, asked, tracked = {}, {}, {}, {}, {}
local sent = 0
local featured = load("FeaturedScreen", {
	MarketScreen = {
		today = function()
			return { offer }, bought, 1000
		end,
		buy = function()
			sent += 1
			return true
		end,
	},
})
assert(reads("You need 1,234 more Scrap."), "Featured's deal doesn't say how much Scrap is missing")
buttons[1].press()
assert(sent == 0 and tracked[1] == offer.id, "A buy that must fail was sent from Featured")
assert(reads("You need 1,234 more Scrap."))
scrap = 2000
featured.draw()
assert(not reads("more Scrap"), "Featured tells a player who can pay to get more")
buttons[1].press()
assert(sent == 1, "Featured's button bought nothing")

-- A buy button as the season's "+1 LEVEL" has it on a small phone: 83 by 44, with text of 18.
local texts: { any } = {}
local hasNut = true
local pressed = 0
local Buy = luau.load(fs.readFile("src/client/BuyButton.luau"), {
	environment = {
		game = {
			GetService = function(_, name: string)
				return if name == "ReplicatedStorage"
					then services.ReplicatedStorage
					else {
						Create = function()
							return { Play = nothing }
						end,
					}
			end,
		},
		script = { Parent = named() },
		require = function(name: string): any
			local own: { [string]: any } = {
				Ui = {
					label = function()
						local label = thing()
						table.insert(texts, label)
						return label
					end,
					stroke = nothing,
				},
				HoverFlip = anything(),
				OfferMotion = anything(),
				UiSparks = {
					bed = function(parent)
						return parent
					end,
					press = function()
						pressed += 1
					end,
				},
				UiImages = {
					icon = function()
						return hasNut and "nut" or nil
					end,
				},
				TvScale = {
					size = function(button)
						return button.AbsoluteSize
					end,
				},
			}
			return own[name] or (require :: any)(`../src/shared/{name}`)
		end,
		Instance = { new = thing },
		TweenInfo = { new = thing },
		UDim2 = {
			new = thing,
			fromOffset = thing,
			fromScale = thing,
		},
		UDim = { new = thing },
		Vector2 = { new = thing },
		Color3 = { new = thing, fromHex = thing },
		Font = { new = thing, fromEnum = thing },
		Enum = setmetatable({}, {
			__index = function()
				return setmetatable({}, {
					__index = function()
						return {}
					end,
				})
			end,
		}),
	},
})()
-- The words over the price, the words beside it and the price.
local function wear(text: string, width: number, mode: string?): (any, any, any)
	texts = {}
	local button = thing()
	button.Text, button.TextSize = text, 18
	button.AbsoluteSize = { X = width, Y = 44 }
	button.GetChildren = function()
		return {}
	end
	button.Destroying = button.GetAttributeChangedSignal()
	for _, name in { "MouseButton1Down", "MouseButton1Up", "MouseLeave" } do
		button[name] = button.GetAttributeChangedSignal()
	end
	Buy.wear(button, mode or "Can")
	return texts[1], texts[2], texts[3]
end
-- Letters of 12 give digits a kid can read, and the price stays the biggest thing.
local over, beside, price = wear(`+1 LEVEL {BuyText.ROBUX} 99`, 83)
assert(over.Visible and over.Text == "+1 LEVEL", "The words don't get a line of their own on a narrow button")
assert(not beside.Visible, "The words stand on the button twice")
assert(over.TextSize >= TextPx.size(12, false), `The words are only {over.TextSize}`)
assert(price.TextSize > over.TextSize, "The price isn't the biggest thing on the button")
-- Where both fit beside each other, they stay on one line, with words as big.
over, beside, price = wear(`BUY FOR {BuyText.ROBUX} 99`, 320)
assert(not over.Visible and beside.Visible and beside.TextSize == TextPx.size(12, false))

-- Justin asked on 2027-01-02 for buy buttons that match. Scrap is a nut and a number on every one, never also the word.
over, beside, price = wear("BUY FOR 1,600 SCRAP", 320)
assert(beside.Text == "BUY" and price.Text == "1,600", `A price in Scrap reads "{price.Text}"`)
over, beside, price = wear("BUY FOR 1,600 SCRAP", 320, "Short")
assert(price.Text == "1,600 🔒", `A price the player can't pay reads "{price.Text}"`)
texts = {}
local tag = Buy.tag(thing(), 4, 1)
tag.show({ words = "", price = "1,600", currency = "Scrap" }, 18, false)
assert(texts[3].Text == "1,600" and not texts[2].Visible, "A card writes its price another way than a button")
tag.show({ words = "", price = "1,600", currency = "Scrap" }, 18, true)
assert(texts[3].Text == "1,600 🔒", "A card marks a price that can't be paid another way than a button")
-- Justin picked sparks for BUY on 2027-01-02. They only fly where the press can buy something.
local function sparks(text: string, mode: string?): number
	pressed = 0
	local button = thing()
	button.Text, button.TextSize, button.AbsoluteSize = text, 18, { X = 320, Y = 44 }
	button.GetChildren = function()
		return {}
	end
	button.Destroying = button.GetAttributeChangedSignal()
	for _, name in { "MouseButton1Down", "MouseButton1Up", "MouseLeave" } do
		button[name] = button.GetAttributeChangedSignal()
	end
	Buy.wear(button, mode or "Can")
	button.press()
	return pressed
end
assert(sparks("BUY FOR 1,600 SCRAP") == 1, "BUY has no sparks")
assert(sparks("BUY FOR 1,600 SCRAP", "Short") == 0, "Sparks fly for a buy that fails")
assert(sparks("FIGHT") == 0, "Sparks fly from a button that sells nothing")
-- Without its picture, the word says what the number is.
hasNut = false
over, beside, price = wear("BUY FOR 1,600 SCRAP", 320)
assert(string.find(price.Text, "SCRAP", 1, true), "A price without the nut doesn't say what it costs")
print("ok: prices say what is missing, what was bought and what is still loading")
