-- A player who bought a mech slot can switch between their saved mechs. The server, the Mechs page and the copy that
-- waits for the builder all run here as they are, with stand-ins for Roblox and for the pieces that only draw.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")
local task = require("@lune/task")
local BuildRules = require("../src/shared/BuildRules")
local ColorLocks = require("../src/shared/ColorLocks")
local Levels = require("../src/shared/Levels")
local MechCards = require("../src/shared/MechCards")
local MechLayout = require("../src/shared/MechLayout")
local Paint = require("../src/shared/Paint")
local Products = require("../src/shared/Products")
local SaveRecord = require("../src/shared/SaveRecord")
local StarterKit = require("../src/shared/StarterKit")
local UiText = require("../src/shared/UiText")

local realInstance, Vector2, UDim2 = roblox.Instance, roblox.Vector2, roblox.UDim2

local function load(path: string, environment: { [string]: any }): any
	local bytecode = luau.compile(fs.readFile(path))
	return luau.load(bytecode, { debugName = path, environment = environment })()
end

local clock = 100
local fakeOs = setmetatable({
	clock = function()
		return clock
	end,
}, { __index = os })

-- What each mech looks like: the starter mech, and the same one with a part taken off.
local first = StarterKit.build
local second = table.clone(StarterKit.build)
table.remove(second)

local data = { builds = { first, second }, selected = 1, owned = StarterKit.owned, xp = 0, feats = {}, extras = {} }
local isLoaded, isDocked, docked = true, true, 0

-- The server.
local made: { [string]: any } = {}
local nothing = { Connect = function() end }
local shared = {
	BuildRules = BuildRules,
	ColorLocks = ColorLocks,
	Levels = Levels,
	MechLayout = MechLayout,
	Paint = Paint,
	SaveRecord = SaveRecord,
}
local modules = {
	Docks = {
		isDocked = function()
			return isDocked
		end,
		dock = function()
			docked += 1
		end,
	},
	Funnels = { savedBuild = function() end, refusedBuild = function() end },
	PlayerData = {
		get = function()
			return if isLoaded then data else nil
		end,
		wait = function()
			return data
		end,
		markBuilt = function() end,
	},
}
local folder = { Parent = { Docks = "Docks", Funnels = "Funnels", PlayerData = "PlayerData" } }
load("src/server/Remotes/Hangar.luau", {
	os = fakeOs,
	script = { Parent = folder },
	game = {
		GetService = function(_, name: string)
			return if name == "Players"
				then { PlayerRemoving = nothing }
				else {
					Shared = setmetatable({}, {
						__index = function(_, key)
							return key
						end,
					}),
				}
		end,
	},
	Instance = {
		new = function()
			local remote = {}
			return setmetatable(remote, {
				__newindex = function(_, key, value)
					rawset(remote, key, value)
					if key == "Name" then
						made[value] = remote
					end
				end,
			})
		end,
	},
	require = function(name: string)
		return shared[name] or modules[name]
	end,
}).start()

local player = {}
local function select(index: any): (boolean, string?)
	clock += 1
	return made.SelectMech.OnServerInvoke(player, index)
end
local function list(): (any, any, any)
	clock += 1
	return made.ListMechs.OnServerInvoke(player)
end

