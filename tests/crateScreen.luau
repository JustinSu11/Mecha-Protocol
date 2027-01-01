--!strict
-- A crate's page sells without scrolling (2027-01-01): before, BUY stood under every part's chance, 9 to 23 phone screens
-- down. The buttons to open and to buy stand below the list, the chance of each grade is the first thing in it, and the
-- exact chance of every part is still on the same page, as Roblox asks. The real CrateScreen runs here against stand-ins.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local Crates = require("../src/shared/Crates")
local Products = require("../src/shared/Products")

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
	function meta.__newindex(_, key, value)
		values[key] = value
	end
	function meta.__call()
		return thing()
	end
	meta.__add, meta.__sub, meta.__mul, meta.__div = meta.__call, meta.__call, meta.__call, meta.__call
	return proxy
end
local function item(parent: any, text: string?, order: number?): any
	local press: () -> () = nothing
	return thing({
		Parent = parent,
		Text = text or "",
		LayoutOrder = order or 0,
		Visible = true,
		Selectable = true,
		FindFirstChildOfClass = nothing,
		Destroy = nothing,
		Activated = {
			Connect = function(_, run)
				press = run
			end,
		},
		press = function()
			press()
		end,
	})
end

local attributes: { [string]: any } = { CanBuyCrates = true }
local player = {
	GetAttribute = function(_, name: string)
		return attributes[name]
	end,
}
-- What the server answers to a purchase in Roblox's window.
local opens = true
local asked: { number } = {}
local remote = {
	IsA = function()
		return true
	end,
	InvokeServer = function(_, product: number)
		table.insert(asked, product)
		return opens
	end,
}

local panel = item(nil)
local actions = item(nil)
local crateCards: { any }, nextFrame: { () -> () } = {}, {}
local back: () -> () = nothing
local buttons: { any }, sections: { any }, stats: { any }, rows: { any }, offers: { any } = {}, {}, {}, {}, {}
local texts: { any } = {}
local hasPrices, isWaiting = true, false
local openTab: (crate: string?) -> () = nothing
local selected: any = nil
local function made(list: { any }, parent: any, text: string?, order: number?): any
	local one = item(parent, text, order)
	table.insert(list, one)
	return one
end
local function same(size: number)
	return size
