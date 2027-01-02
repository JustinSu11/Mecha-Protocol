--!strict
-- Runs the real Parts tab of the shop with a server that answers late. A part's page shows that part's own count, also
-- when the player went on to another part before the answer arrived.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local PartPrices = require("../src/shared/PartPrices")
local TextPx = require("../src/shared/TextPx")
local TouchSize = require("../src/shared/TouchSize")

-- A stand-in for anything on the screen. It takes every property and remembers who listens to a press.
local function thing(): any
	local made: any = { AbsolutePosition = { X = 0, Y = 0 }, AbsoluteSize = { X = 1000, Y = 800 } }
	made.AbsoluteCanvasSize, made.CanvasPosition = { X = 0, Y = 0 }, { X = 0, Y = 0 }
	made.Activated = {
		Connect = function(_, run)
			made.press = run
		end,
	}
	made.GetAttributeChangedSignal = function()
		return { Connect = function() end }
	end
	made.GetPropertyChangedSignal = made.GetAttributeChangedSignal
	return made
end
local color = {
	ToHex = function()
		return "ffffff"
	end,
}

local buttons: { any } = {}
local cards: { any } = {}
local info = thing()
local back: () -> () = function() end
local revealed: { { string } } = {}
local later: { () -> () }, nextFrame: { () -> () } = {}, {}
local tabs: { [string]: (item: string?) -> () } = {}
-- What the row with the buy button says, under the part's numbers.
local said: string? = nil
-- How much Scrap the player has, and what the buy button was seen doing.
local scrap = 0
local beats, shorts = 0, 0
local panel = thing()
local landed: any = nil
-- Each question the server hasn't answered yet.
local asked: { { action: string, id: string, run: thread } } = {}

