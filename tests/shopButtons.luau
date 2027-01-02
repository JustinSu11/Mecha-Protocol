--!strict
-- What the shop's buttons say and do (2027-01-01): a card with words instead of a price buys nothing, a price that is on
-- its way says so and then fills in, and a purchase the server refused says so, but closing Roblox's window doesn't. The
-- real screens run here against stand-ins.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local Products = require("../src/shared/Products")
local Purchases = require("../src/shared/Purchases")
local Season = require("../src/shared/Season")

local function nothing() end

-- Something that answers everything with more of itself. What was set stays.
local function thing(fields: any?): any
	local values: any = fields or {}
	local proxy: any = newproxy(true)
	local meta = getmetatable(proxy)
	function meta.__index(_, key)
		if values[key] == nil then
			values[key] = thing()
		end
		return values[key]
	end
	-- A list of children or swatches from a stand-in is empty.
	function meta.__iter()
		return next, {}
	end
	function meta.__newindex(_, key, value)
		values[key] = value
	end
	function meta.__call()
		return thing()
	end
	meta.__add, meta.__sub, meta.__mul, meta.__div = meta.__call, meta.__call, meta.__call, meta.__call
	return proxy
end

local function button(fields: any?): any
	local values: any = fields or {}
	local press: () -> () = nothing
	values.Activated = {
		Connect = function(_, run)
			press = run
		end,
	}
	values.GetChildren = function()
		return {}
	end
	values.press = function()
		press()
	end
	return thing(values)
end

-- What the server answers to BuyProduct, and what was asked of it.
local opens, asked = true, {} :: { number }
local buyProduct = {
	IsA = function()
		return true
	end,
	InvokeServer = function(_, product: number)
		table.insert(asked, product)
		return opens
	end,
}

-- The real price reader, against a Roblox that answers only once `isDown` is false.
local clock, isDown = 0, false
local RobuxPrices = luau.load(luau.compile(fs.readFile("src/client/RobuxPrices.luau")), {
	environment = setmetatable({
		game = {
			GetService = function()
				return {
					GetProductInfoAsync = function()
						assert(not isDown, "Roblox didn't answer")
						return { IsForSale = true, PriceInRobux = 49 }
					end,
				}
			end,
		},
		Enum = { InfoType = { Product = 1 } },
		os = {
			clock = function()
				return clock
			end,
		},
		task = {
			spawn = function(run)
				run()
			end,
		},
	}, { __index = getfenv() }),
})()

local attributes: { [string]: any } = {}
local player = {
	UserId = 1,
	GetAttribute = function(_, name: string)
		return attributes[name]
	end,
	GetAttributeChangedSignal = function()
		return thing()
	end,
}
local board: { [string]: number } = {}

local function same(size: number)
	return size
end
local function ui(extra: { [string]: any }?): any
	local fields: { [string]: any } = { pick = same, tall = same, text = same, HEADER_HEIGHT = 48 }
	local function none()
		return 0
	end
	fields.textWidth, fields.leastTabs = none, none
	fields.button = function(_, words: string)
		return button({ Text = words })
	end
	for key, value in extra or {} do
		fields[key] = value
	end
	return thing(fields)
end

local function load(name: string, modules: { [string]: any }): (any, () -> ())
	local waiting: { thread } = {}
	local services: { [string]: any } = {
		Players = {
			LocalPlayer = player,
			GetPlayers = function()
				return {}
			end,
		},
		ReplicatedStorage = {
			WaitForChild = function(_, child: string): any
				return if child == "Shared"
					then {
						WaitForChild = function(_, module)
							return module
						end,
					}
					else buyProduct
			end,
			FindFirstChild = function(_, child: string): any
				return if child == "BuyProduct"
					then buyProduct
					else {
						GetAttribute = function(_, id)
							return board[id]
						end,
					}
			end,
			GetAttribute = nothing,
		},
		UserInputService = thing({
			GetFocusedTextBox = nothing,
		}),
	}
	local module = luau.load(luau.compile(fs.readFile(`src/client/{name}.luau`)), {
		debugName = name,
		environment = setmetatable({
			game = {
				GetService = function(_, service: string)
					return services[service] or thing()
				end,
			},
			script = {
				Parent = {
					WaitForChild = function(_, child)
						return child
					end,
				},
			},
			require = function(wanted: string): any
				return modules[wanted] or (require :: any)(`../src/shared/{wanted}`)
			end,
			Instance = {
				new = function()
					return button()
				end,
			},
			workspace = thing({
				GetServerTimeNow = function()
					return 0
				end,
			}),
			Enum = thing(),
			UDim = thing(),
			UDim2 = thing(),
			Vector2 = thing({
				new = function(x: number, y: number)
					return thing({ X = x, Y = y })
				end,
				zero = { X = 0, Y = 0 },
			}),
			Vector3 = thing(),
			CFrame = thing(),
			RaycastParams = thing(),
			ColorSequence = thing(),
			Color3 = thing(),
			task = {
				spawn = function(run, ...)
					coroutine.resume(coroutine.create(run), ...)
				end,
				delay = function(after: number, run)
					if after == 0 then
						table.insert(waiting, coroutine.create(run))
					end
				end,
				defer = nothing,
				wait = function()
					table.insert(waiting, coroutine.running())
					coroutine.yield()
				end,
			},
		}, { __index = getfenv() }),
	})()
	local main = coroutine.create(function()
		if module.start then
			module.start()
		end
	end)
	local ok, problem = coroutine.resume(main)
	assert(ok, problem)
	-- One more round of the screen's loop, a second later.
	return module,
		function()
			clock += 40
			local again = table.clone(waiting)
			table.clear(waiting)
			for _, thread in again do
				local fine, why = coroutine.resume(thread)
				assert(fine, why)
			end
		end