end
local Ui = thing({
	pick = same,
	tall = same,
	text = same,
	scrap = function()
		return 1000000
	end,
	headline = function(name: string)
		return name
	end,
	button = function(parent, text, order)
		return made(buttons, parent, text, order)
	end,
	section = function(parent, text, order)
		return made(sections, parent, text, order)
	end,
	label = function(parent, text)
		return made(texts, parent, text)
	end,
	card = function(parent, order)
		local box = item(parent, nil, order)
		return made(texts, box), box
	end,
	stat = function(parent, order)
		local frame = made(stats, parent, nil, order)
		return { frame = frame, name = thing(), value = thing(), bar = thing() }
	end,
	row = function(parent, order)
		local button = made(rows, parent, nil, order)
		return thing({ button = button })
	end,
	item = function(parent, order)
		local crateCard = item(parent, nil, order)
		table.insert(crateCards, crateCard)
		return thing({ button = crateCard })
	end,
	tint = function(button, look)
		button.look = look
	end,
	tintBuy = function(button)
		button.look = "Hot"
	end,
})
local modules: { [string]: any } = {
	ShopUi = Ui,
	HangarMenu = {
		create = function()
			return thing({
				panel = panel,
				actions = actions,
				isShown = function()
					return true
				end,
			})
		end,
		addTab = function(_, _, open)
			openTab = open
		end,
		markNew = nothing,
	},
	TvScale = thing({
		size = function()
			return { X = 800, Y = 600 }
		end,
		now = function()
			return 1
		end,
		isPhone = function()
			return true
		end,
	}),
	OfferCard = {
		VIEW = thing(),
		create = function(parent, order)
			local card = thing({ button = item(parent, nil, order) })
			table.insert(offers, card)
			return card
		end,
	},
	RobuxPrices = {
		get = function(product: number): number?
			return if hasPrices then product % 90 + 9 else nil
		end,
		isWaiting = function()
			return isWaiting
		end,
		without = function()
			return if isWaiting then "LOADING PRICE" else "COMING SOON"
		end,
	},
	KeyNames = {
		onPad = function()
			return false
		end,
	},
	-- Selecting a button any other way leaves a controller on the one nearest to the crate's card: see padMenus.
	Pad = {
		onBack = function(_, run)
			back = run
		end,
		select = function(what)
			selected = if selected then what else nil
			-- Roblox scrolls down to it by where it was drawn last.
			panel.CanvasPosition = "moved"
		end,
	},
}
local services: { [string]: any } = {
	Players = { LocalPlayer = player },
	ReplicatedStorage = {
		WaitForChild = function(_, name: string): any
			return if name == "Shared"
				then {
					WaitForChild = function(_, module)
						return module
					end,
				}
				else remote
		end,
	},
}
local screen = luau.load(luau.compile(fs.readFile("src/client/CrateScreen.luau")), {
	debugName = "CrateScreen",
	environment = setmetatable({
		game = {
			GetService = function(_, name: string)
				return services[name] or thing()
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
			if modules[name] then
				return modules[name]
			end
			return if fs.isFile(`src/shared/{name}.luau`) then (require :: any)(`../src/shared/{name}`) else thing()
		end,
		Instance = {
			new = function()
				return item(nil)
			end,
		},
		workspace = { GetAttribute = nothing },
		Enum = thing(),
		UDim = thing(),
		UDim2 = thing(),
		Vector2 = thing(),
		Color3 = thing(),
		task = {
			wait = function()
				coroutine.yield()
			end,
			delay = function(after: number, run)
				assert(after == 0)
				table.insert(nextFrame, run)
			end,
		},
	}, { __index = getfenv() }),
})()
local drawing = coroutine.create(screen.start)
local function draw()
	local ok, problem = coroutine.resume(drawing)
	assert(ok, problem)
end
draw()

-- Opens a crate's page with everything drawn new.
local function visit(crate: string)
	table.clear(rows)
	table.clear(stats)
	openTab(crate)
	draw()
end
local function button(words: string): any
	for _, each in buttons do
		if each.Visible and each.Parent.Visible and string.find(each.Text, words, 1, true) then
			return each
		end
	end
	return nil
end
local function inSight(what: any): boolean
	return what ~= nil and what.Parent.Parent == actions
end
local function says(words: string): boolean
	for _, text in texts do
		if text.Visible and type(text.Text) == "string" and string.find(text.Text, words, 1, true) then
			return true
		end
	end
	return false
end

for id, crate in Crates.list do
	visit(id)
	-- BUY never needs a scroll.
	assert(inSight(button("ROBUX")), `{id} can't be bought for Robux without scrolling`)
	assert((crate.price ~= nil) == (button("SCRAP") ~= nil), `{id} and its Scrap button don't match`)
	assert(not crate.price or inSight(button("SCRAP")), `{id} can't be bought for Scrap without scrolling`)
	-- The odds: each grade first, then the bundles, and the chance of every single part on the same page.
	local lastGrade, shares = 0, 0
	for _, stat in stats do
		assert(stat.Parent == panel)
		lastGrade = math.max(lastGrade, stat.LayoutOrder)
		shares += 1
	end
	assert(
		shares > 1 and lastGrade < offers[1].button.Parent.LayoutOrder,
		`{id} sells bundles before it shows its odds`
	)
	local main, extra = Crates.chances(crate, "Weapon", {}, 0, nil)
	assert(#rows == #main + #extra, `{id} shows {#rows} of {#main + #extra} chances`)
	assert(says("the exact chance of every part"), `{id} doesn't say where every part's chance is`)
	-- A controller would have to walk through hundreds of rows to get to a button.
	for _, row in rows do
		assert(row.Selectable == false, "A controller stops at every chance")
	end
end
-- How far away the certain part is belongs to the odds, so it is in sight too.
attributes.ForbiddenWithin = 41
visit("Kingpin")
assert(says("Calamity certain within 41 crates."), "The Kingpin's page hides how many crates are left")

-- A refused purchase says so next to the button. One that opened Roblox's window says nothing.
visit("Rustbox")
opens = false
button("ROBUX").press()
assert(
	asked[#asked] == Products.offers("Crate", "Rustbox")[1].product and says("Not bought."),
	"A refused buy looks dead"
)
opens = true
button("ROBUX").press()
assert(not says("Not bought."), "Closing Roblox's window shows an error")
-- The crates arrive: every crate says so, and the button to open them is in sight.
attributes.RustboxCrates = 3
draw()
assert(says("You bought 3 crates."), "Nothing says that the crates arrived")
assert(inSight(button("OPEN 1")) and inSight(button("OPEN 3")), "New crates can't be opened without scrolling")

-- With a controller the page starts on the button that matters: open, or else buy.
selected = panel
visit("Rustbox")
assert(selected == button("OPEN 1"), "A controller doesn't start on OPEN")
attributes.RustboxCrates = 0
visit("Rustbox")
assert(selected == button("SCRAP"), "A controller doesn't start on BUY")
-- B goes back to the crate that the page was about, and the list of crates is where it was.
back()
local pages = 0
for _, crateCard in crateCards do
	table.clear(nextFrame)
	selected, panel.CanvasPosition = crateCard, "down"
	crateCard.press()
	if selected == crateCard then
		continue
	end
	pages += 1
	back()
	assert(selected == crateCard, "B from a crate's page goes to another crate")
	assert(panel.CanvasPosition == "down", "B from a crate's page loses the place in the list")
	panel.CanvasPosition = "moved"
	nextFrame[1]()
	assert(panel.CanvasPosition == "down", "B from a crate's page loses the place a moment later")
end
assert(pages >= 6, `Only {pages} crates have a page`)
selected = nil
visit("Rustbox")
assert(selected == nil, "A page selects a button for a player who taps")

-- A price on its way isn't "not for sale", and nothing is bought without one.
hasPrices, isWaiting = false, true
visit("Doomsday")
local waiting = button("LOADING PRICE")
assert(
	inSight(waiting) and waiting.look == "Off" and not says("isn't for sale"),
	"A price on its way reads as not for sale"
)
local before = #asked
waiting.press()
assert(#asked == before, "A crate without a price was bought")

-- Players who can't buy paid random items get no price, and no page of a Robux crate.
hasPrices, isWaiting = true, false
attributes.CanBuyCrates = false
visit("Rustbox")
assert(not button("ROBUX") and not button("SCRAP"), "A restricted player can buy a crate")
visit("Kingpin")
assert(not says("KINGPIN") and not says("Kingpin Crate\n"), "A restricted player sees a Robux crate's page")
print("ok: a crate's page sells in sight, with its odds first")