local Ui = {
	colors = setmetatable({}, {
		__index = function()
			return color
		end,
	}),
	gradeColor = function()
		return color
	end,
	gradeText = function()
		return color
	end,
	stand = function()
		return { view = thing(), paint = function() end, turn = function() end }
	end,
	card = function(_, order: number)
		return if order == 14 then info else thing(), thing()
	end,
	stat = function()
		return { frame = thing(), name = thing(), value = thing(), bar = { set = function() end } }
	end,
	button = function()
		local button = thing()
		table.insert(buttons, button)
		return button
	end,
	item = function()
		local card = { button = thing(), view = thing(), name = thing(), detail = thing() }
		table.insert(cards, card)
		return card
	end,
	grid = thing,
	cards = thing,
	list = thing,
	flat = function() end,
	tint = function() end,
	tintBuy = function() end,
	grade = function() end,
	setPrice = function() end,
	scrap = function()
		return scrap
	end,
	-- The sizes of a PC.
	tall = function(pixels: number)
		return TouchSize.button(pixels, false)
	end,
	pick = function(pc: number)
		return pc
	end,
	headline = function(name: string)
		return name
	end,
	text = function(design: number, phone: number?)
		return TextPx.size(design, false, phone)
	end,
}
local nothing = function() end
local stubs: { [string]: any } = {
	ShopUi = Ui,
	HangarMenu = {
		create = function()
			return {
				panel = panel,
				side = thing(),
				actions = thing(),
				toggle = thing(),
				close = thing(),
				show = nothing,
				hide = nothing,
				split = nothing,
				update = nothing,
				isShown = function()
					return true
				end,
			}
		end,
		addTab = function(_, name: string, open)
			tabs[name] = open
		end,
		open = nothing,
	},
	Pad = {
		onBack = function(_, run)
			back = run
		end,
		-- Roblox scrolls down to a selected card by where it was drawn last, when the list was at its top.
		select = function(button)
			landed = button
			panel.CanvasPosition = { X = 0, Y = panel.CanvasPosition.Y + 2380 }
		end,
	},
	Track = {
		item = nothing,
		from = nothing,
		short = function()
			shorts += 1
		end,
	},
	BuyButton = {
		beat = function()
			beats += 1
		end,
	},
	PartSheet = {
		head = function()
			return { frame = thing(), bars = thing(), show = nothing }
		end,
		row = function()
			return {
				frame = thing(),
				show = function(_, words: string?)
					said = words
				end,
			}
		end,
	},
	-- No mech in the dock, so nothing to compare with.
	LookPage = { load = nothing },
	PartPreview = { part = nothing, clear = nothing },
	RevealScreen = {
		show = function(parts: { string })
			table.insert(revealed, parts)
		end,
	},
	RobuxPrices = {
		get = nothing,
		without = function()
			return "COMING SOON"
		end,
	},
	TvScale = {
		size = function()
			return { X = 1000, Y = 800 }
		end,
		now = function()
			return 1
		end,
	},
}
local trade = {
	IsA = function()
		return true
	end,
	InvokeServer = function(_, action: string, id: string)
		table.insert(asked, { action = action, id = id, run = coroutine.running() })
		return coroutine.yield()
	end,
}
local player = thing()
player.GetAttribute = function() end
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
			return if name == "Shared" then named() else trade
		end,
	},
	GuiService = {},
	RunService = { PreRender = { Connect = nothing } },
}
-- What time it is, in seconds.
local clock = 100
stubs.PressTwice = luau.load(fs.readFile("src/client/PressTwice.luau"), {
	environment = { os = {
		clock = function()
			return clock
		end,
	} },
})()
local screen = luau.load(fs.readFile("src/client/StoreScreen.luau"), {
	environment = {
		game = {
			GetService = function(_, name: string)
				return services[name]
			end,
		},
		script = { Parent = named() },
		require = function(name: string): any
			return stubs[name] or (require :: any)(`../src/shared/{name}`)
		end,
		task = {
			spawn = function(run, ...)
				run(...)
			end,
			wait = function()
				coroutine.yield()
			end,
			delay = function(after: number, run)
				table.insert(if after == 0 then nextFrame else later, run)
			end,
		},
		Instance = { new = thing },
		UDim2 = { new = thing, fromOffset = thing, fromScale = thing },
		Vector2 = { zero = { X = 0, Y = 0 } },
		Enum = setmetatable({}, {
			__index = function()
				return setmetatable({}, {
					__index = function()
						return {}
					end,
				})
			end,
		}),
		workspace = thing(),
	},
})()

-- Runs something a player does, in a thread of its own as Roblox does.
local function does(run: (...any) -> ...any)
	assert(coroutine.resume(coroutine.create(run)))