end

local opener: (item: string?) -> () = nothing
local function menus(): any
	local menu = {
		panel = thing({ AbsoluteWindowSize = { X = 1000, Y = 600 } }),
		side = thing(),
		actions = thing(),
		toggle = button(),
		close = button(),
		window = {
			body = thing(),
			frame = thing(),
			header = thing(),
			title = thing({ Position = { X = { Offset = 0 } } }),
			close = button(),
		},
		isShown = function()
			return true
		end,
		canOpen = function()
			return true
		end,
		show = nothing,
		hide = nothing,
		split = nothing,
		update = nothing,
	}
	return {
		create = function()
			return menu
		end,
		addTab = function(_, _, open)
			opener = open
		end,
		open = nothing,
	}
end
local scale = {
	size = function()
		return { X = 1000, Y = 800 }
	end,
	now = function()
		return 1
	end,
	limit = nothing,
}

-- The Extras tab.
local cards: { any } = {}
local function offerCard(name: string): any
	local card: any
	card = {
		button = button(),
		view = thing(),
		name = { Text = name },
		price = "",
		detail = "",
		setPrice = function(text: string)
			card.price = text
		end,
		setWords = function(text: string)
			card.price = text
		end,
		setDetail = function(text: string)
			card.detail = text
		end,
		setSticker = nothing,
		paint = nothing,
		footScale = thing(),
		starScale = thing(),
	}
	table.insert(cards, card)
	return card
end
local function card(name: string): any
	for _, each in cards do
		if string.find(each.name.Text, name, 1, true) then
			return each
		end
	end
	error(`no card {name}`)
end
local function press(name: string): number
	local before = #asked
	card(name).button.press()
	return #asked - before
end

attributes.PaletteMoltenSlag, attributes.PackWelder = nil, true
isDown = true
local extrasMenu = menus()
local _, extrasTick = load("ExtrasScreen", {
	RobuxPrices = RobuxPrices,
	HangarMenu = extrasMenu,
	ShopUi = ui(),
	TvScale = scale,
	OfferCard = {
		create = function()
			return offerCard("")
		end,
	},
	StarterCard = {
		create = function()
			return thing(), offerCard("STARTER")
		end,
	},
	OfferArt = thing({
		palette = function()
			return thing(), {}
		end,
	}),
	OfferMotion = thing(),
	LookStage = thing(),
	MechLooks = {
		pieces = function()
			return true
		end,
	},
	LookPage = {
		create = function()
			return { open = nothing, look = nothing, refresh = nothing, step = nothing }
		end,
		load = nothing,
	},
	Builder = thing(),
	KeyNames = thing(),
	Pad = thing(),
})

-- No price yet: the card says that it is loading, and fills it in by itself.
opener(nil)
local slot = card("MECH SLOT")
assert(slot.price == "LOADING PRICE", `A price on its way reads "{slot.price}"`)
assert(press("MECH SLOT") == 0, "A card that says LOADING PRICE asks to buy")
isDown = false
extrasTick()
extrasTick()
assert(slot.price == "49", `The price doesn't fill in, the card says "{slot.price}"`)

-- A card that wears words buys nothing, although Roblox has told a price for it.
for _, words in { { "WELDER", "YOURS" }, { "WHOLE SEASON", "SOON" }, { "SEASON + 10", "SOON" } } do
	assert(card(words[1]).price == words[2], `{words[1]} says "{card(words[1]).price}"`)
	assert(press(words[1]) == 0, `{words[1]} says {words[2]} and still asks to buy`)
end
local limited = card("MOLTEN SLAG")
board.MoltenSlag = 0
extrasTick()
assert(limited.price == "SOLD OUT" and press("MOLTEN SLAG") == 0, "A sold out palette still asks to buy")

