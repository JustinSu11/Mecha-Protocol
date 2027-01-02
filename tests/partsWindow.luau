-- Opening the parts window doesn't freeze the game, however many parts the player owns: the 3D pictures are built a few
-- each frame, and no more of them once the window closes or shows something else. Only the cards in view and one screen
-- further get theirs, and the further ones only once those in view have their meshes. On 2026-12-24, with all 536 kinds of part on the way at once, cards in view stayed empty for 20
-- seconds. The real InventoryScreen and CardPictures run here against stand-ins for Roblox.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")
local InventoryLayout = require("../src/shared/InventoryLayout")
local Parts = require("../src/shared/Parts")

-- The builder's list builds eight a frame. More than a dozen in one frame is a hitch a player sees.
local FEW = 12
-- The cards themselves cost time too: making every one at once stopped the builder for 331 ms on 2026-12-24. The window
-- opens with a screen full, and then a few come each frame.
local MOST_CARDS, MOST_AT_FIRST = 20, 40

local function thing(fields: any?): any
	local values: any = fields or {}
	local listeners: { [string]: { (...any) -> () } } = {}
	local function signal(name: string)
		listeners[name] = listeners[name] or {}
		return {
			Connect = function(_, run)
				table.insert(listeners[name], run)
			end,
		}
	end
	local proxy: any = newproxy(true)
	local meta = getmetatable(proxy)
	function meta.__index(_, key)
		if key == "Activated" then
			return signal(key)
		elseif key == "GetPropertyChangedSignal" then
			return function(_, name)
				return signal(name)
			end
		elseif key == "fire" then
			return function(name)
				for _, run in listeners[name] or {} do
					run()
				end
			end
		elseif type(key) == "string" and string.sub(key, 1, 9) == "FindFirst" then
			return function() end
		end
		if values[key] == nil then
			values[key] = thing()
		end
		return values[key]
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

local owned: { [string]: number }, spares: { [string]: number } = {}, {}
local all = 0
for id in Parts.list do
	owned[id], spares[id] = 40, 40
	all += 1
end

-- The cards whose picture is built, in the order it happened.
local built: { string } = {}
local isBuilt: { [string]: boolean } = {}
local cards: { [string]: any } = {}
-- Whether the meshes of the pictures are still on their way.
local isSlow = false
local PartCard = {
	paint = function() end,
	create = function(_, id: string)
		local card = {
			button = thing(),
			setCount = function() end,
			pick = function() end,
			resize = function() end,
			isBuilt = function()
				return isBuilt[id] == true
			end,
			isWaiting = function()
				return isSlow and isBuilt[id] == true
			end,
			draw = function()
				if not isBuilt[id] then
					isBuilt[id] = true
					table.insert(built, id)
				end
			end,
		}
		cards[id] = card
		return card
	end,
}
local shown = false
local toggle, close = thing(), thing()
local HangarMenu = {
	create = function()
		return {
			toggle = toggle,
			close = close,
			panel = thing(),
			window = { header = thing(), body = thing(), title = thing(), frame = thing(), close = close },
			isShown = function()
				return shown
			end,
			show = function()
				shown = true
			end,
			hide = function()
				shown = false
			end,
			update = function() end,
		}
	end,
}
local tabs: { [string]: any } = {}
local pickKind: ((string?) -> ())? = nil
local KindColumn = {
	create = function(_, picked)
		pickKind = picked
		return thing()
	end,
}
local backs: () -> () = function() end
local stepsBack: (() -> boolean)? = nil
-- No filter is on here. tests/inventory.luau has what each one keeps.
local filters = {
	place = function() end,
	show = function() end,
	dropType = function() end,
	filter = function()
		return {}
	end,
	isOpen = function()
		return false
	end,
	isOn = function()
		return false
	end,
	close = function()
		return false
	end,
}
local Pad = {
	steps = function(_, back)
		stepsBack = back
	end,
	onBack = function(_, run)
		backs = run
	end,
	tabs = function() end,
}
local shelf: any = nil
local SIZE = roblox.Vector2.new(844, 280)
-- Every button of the newest window, and what each row of the fusing page says, by the part's name.
local buttons: { any } = {}
local rowTexts: { [string]: string }, rowValues: { [string]: string } = {}, {}
local modules: { [string]: any } = {
	ShopUi = thing({
		button = function(_, text)
			local button = thing({ Text = text })
			table.insert(buttons, button)
			return button
		end,
		brief = function()
			return "What the part does"
		end,
		pick = function(pc)
			return pc
		end,
		text = function(design)
			return design
		end,
		fillRow = function(_, name, text, value)
			rowTexts[name], rowValues[name] = text, value
		end,
		HEADER_HEIGHT = 52,
		TABS_HEIGHT = 46,
		wholeTabs = function()
			return 200
		end,
		leastTabs = function()
			return 150
		end,
		tall = function(pixels)
			return math.max(pixels, 44)
		end,
		tabs = function(_, names)
			for _, name in names do
				tabs[name] = thing()
			end
			return tabs
		end,
		pad = function(frame)
			-- The list of cards is padded first.
			if not shelf then
				shelf = frame
				frame.CanvasPosition = roblox.Vector2.zero
			end
		end,
	}),
	FilterBar = {
		create = function()
			return filters
		end,
	},
	HangarMenu = HangarMenu,
	KindColumn = KindColumn,
	Pad = Pad,
	PartCard = PartCard,
	TopStrip = {
		taken = function()
			return 0, 0
		end,
		follow = function() end,
	},
	TvScale = {
		now = function()
			return 1
		end,
		size = function()
			return SIZE
		end,
		cell = roblox.UDim2.fromOffset,
	},
}
-- Every thread that waits for the next frame, and the main loop's own wait.
local waiting: { thread } = {}
local function frame()
	local now = waiting
	waiting = {}
	for _, thread in now do
		assert(coroutine.resume(thread))
	end