end
local drawing = coroutine.create(screen.start)
assert(coroutine.resume(drawing))
assert(#cards > 1, "No cards to pick from")

-- The server's answer arrives, and then the screen draws itself again, as it does every moment.
local function answer(worked: boolean, have: number, spare: number)
	local question = assert(table.remove(asked, 1), "Nothing was asked")
	assert(coroutine.resume(question.run, worked, have, spare))
	assert(coroutine.resume(drawing))
end
local function sellButton(): any
	for _, button in buttons do
		if button.Visible and button.Text and string.find(button.Text, "SELL") then
			return button
		end
	end
	return nil
end

-- Part A, BACK before the answer, then part B. A's answer arrives on B's page.
does(cards[1].button.press)
local first = asked[1].id
does(back)
does(cards[2].button.press)
answer(true, 7, 3)
assert(string.find(info.Text, "You have 0", 1, true), "Part B shows part A's count")
assert(not sellButton(), "Part B offers to sell part A's spare")
assert(#asked == 1 and asked[1].id ~= first and asked[1].action == "look", "Part B's count was never asked for")
answer(true, 2, 1)
assert(string.find(info.Text, "You have 2</b> (1 spare)", 1, true), "Part B's own count never showed")
assert(sellButton(), "Part B's spare can't be sold")

-- SELL asks on the same button first. A double tap is one press, and the question goes away by itself.
local function pressSell()
	does(sellButton().press)
	assert(coroutine.resume(drawing))
end
pressSell()
assert(#asked == 0 and sellButton().Text == "PRESS AGAIN TO SELL ONE", "One press sold a part")
clock += 0.1
pressSell()
assert(#asked == 0, "A double tap sold a part")
clock += 10
assert(coroutine.resume(drawing))
assert(string.find(sellButton().Text, "SELL A SPARE", 1, true), "The button still waits for a second press")
pressSell()
assert(#asked == 0, "A press long after the first one sold a part")
clock += 1
pressSell()
assert(#asked == 1 and asked[1].action == "sell" and asked[1].id ~= first, "The second press sold nothing")
-- That was the second copy. The one that is left isn't for sale, though it is on no mech.
answer(true, 1, 1)
assert(not sellButton(), "The only copy can be sold")
assert(string.find(info.Text, "You have 1</b> (0 spare)", 1, true), "The only copy is called spare")
-- The first press on one part doesn't count for the next one.
does(back)
does(cards[1].button.press)
answer(true, 3, 3)
pressSell()
does(back)
does(cards[2].button.press)
answer(true, 3, 3)
clock += 1
pressSell()
assert(#asked == 0 and sellButton().Text == "PRESS AGAIN TO SELL ONE", "A press on part A sold part B")

-- A look the server refuses, because two came too close together, says nothing about Scrap and is asked again.
does(back)
does(cards[1].button.press)
answer(false, 0, 0)
assert(not string.find(info.Text, "didn't work"), "Only looking at a part showed an error")
assert(#later == 1, "A refused look was never asked again")
does(later[1])
answer(true, 5, 0)
assert(string.find(info.Text, "You have 5", 1, true))

-- A part bought just before going back is still shown, and its count stays off the next page.
does(back)
does(cards[1].button.press)
answer(true, 0, 0)
-- The first button on the page is MORE INFO, under the part's short text.
local buy = buttons[2]
-- Without the Scrap the page says how much is missing before any press, and a press sends nothing.
local cost = assert(PartPrices.buy(first), "The first part isn't sold for Scrap")
scrap = cost - 120
assert(coroutine.resume(drawing))
assert(said == "You need 120 more Scrap.", `The page says "{said}" to a player who is 120 Scrap short`)
does(buy.press)
assert(
	#asked == 0 and shorts == 1 and beats == 1,
	"A press without the Scrap went to the server, or did nothing at all"
)
assert(said == "You need 120 more Scrap.")
scrap = cost
assert(coroutine.resume(drawing))
assert(said == nil, "A player with the Scrap is told that some is missing")
scrap = 1000000
does(buy.press)
assert(#asked == 1 and asked[1].action == "buy", "The BUY button asked nothing")
does(back)
does(cards[2].button.press)
answer(true, 1, 0)
assert(#revealed == 1 and revealed[1][1] == first, "The bought part was never shown")
assert(string.find(info.Text, "You have 0", 1, true) and said == nil, "B shows A's purchase")

-- A part's page opens from anywhere by its id, as from the goal in the hangar.
answer(true, 1, 0)
does(back)
does(function()
	tabs.Parts("SalvageCannon")
end)
assert(#asked == 1 and asked[1].action == "look" and asked[1].id == "SalvageCannon", "The part's page didn't open")
answer(true, 4, 0)
assert(string.find(info.Text, "You have 4", 1, true))

-- BACK goes to where the list was, and not to its top: a list can be 40 screens long.
does(back)
table.clear(nextFrame)
panel.CanvasPosition = { X = 0, Y = 2400 }
does(cards[2].button.press)
assert(panel.CanvasPosition.Y == 0, "A part's page opens scrolled down")
answer(true, 1, 0)
does(back)
-- The list is only long enough again in the next frame.
panel.CanvasPosition = { X = 0, Y = 0 }
does(nextFrame[1])
assert(panel.CanvasPosition.Y == 2400, "BACK lost the player's place in the list")
assert(landed == cards[2].button, "With a controller BACK doesn't go to the card of the part that was open")
print("ok: each part's page shows its own count, also with late answers")