-- A refused purchase says so on its card, until something else is pressed. A window that opened is no refusal,
-- also when the player closes it.
local said = "Not bought.\nTry again in a moment."
opens = false
assert(press("MECH SLOT") == 1)
extrasTick()
assert(slot.detail == said, `A refused buy says "{slot.detail}"`)
opens = true
press("OVERTIME")
extrasTick()
assert(slot.detail == "1 more saved mech", `The refusal stays: "{slot.detail}"`)
assert(card("OVERTIME").detail ~= said, "A window that opened reads as a refusal")

-- The XP boost isn't offered where it would give nothing. Scrap still is. See RobuxShop.
attributes.CanBuyCrates = false
extrasTick()
assert(card("SERVER XP").button.Visible == false, "The XP boost is offered where it does nothing")
assert(card("SERVER SCRAP").button.Visible ~= false)
attributes.CanBuyCrates = true
extrasTick()
assert(Season.START == nil and card("SERVER XP").button.Visible == true, "The XP boost is gone for everyone")

-- Colors the player already has turn into Scrap, and both packs that hold colors say so.
assert(Purchases.SCRAP_FOR_DOUBLE == 1600)
attributes.PackWelder = nil
extrasTick()
assert(not string.find(card("WELDER").detail, "1,600", 1, true), card("WELDER").detail)
attributes.PaletteFrostbite = 1
extrasTick()
assert(string.find(card("WELDER").detail, "Owned: 1,600 Scrap each", 1, true), card("WELDER").detail)
attributes.PaletteFrostbite = nil

-- Who comes for a mech slot sees its whole card with the price. On an upright phone the card is the third row, and it
-- grows with the window after the page opened.
local page, slotButton = extrasMenu.create().panel, slot.button
local function draw(shown: number, cardHeight: number)
	page.AbsolutePosition, page.AbsoluteSize = { X = 0, Y = 100 }, { X = 300, Y = shown }
	slotButton.AbsoluteSize = { X = 140, Y = cardHeight }
	slotButton.AbsolutePosition = { X = 0, Y = 100 + 2 * (cardHeight + 8) - page.CanvasPosition.Y }
end
opener("MechSlot")
for _, size in { { 440, 191 }, { 455, 191 }, { 468, 191 }, { 468, 217 }, { 468, 217 } } do
	draw(size[1], size[2])
	extrasTick()
end
draw(468, 217)
local cut = slotButton.AbsolutePosition.Y + 217 - (100 + 468)
assert(cut <= 0, `The mech slot's card ends {cut} pixels below the screen`)
assert(slotButton.AbsolutePosition.Y >= 100, "The mech slot's card starts above the screen")

local written: { any } = {}
local function says(words: string): boolean
	for _, label in written do
		if label.Text == words then
			return true
		end
	end
	return false
end
local function startStarter()
	table.clear(written)
	local StarterCard = load("StarterCard", {
		ShopUi = ui({
			label = function(_, words: string)
				local new = thing({ Text = words })
				table.insert(written, new)
				return new
			end,
		}),
		TvScale = scale,
		OfferCard = {
			create = function()
				return offerCard("")
			end,
		},
		OfferArt = thing(),
		OfferMotion = thing({ FIRST = 0, PRICE_AT = 0, BETWEEN = 0 }),
		PartPreview = thing(),
		UiImages = thing(),
	})
	StarterCard.create(thing({ AbsoluteWindowSize = { X = 1000, Y = 600 } }), 1, function()
		return false
	end)
end
startStarter()
assert(says("1 LAMP POST GUN") and says("2 LIFT LEGS") and says("12 WASTELAND COLORS"), "The pack's boxes are unclear")
attributes.PaletteWasteland = 1
startStarter()
assert(says("1,600 SCRAP (colors owned)"), "The pack still promises colors the player has")
attributes.PaletteWasteland = nil

-- The clan window: the price of a clan fills in by itself.
isDown, clock = true, 1000
local priceButton: any = nil
local clanPrices = luau.load(luau.compile(fs.readFile("src/client/RobuxPrices.luau")), {
	environment = setmetatable({
		game = {
			GetService = function()
				return {
					GetProductInfoAsync = function()
						assert(not isDown)
						return { IsForSale = true, PriceInRobux = 199 }
					end,
				}
			end,
		},
		Enum = { InfoType = { Product = 1 } },
		os = {
			clock = function()
				return clock
			end,
		},
		task = {
			spawn = function(run)
				run()
			end,
		},
	}, { __index = getfenv() }),
})()
assert(Products.offers("Clan", "")[1], "No clan product")
local toggled = menus()
local _, clanTick = load("ClanScreen", {
	RobuxPrices = clanPrices,
	HangarMenu = toggled,
	ShopUi = ui({
		button = function(_, words: string)
			local new = button({ Text = words })
			if words == "" then
				priceButton = new
			end
			return new
		end,
		tabs = function()
			return thing()
		end,
		panel = function()
			return button()
		end,
	}),
	TvScale = scale,
	KeyNames = thing(),
	Pad = thing(),
	ClanLink = {
		ask = function()
			return false, "Not now"
		end,
		invites = function()
			return {}
		end,
		setInvites = nothing,
		invitesChanged = thing(),
		start = nothing,
	},
	ClanAlert = { start = nothing },
	ClanPodium = thing(),
})
toggled.create().toggle.press()
clanTick()
assert(priceButton.Text == "Loading price", `A clan's price on its way reads "{priceButton.Text}"`)
isDown = false
clanTick()
clanTick()
assert(string.find(priceButton.Text, "199", 1, true), `The clan's price doesn't fill in: "{priceButton.Text}"`)