local builds, at, owned = list()
assert(#builds == 2 and at == 1 and owned == StarterKit.owned, "The player doesn't get all their saved mechs")
assert(made.ListMechs.OnServerInvoke(player) == nil, "The list can be asked for nonstop")
isLoaded = false
assert(list() == nil, "A list before the save loaded")
isLoaded = true

assert(select(2) == true and data.selected == 2 and docked == 1, "The other mech isn't in the dock")
-- Twice in the same moment: only the first counts.
local worked, why = made.SelectMech.OnServerInvoke(player, 1)
assert(not worked and why == "Please try again in a moment" and data.selected == 2)
for _, wrong in { 0, 3, 1.5, 0 / 0, "2", {} } :: { any } do
	worked, why = select(wrong)
	assert(not worked and why == "You don't have that mech" and data.selected == 2, `Switched to {tostring(wrong)}`)
end
-- In a match, the airlock or a practice arena the pilot is in the mech.
isDocked = false
worked, why = select(1)
assert(not worked and why == "Your mech has to be in its dock" and data.selected == 2)
isDocked = true
-- Saving after a switch writes the mech in the dock, and never the other one.
clock += 1
assert(#made.SaveBuild.OnServerInvoke(player, StarterKit.build) == 0)
assert(data.builds[1] == first and data.builds[2] ~= second, "The build was saved over the wrong mech")

-- What a card says.
local starter = MechCards.of(StarterKit.build, StarterKit.owned)
assert(starter.canDraw and not starter.problem and starter.power == BuildRules.power(StarterKit.build))
assert(string.find(starter.parts, "parts", 1, true))
for _, build in { {}, false } :: { any } do
	local empty = MechCards.of(build or nil, StarterKit.owned)
	assert(not empty.canDraw and empty.problem and empty.power == 0, "A mech with nothing on it looks fine")
end
local bare = MechCards.of({ StarterKit.build[1] }, StarterKit.owned)
assert(bare.problem, "A mech that can't fight looks fine")
assert(MechCards.of(StarterKit.build, {}).problem, "A mech with parts they don't have looks fine")

-- Locked cards: always at least one, and enough to fill the last line.
for _, case in { { 4, 2, 2 }, { 4, 3, 1 }, { 4, 4, 4 }, { 4, 5, 3 }, { 2, 2, 2 }, { 2, 3, 1 }, { 5, 2, 3 } } do
	local across, mechs, locked = case[1], case[2], case[3]
	assert(MechCards.locked(across, mechs) == locked, `{mechs} mechs, {across} on a line: not {locked} locked cards`)
end
assert(MechCards.LOCKED == "LOCKED" and MechCards.LOCKED_HINT == "Buy more slots in the shop")

-- The frame: on a PC and a phone on its side, three mechs and the card that sells a slot stand in one line, and each
-- card fits below Roblox's top bar and the heading, down to its button. An upright phone has two on a line.
for _, screen in { { 1920, 1080 }, { 1280, 720 }, { 844, 390 }, { 705, 338 }, { 685, 338 }, { 390, 844 }, { 359, 718 } } do
	local width, height = screen[1], screen[2] - 58 - 52
	local fit = MechCards.fit(width, height)
	local across = if width > height then 4 else 2
	assert(across * fit.card.w + (across - 1) * fit.gap <= width - 2 * fit.edge, `{width}: the cards don't fit`)
	assert(fit.card.h + fit.line + 2 * fit.edge <= height, `{width} x {height}: a card runs off the screen`)
end

-- A copy waiting for the builder stays with the mech it was made on.
local function newDraft(): any
	return load("src/client/Draft.luau", {
		game = {
			GetService = function()
				return {
					WaitForChild = function()
						return { WaitForChild = function() end }
					end,
				}
			end,
		},
		require = function() end,
	})
end
local Draft = newDraft()
local copy = {}
Draft.follow(1)
Draft.set(copy)
Draft.follow(2)
assert(Draft.has(1) and not Draft.has(2) and Draft.take() == nil, "Another mech gets the copy")
Draft.follow(1)
assert(Draft.take() == copy, "The copy is lost")

-- The Mechs page.
local signals: { [any]: { [string]: { (...any) -> () } } } = {}
local function signal(owner: any, name: string)
	return {
		Connect = function(_, run)
			signals[owner] = signals[owner] or {}
			signals[owner][name] = signals[owner][name] or {}
			table.insert(signals[owner][name], run)
		end,
	}
end
local function fire(owner: any, name: string)
	for _, run in signals[owner] and signals[owner][name] or {} do
		coroutine.wrap(run)()
	end
end
roblox.implementProperty("TextButton", "Activated", function(button)
	return signal(button, "Activated")
end)
roblox.implementMethod("Instance", "GetPropertyChangedSignal", function(item, name)
	return signal(item, name)
end)

local function make(class: string, parent: any): any
	local item = realInstance.new(class)
	item.Parent = parent
	return item
end
local Ui = {
	colors = setmetatable({}, {
		__index = function()
			return roblox.Color3.new()
		end,
	}),
	fonts = {},
	pad = function() end,
	plate = function() end,
	tall = function(pixels)
		return pixels
	end,
	art = function() end,
	paintArt = function() end,
	text = function(design: number)
		return design
	end,
	outline = function() end,
	tint = function() end,
	label = function(parent, text)
		local label = make("TextLabel", parent)
		label.Text = text
		return label
	end,
	panel = function(parent)
		return make("Frame", parent)
	end,
	stroke = function(parent)
		return make("UIStroke", parent)
	end,
	view = function(parent)
		return make("ViewportFrame", parent)
	end,
	button = function(parent, text)
		local button = make("TextButton", parent)
		button.Text = text
		return button
	end,
}

local serverBuilds = { StarterKit.build, second }
local serverAt = 1
local calls = { list = 0, select = 0, buy = 0 }
local waiting: { thread } = {}
local refusal: string? = nil
local function remote(invoke: (...any) -> ...any)
	return {
		IsA = function()
			return true
		end,
		InvokeServer = function(_, ...)
			return invoke(...)
		end,
	}
end
local remotes = {
	ListMechs = remote(function()
		calls.list += 1
		return table.clone(serverBuilds), serverAt, StarterKit.owned
	end),
	-- The answer comes later, when the test resumes it.
	SelectMech = remote(function(index)
		calls.select += 1
		table.insert(waiting, coroutine.running())
		coroutine.yield()
		if refusal then
			return false, refusal
		end
		serverAt = index
		return true, nil
	end),
	BuyProduct = remote(function()
		calls.buy += 1
		table.insert(waiting, coroutine.running())
		coroutine.yield()
		return true
	end),
}
local function answer()
	coroutine.resume(assert(table.remove(waiting, 1), "Nothing is waiting"))
end

local attributes = {}
local offer: any = nil
local pageDraft = newDraft()
local client = {
	MechCards = MechCards,
	BuildRules = BuildRules,
	MechLayout = MechLayout,
	Products = Products,
	UiText = UiText,
	Draft = pageDraft,
	PartCard = { paint = function() end },
	ShopUi = Ui,
	UiSounds = { result = function() end },
	TvScale = {
		size = function()
			return Vector2.new(844, 338)
		end,
		cell = UDim2.fromOffset,
		now = function()
			return 1
		end,
	},
	PartPreview = { TURN = 0, aim = function() end, build = function() end, clear = function() end },
	RobuxPrices = {
		get = function()
			return 79
		end,
	},
	OfferArt = { place = function() end, slot = function() end },
	OfferCard = {
		create = function(parent)
			offer = {
				button = make("TextButton", parent),
				view = make("ViewportFrame", parent),
				name = make("TextLabel", parent),
				paint = function() end,
				setDetail = function() end,
				setPrice = function(price)
					offer.price = price
				end,
				setWords = function() end,
			}
			return offer
		end,
	},
}
local function named()
	return {
		WaitForChild = function(_, name: string)
			return name
		end,
	}
end
local MechList = load("src/client/MechList.luau", {
	game = {
		GetService = function(_, name: string)
			if name == "Players" then
				return {
					LocalPlayer = {
						GetAttributeChangedSignal = function(_, key)
							return signal(attributes, key)
						end,
					},
				}
			end
			return {
				WaitForChild = function(_, child: string)
					return remotes[child] or named()
				end,
			}
		end,
	},
	script = { Parent = named() },
	require = function(name: string)
		return client[name]
	end,
	Instance = realInstance,
	task = task,
	UDim2 = UDim2,
	UDim = roblox.UDim,
	Vector2 = Vector2,
	Enum = roblox.Enum,
	Color3 = roblox.Color3,
})

local isShown = true
local body = realInstance.new("Frame")
local page = MechList.new(body, function()
	return isShown
end)
page.load()

-- Every text on the page.
local function texts(): string
	local all = {}
	for _, item in page.frame:GetDescendants() do
		if (item:IsA("TextLabel") or item:IsA("TextButton")) and item.Text ~= "" then
			table.insert(all, item.Text)
		end
	end
	return table.concat(all, "\n")
end
-- The button on a mech's card.
local function button(index: number): any
	for _, item in page.frame:GetDescendants() do
		if item:IsA("TextLabel") and item.Text == `MECH {index}` then
			return item.Parent:FindFirstChildOfClass("TextButton")
		end
	end
	error(`No card for mech {index}`)
end

assert(page.count() == 2 and button(1).Text == "IN THE DOCK" and button(2).Text == "PILOT THIS")
assert(offer.button.Visible and offer.price == "79", "No way to buy another slot")

-- The mech in the dock needs no press, and two quick presses on the other one ask once.
pageDraft.set(copy)
fire(button(1), "Activated")
fire(button(2), "Activated")
fire(button(2), "Activated")
assert(calls.select == 1, `The server was asked {calls.select} times`)
-- Already now, so a builder opened before the answer doesn't get the other mech's copy.
assert(pageDraft.take() == nil and pageDraft.has(1), "The copy moved to the other mech")
answer()
assert(button(2).Text == "IN THE DOCK" and button(1).Text == "PILOT THIS", "The dock mark didn't move")
assert(string.find(texts(), "Mech 2 is in your dock now.", 1, true))

-- A no from the server is said in its words, and nothing moves.
refusal = "Your mech has to be in its dock"
fire(button(1), "Activated")
answer()
assert(string.find(texts(), "Your mech has to be in its dock", 1, true), "Nothing says why it didn't switch")
assert(button(2).Text == "IN THE DOCK" and pageDraft.has(1), "A refused switch moved something")
refusal = nil

-- One purchase window at a time, and the new slot shows without opening the page again.
fire(offer.button, "Activated")
fire(offer.button, "Activated")
assert(calls.buy == 1, "Two purchase windows")
answer()
table.insert(serverBuilds, table.clone(second))
-- The thanks for the purchase hides the window while the slot arrives.
isShown = false
fire(attributes, "Purchases")
isShown = true
page.refresh()
assert(page.count() == 3 and button(3).Text == "PILOT THIS", "The bought slot doesn't show")
print("ok: saved mechs can be switched, and none is lost or overwritten")