end
-- Everything the window asked the server, and what time it is, in seconds.
local asked: { { [any]: any } } = {}
local clock = 100
local replicated = thing({
	WaitForChild = function(_, name)
		if name == "Shared" then
			return {
				WaitForChild = function(_, module)
					return `shared:{module}`
				end,
			}
		end
		return thing({
			InvokeServer = function(_, ...)
				table.insert(asked, { name = name, ... })
				if name == "TradePart" then
					local id = select(2, ...)
					owned[id] -= 1
					spares[id] -= 1
					return true, owned[id], spares[id]
				elseif name == "FuseParts" then
					return nil
				end
				return table.clone(spares), table.clone(owned)
			end,
			IsA = function()
				return true
			end,
		})
	end,
})
local environment: any
local function load(name: string): any
	return luau.load(
		luau.compile(fs.readFile(`src/client/{name}.luau`)),
		{ debugName = name, environment = environment }
	)()
end
environment = setmetatable({
	game = {
		GetService = function(_, service)
			if service == "ReplicatedStorage" then
				return replicated
			end
			return thing({
				Heartbeat = {
					Wait = function()
						table.insert(waiting, coroutine.running())
						coroutine.yield()
					end,
				},
			})
		end,
	},
	script = {
		Parent = {
			WaitForChild = function(_, name)
				return name
			end,
		},
	},
	require = function(name: string): any
		if string.sub(name, 1, 7) == "shared:" then
			return (require :: any)(`../src/shared/{string.sub(name, 8)}`)
		end
		modules[name] = modules[name] or thing()
		return modules[name]
	end,
	Instance = {
		new = function()
			return thing()
		end,
	},
	Enum = roblox.Enum,
	UDim = roblox.UDim,
	UDim2 = roblox.UDim2,
	Vector2 = roblox.Vector2,
	Color3 = roblox.Color3,
	task = {
		wait = function()
			coroutine.yield()
		end,
		spawn = function(run, ...)
			local thread = coroutine.create(run)
			assert(coroutine.resume(thread, ...))
			return thread
		end,
		delay = function() end,
	},
	os = {
		clock = function()
			return clock
		end,
	},
}, { __index = getfenv() })
modules.CardPictures = load("CardPictures")
modules.CardFill = load("CardFill")
modules.PressTwice = load("PressTwice")
local InventoryScreen = load("InventoryScreen")
assert(coroutine.resume(coroutine.create(InventoryScreen.start)))
assert(stepsBack == filters.close, "B doesn't close the filter's choices before the window")