-- A look's page says that a price is on its way too, and why a press bought nothing.
isDown, clock = true, 2000
local lookPrices = luau.load(luau.compile(fs.readFile("src/client/RobuxPrices.luau")), {
	environment = setmetatable({
		game = {
			GetService = function()
				return {
					GetProductInfoAsync = function()
						error("Roblox didn't answer")
					end,
				}
			end,
		},
		Enum = { InfoType = { Product = 1 } },
		os = {
			clock = function()
				return clock
			end,
		},
		task = {
			spawn = function(run)
				run()
			end,
		},
	}, { __index = getfenv() }),
})()
local go: any, info: any = nil, thing()
local LookPage = load("LookPage", {
	RobuxPrices = lookPrices,
	HangarMenu = thing(),
	LookStage = thing(),
	Track = thing(),
	ShopUi = ui({
		button = function(parent: any, words: string)
			local new = button({ Text = words })
			if parent == toggled.create().actions then
				go = new
			end
			return new
		end,
		card = function()
			return info, thing()
		end,
		headline = function(words: string)
			return words
		end,
	}),
})
local page = LookPage.create(toggled.create(), 100, nothing)
local Looks = require("../src/shared/Looks")
lookPrices.get(Products.offers("Look", Looks.list[1].id)[1].product)
page.open(Looks.list[1])
page.refresh(nil, nil)
assert(go.Text == "LOADING PRICE", `The look's price on its way reads "{go.Text}"`)
page.refresh("99", said)
assert(string.find(info.Text, said, 1, true), "The look's page doesn't say that nothing was bought")
page.refresh("99", nil)
assert(not string.find(info.Text, said, 1, true), "The refusal stays on the look's page")

-- The season tab: its buttons buy only while they sell, and a refused purchase says so.
isDown, clock = false, 3000
local sold: { [string]: any } = {}
for key, value in Season do
	sold[key] = value
end
sold.isSold = function()
	return true
end
sold.on = function()
	return 1
end
local made: { any } = {}
local note: any = nil
local function find(words: string): any
	for _, each in made do
		if string.find(tostring(each.Text), words, 1, true) then
			return each
		end
	end
	error(`no button "{words}"`)
end
attributes = {}
local _, seasonTick = load("SeasonScreen", {
	Season = sold,
	RobuxPrices = RobuxPrices,
	HangarMenu = menus(),
	ShopUi = ui({
		button = function(_, words: string)
			local new = button({ Text = words })
			table.insert(made, new)
			return new
		end,
		label = function(_, words: string)
			local new = thing({ Text = words })
			if words == "" then
				-- The line beside the buttons is the only label that starts empty and then speaks of rewards.
				note = note or {}
				table.insert(note, new)
			end
			return new
		end,
	}),
	TvScale = scale,
	OfferMotion = thing({ FIRST = 0, PRICE_AT = 0, BETWEEN = 0 }),
	BuyButton = thing(),
	PartPreview = thing(),
	UiImages = thing(),
	Pad = thing(),
})
opener(nil)
seasonTick()
local function says(words: string): boolean
	for _, label in note do
		if label.Text == words then
			return true
		end
	end
	return false
end
-- Roblox answers the first question about each price at once.
seasonTick()
local pass = find("Get premium pass")
local refusal = "Not bought. Try again in a moment."
opens = false
local before = #asked
pass.press()
seasonTick()
assert(#asked == before + 1 and says(refusal), "A refused pass says nothing")
opener(nil)
seasonTick()
assert(not says(refusal), "The refusal is still there after the tab is opened again")
opens = true
pass.press()
seasonTick()
assert(not says(refusal), "A window that opened reads as a refusal")
attributes.SeasonPass, attributes.SeasonNumber = true, 1
seasonTick()
assert(pass.Text == "You have the pass", `The pass button says "{pass.Text}"`)
before = #asked
pass.press()
assert(#asked == before, "A button that says you have the pass asks to buy it")
print("ok: shop buttons say what they do")
