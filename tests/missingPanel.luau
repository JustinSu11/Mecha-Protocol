--!strict
-- GET ALL in the builder's list of missing parts buys all of them or none. Until 2026-12-26 it spent the Scrap on as many as
-- it could pay for and then said that it didn't work (seen by Danny's agent). The real panel runs here against stand-ins.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local BuyText = require("../src/shared/BuyText")
local PartPrices = require("../src/shared/PartPrices")
local Parts = require("../src/shared/Parts")
local Products = require("../src/shared/Products")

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
-- A button that a test can press.
local function button(): any
	local press: () -> () = function() end
	return thing({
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

local PRICE = assert(PartPrices.buy("JunkWheel"), "Scrap can't buy the part of this test")
local WANTED = 2

-- What Roblox charges for a part that only Robux buys, once it has said so, and whether the server opens its window.
local robux: number? = nil
local opens = true
-- What the panel put off until later.
local later: { () -> () } = {}

-- The list with two missing wheels, or two of `id`, for a player with this much Scrap. The server takes the price of each
-- and says no once the Scrap is out, like the real one.
local function open(scrap: number, id: string?)
	local bought, earn = 0, function() end
	local head: any, made: { any } = nil, {}
	local panel = thing()
	local remote = {
		IsA = function()
			return true
		end,
		InvokeServer = function(_, action: string, id: string): (boolean, number?)
			assert(action == "buy" and id == "JunkWheel")
			if scrap < PRICE then
				return false
			end
			scrap -= PRICE
			bought += 1
			return true, bought
		end,
	}
	local services: { [string]: any } = {
		Players = {
			LocalPlayer = {
				GetAttributeChangedSignal = function(_, name: string)
					return {
						Connect = function(_, run)
							if name == "Scrap" then
								earn = run
							end
						end,
					}
				end,
			},
		},
		ReplicatedStorage = {
			FindFirstChild = function(_, name: string)
				return if name == "BuyProduct"
					then {
						IsA = function()
							return true
						end,
						InvokeServer = function()
							return opens
						end,
					}
					else remote
			end,
			WaitForChild = function()
				return {
					WaitForChild = function(_, name)
						return name
					end,
				}
			end,
		},
	}
	local modules: { [string]: any } = {
		PartPreview = thing(),
		RobuxPrices = {
			get = function()
				return robux
			end,
		},
		ShopUi = thing({
			tall = function(size: number)
				return size
			end,
			text = function(size: number)
				return size
			end,
			scrap = function()
				return scrap
			end,
			panel = function()
				return panel
			end,
			button = function()
				local new = button()
				table.insert(made, new)
				return new
			end,
		}),
	}
	local Panel = luau.load(luau.compile(fs.readFile("src/client/MissingPanel.luau")), {
		debugName = "MissingPanel",
		environment = setmetatable({
			game = {
				GetService = function(_, name)
					return services[name]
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
				return modules[name] or (require :: any)(`../src/shared/{name}`)
			end,
			Instance = {
				new = function(class: string)
					local new = button()
					if class == "TextButton" then
						head = new
					end
					return new
				end,
			},
			Enum = thing(),
			UDim2 = thing(),
			Vector2 = thing(),
			Color3 = thing(),
			task = {
				wait = function() end,
				delay = function(_, run)
					table.insert(later, run)
				end,
			},
		}, { __index = getfenv() }),
	})()
	local owned: { [string]: number } = {}
	local list = Panel.new(thing(), function(id: string, count: number)
		owned[id] = count
	end, function() end)
	local free = { x = 0, y = 0, w = 1280, h = 660 }
	list.arrange({ compact = false, free = free })
	list.open()
	local wheels = {}
	for _ = 1, WANTED do
		table.insert(wheels, { id = id or "JunkWheel" })
	end
	list.show(wheels, owned)
	return {
		all = made[1],
		one = made[2],
		says = function(): string
			return head.Text
		end,
		bought = function(): (number, number)
			return bought, scrap
		end,
		-- Opens the part list or the paint panel, or closes them without a name.
		drawer = function(name: string?)
			local layout: { [string]: any } = { compact = false, free = free }
			if name then
				layout[name] = free
			end
			list.arrange(layout)
		end,
		isShown = function(): boolean
			return panel.Visible
		end,
		earn = function(more: number)
			scrap += more
			earn()
		end,
	}
end

for _, scrap in { PRICE - 1, PRICE, WANTED * PRICE - 1 } do
	local list = open(scrap)
	list.all.press()
	local bought, left = list.bought()
	assert(bought == 0 and left == scrap, `GET ALL bought {bought} of {WANTED} parts with {scrap} Scrap`)
	local lacks = WANTED * PRICE - scrap
	assert(
		string.find(list.says(), `{lacks} MORE SCRAP`, 1, true),
		`It says "{list.says()}", not that {lacks} Scrap is missing`
	)
	list.earn(lacks)
	assert(
		not string.find(list.says(), "MORE SCRAP", 1, true),
		"It still says that Scrap is missing once there is enough"
	)
	list.all.press()
	bought, left = list.bought()
	assert(bought == WANTED and left == 0, "GET ALL doesn't buy all once there is enough Scrap")
end
local rich = open(WANTED * PRICE + 1)
rich.all.press()
local bought, left = rich.bought()
assert(bought == WANTED and left == 1, `GET ALL bought {bought} and left {left} Scrap`)

-- The part list and the paint panel open over the same place. Nothing may lie on top of a part a player wants to click.
for _, name in { "cards", "paint" } do
	local list = open(PRICE)
	assert(list.isShown(), "Nobody sees what a copied build still needs")
	list.drawer(name)
	assert(not list.isShown(), `The missing parts lie on top of the {name}`)
	list.earn(1)
	assert(not list.isShown(), "More Scrap brings the missing parts back over the part list")
	list.drawer()
	assert(list.isShown(), "The missing parts don't come back")
end

-- One part alone can still be bought when the Scrap doesn't reach for all, and says what is missing when it doesn't reach for one.
local some = open(PRICE)
some.one.press()
assert(some.bought() == 1, "One part can't be bought alone")
local poor = open(PRICE - 1)
poor.one.press()
assert(poor.bought() == 0 and string.find(poor.says(), "YOU NEED 1 MORE SCRAP", 1, true), `It says "{poor.says()}"`)
-- A press buys one part, so a row that needs two says that the price is for each. The word has to be one that the
-- button shows beside the price.
local function shows(text: string): string
	return assert(BuyText.read(text), `"{text}" has no price`).words
end
local cheap = open(0)
assert(shows(cheap.one.Text) == "EACH", `It says "{cheap.one.Text}" for two parts`)

-- A Robux price that arrives while the list is open shows up by itself.
local sold: string? = nil
for id in Parts.list do
	if not PartPrices.buy(id) and Products.offers("Part", id)[1] then
		sold = id
		break
	end
end
table.clear(later)
local paid = open(0, assert(sold, "No part is sold for Robux alone"))
robux = 149
for _, run in table.clone(later) do
	run()
end
assert(
	paid.one.Text == "EACH 149 ROBUX" and shows(paid.one.Text) == "EACH",
	`The price doesn't show up by itself: "{paid.one.Text}"`
)

-- A purchase that the server refuses says so. A window that opened doesn't, also when the player closes it.
paid.one.press()
assert(not string.find(paid.says(), "DIDN'T WORK", 1, true), `It says "{paid.says()}" after Roblox's window opened`)
opens = false
paid.one.press()
assert(string.find(paid.says(), "DIDN'T WORK", 1, true), `A refused buy says "{paid.says()}"`)
print("ok: GET ALL buys every missing part or none, and says how much Scrap is missing")