local function countCards(): number
	local count = 0
	for _ in cards do
		count += 1
	end
	return count
end
-- Runs one frame and says how many pictures it built.
local function step(): number
	local before, made = #built, countCards()
	frame()
	made = countCards() - made
	assert(made <= MOST_CARDS, `{made} cards are made in one frame`)
	return #built - before
end
-- Runs until nothing more gets built.
local function finish()
	local before
	repeat
		before = countCards()
		local count = step()
		assert(count <= FEW, "too many pictures are built in one frame")
	until count == 0 and countCards() == before
end

local layout = InventoryLayout.of(SIZE.X, SIZE.Y, true)
local line = layout.card.h + layout.gap
-- How many cards a player can see at once, also the ones that are cut off at the top and the bottom.
local screenful = (math.ceil(SIZE.Y / line) + 1) * layout.columns
local function scrollTo(lines: number)
	shelf.CanvasPosition = roblox.Vector2.new(0, lines * line)
end
local function checkInView(lines: number, what: string)
	for _, card in cards do
		local order = card.button.LayoutOrder
		if card.button.Visible and order > lines * layout.columns and order <= lines * layout.columns + screenful then
			assert(card.isBuilt(), `card {order} in view stays empty {what}`)
		end
	end
end

-- While the pictures in view still load, the next screen's don't compete with them for the download.
isSlow = true
assert(countCards() == 0, "a closed window makes cards")
toggle.fire("Activated")
assert(countCards() <= MOST_AT_FIRST, `opening the window makes {countCards()} cards at once`)
assert(countCards() >= math.min(screenful, 25), `the window opens with only {countCards()} cards`)
assert(#built <= FEW, `opening the window builds {#built} pictures at once`)
assert(step() <= FEW and #built > 0, "the pictures don't come right after the window opens")
for _ = 1, 10 do
	assert(step() <= FEW, "too many pictures are built in one frame")
end
checkInView(0, "while its meshes are on the way")
assert(#built <= screenful, `{#built} pictures are on the way while {screenful} cards are in view`)
isSlow = false
finish()
assert(#built > screenful, "the next screen never gets its pictures")
checkInView(0, "after opening")
-- Those a player can't see yet don't hold up the ones in view.
assert(#built <= 2 * screenful, `{#built} pictures are on the way for {screenful} cards in view`)

-- The player scrolls down, past cards that have no picture yet.
scrollTo(20)
local before = #built
assert(step() <= FEW, "too many pictures are built in one frame")
for at = before + 1, #built do
	local order = cards[built[at]].button.LayoutOrder
	assert(
		order > 20 * layout.columns and order <= 20 * layout.columns + screenful,
		`card {order} is built before the ones in view`
	)
end
finish()
checkInView(20, "after scrolling")

-- Closing the window stops it.
scrollTo(30)
backs()
for _ = 1, 5 do
	assert(step() == 0, "a closed window goes on building pictures")
end
-- So does the other tab.
toggle.fire("Activated")
tabs.Fuse.fire("Activated")
step()
scrollTo(40)
assert(step() == 0, "the fusing page goes on building the list's pictures")

-- Only the kind that is asked for is built.
tabs.Parts.fire("Activated")
local kind = "Weapon"
assert(pickKind, "there is no filter")(kind)
scrollTo(0)
local from = #built
finish()
checkInView(0, "after picking a kind")
for at = from + 1, #built do
	assert(Parts.list[built[at]].kind == kind, `{built[at]} is built though the list doesn't show it`)
end

-- And with every kind out again, whoever scrolls through the whole list sees every picture.
assert(pickKind)(nil)
for lines = 0, math.ceil(all / layout.columns) do
	scrollTo(lines)
	finish()
	checkInView(lines, `at line {lines}`)
end
for id in cards do
	assert(isBuilt[id], `{id} never gets its picture`)
end
assert(#built > 500, `only {#built} of {all} parts are listed`)

-- Whoever looks at one kind before all the cards are there and goes back sees the first parts of the list, not that kind.
-- So this is a window that was never open before.
shelf = nil
table.clear(cards)
assert(coroutine.resume(coroutine.create(InventoryScreen.start)))
assert(stepsBack == filters.close, "B doesn't close the filter's choices before the window")
toggle.fire("Activated")
assert(pickKind)("Weapon")
assert(pickKind)(nil)
local places: { [number]: string } = {}
for id, card in cards do
	if card.button.Visible == true then
		local at = card.button.LayoutOrder
		assert(not places[at], `{id} and {places[at]} are both card {at}`)
		places[at] = id
	end
end

-- Selling asks for a second press on the same button, and never takes the last copy, also of a part that no mech has.
local function button(text: string): any
	for _, one in buttons do
		if one.Visible == true and type(one.Text) == "string" and string.find(one.Text, text, 1, true) then
			return one
		end
	end
	return nil
end
local function reopen()
	backs()
	shelf = nil
	table.clear(cards)
	table.clear(buttons)
	assert(coroutine.resume(coroutine.create(InventoryScreen.start)))
	toggle.fire("Activated")
	table.clear(asked)
end
for id in owned do
	owned[id], spares[id] = nil, nil
end
owned.MilitaryCannon, spares.MilitaryCannon = 2, 2
reopen()
assert(button("SELL"), "The second copy can't be sold")
button("SELL").fire("Activated")
assert(#asked == 0 and button("PRESS AGAIN"), "One press sold a part")
clock += 1
button("PRESS AGAIN").fire("Activated")
assert(#asked == 1 and asked[1].name == "TradePart" and asked[1][1] == "sell" and owned.MilitaryCannon == 1)
assert(not button("SELL") and not button("PRESS AGAIN"), "The only copy can be sold")
assert(button("FUSE"), "The last copy can't be fused by choice")

-- ADD ALL EXTRA COPIES leaves one of each part. Nine of these are extra, so the tenth has to be picked by hand.
owned.MilitaryCannon, spares.MilitaryCannon = 1, 1
owned.MilitaryLeg, spares.MilitaryLeg = 6, 6
owned.MilitaryRailgun, spares.MilitaryRailgun = 5, 5
reopen()
button("FUSE").fire("Activated")
local fill = assert(button("ADD ALL EXTRA COPIES"), "Nothing can be added at once")
fill.fire("Activated")
local added: { [string]: number } = {}
for name, text in rowTexts do
	added[name] = tonumber(string.match(text, "^(%d+) of"))
end
assert(
	added[Parts.list.MilitaryLeg.name] == 5 and added[Parts.list.MilitaryRailgun.name] == 4,
	"An extra copy stays out"
)
assert(
	string.find(rowTexts[Parts.list.MilitaryLeg.name], "next is your last one", 1, true),
	"Nothing says it is the last one"
)
assert(rowValues[Parts.list.MilitaryLeg.name] == "+1", "The last copy can't be added by hand")
assert(not button("ADD ALL EXTRA COPIES"), "The button offers the last copies")

-- The last copy is on a saved mech. All the spare ones are in, so the row doesn't offer another.
owned.MilitaryLeg, spares.MilitaryLeg = 4, 3
reopen()
button("FUSE").fire("Activated")
button("ADD ALL EXTRA COPIES").fire("Activated")
local name = Parts.list.MilitaryLeg.name
assert(
	string.find(rowTexts[name], "^3 of 3 added$") and rowValues[name] == "",
	`The Fuse page offers a copy that a saved mech needs: {rowTexts[name]} {rowValues[name]}`
)

-- The builder's list has the same cards, so it builds them the same way.
assert(
	string.find(fs.readFile("src/client/BuilderUi.luau"), "CardPictures.create(cardList", 1, true),
	"the builder's list builds its pictures in another way"
)

print("The parts window draws its cards a few at a time")
