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
local OldPads = require("../src/shared/OldPads")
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
	OldPads = OldPads,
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

-- Hover pads left the game on 2026-12-24. A client that still sends one is refused, and the saved mech stays.
for _, id in { "JunkHoverPad", "ForbiddenHoverPad2" } do
	local sent = table.clone(StarterKit.build)
	table.insert(sent, { id = id, x = 0, y = 4, z = 0 })
	local before = data.builds[data.selected]
	clock += 10
	local problems = made.SaveBuild.OnServerInvoke(player, sent)
	assert(#problems == 1 and problems[1] == "That isn't a build", `The server took a {id}`)
	assert(data.builds[data.selected] == before, "A refused build replaced the saved one")
end
clock += 10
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
	PANEL_FADE = 0,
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
local calls = { list = 0, select = 0 }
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
}
local function answer()
	coroutine.resume(assert(table.remove(waiting, 1), "Nothing is waiting"))
end

local attributes = {}
-- Where the shop was opened, and on what.
local opened: { string } = {}
local hovered: { [any]: (boolean) -> () } = {}
local pageDraft = newDraft()
local client = {
	MechCards = MechCards,
	BuildRules = BuildRules,
	MechLayout = MechLayout,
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
	HangarMenu = {
		open = function(tab: string, item: string)
			table.insert(opened, `{tab} {item}`)
		end,
	},
	HoverFlip = {
		watch = function(button, onChange)
			hovered[button] = onChange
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
			elseif name == "UserInputService" then
				return { PreferredInput = "a mouse" }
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

-- Justin on 2026-12-24: "just 2 with the others shown on the same screen as locked and tells them to buy more from the
-- shop when hovered and will take them to that shop item when clicked". The page is as big as a phone on its side.
local function locked(): { any }
	local found = {}
	for _, item in page.frame:GetDescendants() do
		if item:IsA("TextButton") and item.Name == "Locked" and item.Visible then
			table.insert(found, item)
		end
	end
	table.sort(found, function(a, b)
		return a.LayoutOrder < b.LayoutOrder
	end)
	return found
end
-- Whether a locked card says where slots come from, and shows the way there.
local function says(card: any): boolean
	local words = 0
	for _, item in card:GetChildren() do
		if (item:IsA("TextLabel") or item:IsA("TextButton")) and item.Visible then
			words += if item.Text == "Buy more slots in the shop" or item.Text == "GO TO THE SHOP" then 1 else 0
		end
	end
	return words == 2
end

assert(page.count() == 2 and button(1).Text == "IN YOUR DOCK" and button(2).Text == "PILOT THIS")
assert(#locked() == 2, "Two mechs: the rest of the line isn't locked cards")
assert(string.find(texts(), "LOCKED", 1, true) and not string.find(texts(), "%d+ ROBUX"), "A price on a locked card")
local shut = locked()[1]
assert(not says(shut), "The hint shows before anyone is on the card")
hovered[shut](true)
assert(says(shut), "Hovering says nothing")
hovered[shut](false)
assert(not says(shut))
fire(shut, "Activated")
assert(#opened == 1 and opened[1] == "Extras MechSlot", "The card doesn't lead to the mech slot in the shop")

-- The mech in the dock needs no press, and two quick presses on the other one ask once.
pageDraft.set(copy)
fire(button(1), "Activated")
fire(button(2), "Activated")
fire(button(2), "Activated")
assert(calls.select == 1, `The server was asked {calls.select} times`)
-- Already now, so a builder opened before the answer doesn't get the other mech's copy.
assert(pageDraft.take() == nil and pageDraft.has(1), "The copy moved to the other mech")
answer()
assert(button(2).Text == "IN YOUR DOCK" and button(1).Text == "PILOT THIS", "The dock mark didn't move")
assert(string.find(texts(), "Mech 2 is in your dock now.", 1, true))

-- A no from the server is said in its words, and nothing moves.
refusal = "Your mech has to be in its dock"
fire(button(1), "Activated")
answer()
assert(string.find(texts(), "Your mech has to be in its dock", 1, true), "Nothing says why it didn't switch")
assert(button(2).Text == "IN YOUR DOCK" and pageDraft.has(1), "A refused switch moved something")
refusal = nil

-- A slot bought in the shop shows without opening the page again, also while the thanks hide the window.
table.insert(serverBuilds, table.clone(second))
isShown = false
fire(attributes, "Purchases")
isShown = true
page.refresh()
assert(page.count() == 3 and button(3).Text == "PILOT THIS", "The bought slot doesn't show")
assert(#locked() == 1, "Three mechs: one locked card fills the line")

-- One slot, and six: there is always a locked card, and they fill the last line of four.
for _, case in { { 1, 3 }, { 6, 2 } } do
	local mechs, expected = case[1], case[2]
	serverBuilds, serverAt = {}, 1
	for _ = 1, mechs do
		table.insert(serverBuilds, table.clone(second))
	end
	page.load()
	assert(page.count() == mechs and #locked() == expected, `{mechs} mechs: not {expected} locked cards`)
end
print("ok: saved mechs can be switched, and none is lost or overwritten")
