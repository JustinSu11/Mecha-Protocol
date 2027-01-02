--!strict
-- What the results band does: FIGHT AGAIN and its states, closing, the scores that stay open, and the table's own
-- row. The table lists every fighter by score, with the player's own row lit, and someone further down takes the last
-- row, with their place. The band is see-through, so the player's own name tag is off while it shows, or it stands
-- right behind the title. The real ResultsBand and HudText run against stand-ins for Roblox.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")
local HudText = require("../src/shared/HudText")
local Scoreboard = require("../src/shared/Scoreboard")

local function nothing() end
local made: { any } = {}
local function thing(parent: any?): any
	local listeners: { () -> () } = {}
	local item: any = { Parent = parent, Visible = true, Text = "" }
	item.Activated = {
		Connect = function(_, listener)
			table.insert(listeners, listener)
		end,
	}
	item.press = function()
		for _, listener in listeners do
			listener()
		end
	end
	setmetatable(item, {
		__index = function(_, name)
			return if name == "Parent" then nil else nothing
		end,
	})
	table.insert(made, item)
	return item
end
local colors = setmetatable({}, {
	__index = function()
		return roblox.Color3.new()
	end,
})
rawset(colors, "bone", roblox.Color3.new(1, 1, 1))

local asked: { boolean } = {}
local refusal: string? = nil
local attributes: { [string]: any } = {}
local player: any = {
	UserId = 7,
	GetAttribute = function(_, name)
		return attributes[name]
	end,
	SetAttribute = function(_, name, value)
		attributes[name] = value
	end,
}
local back: () -> () = nothing
local holdsPad: () -> boolean = function()
	return false
end
local isWindowOpen = false
local isMatchServer = false
local stepBack: () -> () = nothing
local isPhone = false
local sparks: { string } = {}
local firstSelected: () -> any = function()
	return nil
end
local modules: { [string]: any } = {
	HudText = HudText,
	Parts = require("../src/shared/Parts"),
	Scoreboard = Scoreboard,
	UiText = require("../src/shared/UiText"),
	FightQueue = {
		isMatchServer = function()
			return isMatchServer
		end,
		ask = function(join: any): (boolean, string?)
			table.insert(asked, join)
			if refusal then
				return false, refusal
			end
			attributes.Queued = if join then true else nil
			return true, nil
		end,
	},
	HangarMenu = {
		isOpen = function()
			return isWindowOpen
		end,
	},
	Tablet = {
		isOpen = function()
			return false
		end,
	},
	LevelBadge = {
		create = function(parent)
			return { frame = thing(parent), show = nothing }
		end,
	},
	Pad = {
		onBack = function(_, run)
			back = run
		end,
		panel = function(_, isOpen, run, first)
			holdsPad, stepBack, firstSelected = isOpen, run, first
		end,
	},
	PartPreview = { part = nothing, crate = nothing },
	TvScale = { limit = nothing },
	UiSparks = {
		bed = function(parent)
			return parent
		end,
		burst = function()
			table.insert(sparks, "burst")
		end,
		weld = function(_, _, _, show)
			table.insert(sparks, "weld")
			show(1)
		end,
	},
	UiImages = { icon = nothing },
	ShopUi = {
		colors = colors,
		fonts = {},
		pick = function(pc: number, touch: number)
			return if isPhone then touch else pc
		end,
		label = function(parent, text)
			local label = thing(parent)
			label.Text = text
			return label
		end,
		button = function(parent, text)
			local button = thing(parent)
			button.Text = text
			return button
		end,
		panel = thing,
		view = thing,
		list = thing,
		hug = nothing,
		corner = nothing,
		tint = nothing,
		gradeColor = function()
			return roblox.Color3.new()
		end,
		text = function(size: number)
			return size
		end,
	},
}
local shared = {
	WaitForChild = function(_, name)
		return name
	end,
}
local services: { [string]: any } = {
	GuiService = { TouchControlsEnabled = true },
	Players = { LocalPlayer = player },
	ReplicatedStorage = {
		WaitForChild = function()
			return shared
		end,
	},
}
local source = luau.compile(fs.readFile("src/client/ResultsBand.luau"))
local function load(): any
	return luau.load(source, {
		environment = {
			game = {
				GetService = function(_, name)
					return services[name]
				end,
			},
			script = { Parent = shared },
			require = function(name)
				return modules[name]
			end,
			Instance = {
				new = function()
					return thing()
				end,
			},
			task = {
				spawn = function(run)
					run()
				end,
			},
			Enum = roblox.Enum,
			Vector2 = roblox.Vector2,
			UDim2 = roblox.UDim2,
			UDim = roblox.UDim,
			Color3 = roblox.Color3,
		},
	})()
end
local band = load().create(thing())

local function isShown(item: any): boolean
	while item do
		if item.Visible == false then
			return false
		end
		item = item.Parent
	end
	return true
end
local function find(text: string): any
	for _, item in made do
		if
			type(item.Text) == "string"
			and string.find(string.upper(item.Text), string.upper(text), 1, true)
			and isShown(item)
		then
			return item
		end
	end
	return nil
end
local function press(text: string)
	assert(find(text), `There is no "{text}" to press`).press()
end

local state: HudText.State = {
	phase = "End",
	timeLeft = 8,
	players = 4,
	bots = 12,
	alive = 0,
	isReady = false,
	powerLimit = 0,
	mates = "",
	winner = "Ada",
	practiceShield = 0,
	earned = { scrap = 1, xp = 1, crates = {}, feats = {}, contracts = {}, matchRewards = {} },
	bank = 0,
	xp = 1,
	news = "",
}
local computer, phone = roblox.Vector2.new(1280, 662), roblox.Vector2.new(844, 332)
-- Whether the plate that says who destroyed the player's mech is up.
local isWrecked = false
local function show(screen: any?)
	band.show(HudText.results(state), state, screen or computer, false, isWrecked)
end
local function nextResults()
	state.phase = "Fight"
	show()
	state.phase, state.timeLeft = "End", 8
	attributes.Queued = nil
	show()
end

show()
assert(band.frame.Visible and attributes.ResultsUp == true, "No band after a match")
assert(services.GuiService.TouchControlsEnabled == false, "The jump button lies over the buttons")
assert(find("Back in the hangar by itself in") and find("<b>8</b>"), "Nothing says when it closes")
assert(firstSelected() == find("Fight again"), "A controller doesn't start on FIGHT AGAIN")
-- Justin picked sparks for the results on 2027-01-02: behind the best number and along the XP bar, once for each match.
assert(table.concat(sparks, " ") == "burst weld", `The results came with "{table.concat(sparks, " ")}"`)
show()
assert(#sparks == 2, "The sparks fly again while the results are up")

-- A window of the hangar lies over the band, so a controller and its B stay with the window.
assert(holdsPad(), "A controller can't use the results")
isWindowOpen = true
assert(not holdsPad(), "A controller is taken from the open window to the results behind it")
isWindowOpen = false

-- In a fight alone against bots the match ends with the player's own mech. The results wait until the plate that says who
-- did it is gone, and the buttons on foot already make room. In Studio on 2026-12-25 the results hid it after 0.4 seconds.
isWrecked = true
nextResults()
assert(not band.frame.Visible, "The results cover who destroyed the mech")
assert(attributes.ResultsUp == true, "The buttons on foot come up for a moment before the results")
isWrecked = false
show()
assert(band.frame.Visible and attributes.ResultsUp == true, "The results never come after the plate")

-- FIGHT AGAIN queues, says so with the clock, and can be cancelled.
press("Fight again")
assert(#asked == 1 and asked[1] == true, "FIGHT AGAIN didn't queue")
assert(find("Queued") and find("0:00") and not find("Fight again"), "It doesn't say queued")
press("Cancel")
assert(#asked == 2 and asked[2] == false and find("Fight again") and not find("QUEUED"), "Cancel didn't leave")
-- A refusal shows its reason.
refusal = "Your save is still loading"
press("Fight again")
assert(find("Your save is still loading") and find("Fight again"), "The reason doesn't show")
refusal = nil

-- B leaves the scores first, and then closes the band.
nextResults()
press("Everyone's scores")
assert(find("PLAYER") and find("MY REWARDS"), "No scores")
stepBack()
assert(band.frame.Visible and not find("PLAYER"), "B doesn't leave the scores")
stepBack()
assert(not band.frame.Visible and attributes.ResultsUp == nil, "B doesn't close the results")
assert(services.GuiService.TouchControlsEnabled == true, "The jump button stays away")
show()
assert(not band.frame.Visible, "It comes back after it was closed")
-- BACK TO HANGAR closes it too, and the next match's results come again.
nextResults()
assert(band.frame.Visible, "The next results don't come")
back()
assert(not band.frame.Visible, "BACK TO HANGAR doesn't close")

-- On a match's own server BACK TO HANGAR also moves them, and the results stay with the reason if it can't.
isMatchServer = true
nextResults()
table.clear(asked)
refusal = "Your squad is still fighting"
back()
assert(asked[1] == "home" and #asked == 1, "BACK TO HANGAR doesn't ask to go home")
assert(band.frame.Visible and find("Your squad is still fighting"), "The reason doesn't show")
-- Also while they wait for the next match.
attributes.Queued = true
show()
back()
assert(find("Your squad is still fighting"), "A queued player doesn't read why they can't go")
attributes.Queued, refusal = nil, nil
table.clear(asked)
stepBack()
assert(asked[1] == "home" and not band.frame.Visible, "B doesn't go home like BACK TO HANGAR")
isMatchServer = false
nextResults()
table.clear(asked)
back()
assert(#asked == 0 and not band.frame.Visible, "BACK TO HANGAR asks the server in a hangar")

-- Scores that are being read stay open after the server's results end, until the next match starts.
state.board, state.squad = { { squad = 1, id = 7, score = 90, dealt = 40, alive = true, name = "Pat" } }, 1
nextResults()
press("Everyone's scores")
-- With the break the server empties its scoreboard. The table being read keeps who fought.
state.board, state.squad = {}, nil
state.phase, state.timeLeft = "Break", 20
show()
assert(band.frame.Visible and find("PLAYER") and not find("Back in the hangar"), "The scores closed under the reader")
assert(find("Pat"), "The scores emptied under the reader")
-- Going back to the rewards isn't closing it. B then closes it for good.
press("My rewards")
show()
assert(band.frame.Visible and not find("PLAYER"), "MY REWARDS closed the results")
stepBack()
show()
assert(not band.frame.Visible, "The results can't be closed any more")
nextResults()
press("Everyone's scores")
state.phase = "Break"
show()
assert(band.frame.Visible)
state.phase = "Launch"
show()
assert(not band.frame.Visible, "The scores stay over the launch")
-- Without them open, it closes with the server's results.
nextResults()
state.phase = "Break"
show()
assert(not band.frame.Visible, "It stays up after the results")

-- 32 fighters in squads of `size`, and the player at `place`, or not fighting at all. Returns the names in the rows.
local function rows(screen: any, size: number, place: number?): ({ string }, { string })
	local board: { Scoreboard.Row } = {}
	for at = 1, 32 do
		local isPlayer = at == place
		table.insert(board, {
			squad = (at - 1) // size + 1,
			id = if isPlayer then 7 else 0,
			score = 1000 - at,
			dealt = 0,
			alive = false,
			name = if isPlayer then "Pat" else `Bot{at}`,
		})
	end
	state.board, state.squad = board, if place then (place - 1) // size + 1 else nil
	nextResults()
	band.show(HudText.results(state), state, screen, false, false)
	press("Everyone's scores")
	local names, lit: { string } = {}, {}
	for _, item in made do
		local row = item.Parent
		if row and row.Visible and (string.find(item.Text, "^Bot%d") or string.find(item.Text, "Pat$")) then
			table.insert(names, item.Text)
			if row.BackgroundColor3 == colors.bone then
				table.insert(lit, item.Text)
			end
		end
	end
	return names, lit
end

-- A computer's table has room for 8 fighters. Someone further down comes last in it, without a number: on 2026-12-25 the
-- title said "12th of 16" and the table "10." about the same player, because one goes by time and the other by score.
local eight = "Bot1, Bot2, Bot3, Bot4, Bot5, Bot6, Bot7, "
for _, size in { 1, 2, 3 } do
	for _, place in { 9, 32 } do
		local names, lit = rows(computer, size, place)
		assert(table.concat(names, ", ") == eight .. "Pat" and table.concat(lit) == "Pat", table.concat(names, ", "))
	end
	local names, lit = rows(computer, size, 8)
	assert(table.concat(names, ", ") == eight .. "Pat" and table.concat(lit) == "Pat", table.concat(names, ", "))
end
-- However small the screen, their own row is in it and lit.
local names, lit = rows(phone, 1, 25)
assert(names[#names] == "Pat" and table.concat(lit) == "Pat", table.concat(names, ", "))

-- A pilot with a name tag. The player gets a new body when they wake up, which can be while the results show.
local function pilot(): (any, any)
	local tag = {
		Enabled = true,
		IsA = function()
			return true
		end,
	}
	local function holds(name: string, held: any): any
		return {
			FindFirstChild = function(_, wanted)
				return if wanted == name then held else nil
			end,
		}
	end
	return holds("Head", holds("PilotTag", tag)), tag
end
local first, second
player.Character, first = pilot()
state.phase = "Fight"
show()
assert(first.Enabled, "The player's name is off without results")
state.phase = "End"
show()
assert(not first.Enabled, "The player's name stands behind the results")
player.Character, second = pilot()
show()
assert(not second.Enabled, "The new body's name stands behind the results")
state.phase = "Fight"
show()
assert(second.Enabled, "The player's name stays off after the results")

-- In a window of 706 pixels, EVERYONE'S SCORES was cut off at the left once the player queued, seen in Studio on 2026-12-25.
-- The buttons lie in the band and beside each other at any width, and stay where they are when the player queues.
isPhone, made = false, {}
band = load().create(thing())
for wide = 320, 1920, 20 do
	local before: { [string]: any } = {}
	for _, isQueued in { false, true } do
		nextResults()
		attributes.Queued = if isQueued then true else nil
		show(roblox.Vector2.new(wide, 700))
		local names = { "Everyone's scores", "Back to hangar", if isQueued then "Cancel" else "Fight again" }
		local foot = assert(find("Back to hangar"), `No way back at {wide}`).Parent
		local boxes = {}
		for index, name in names do
			local button = assert(find(name), `No {name} at {wide}`)
			-- CANCEL is in the plate that says queued.
			local box = if button.Parent == foot then button else button.Parent
			boxes[index] = box
			local left = box.Position.X.Offset
			assert(left >= 0, `{name} is cut off at the left in a window of {wide}: {left}`)
			assert(
				left + box.Size.X.Offset <= foot.Size.X.Offset,
				`{name} is cut off at the right in a window of {wide}`
			)
			if isQueued and index < 3 then
				assert(before[name].Y == box.Position.Y, `{name} jumps when the player queues in a window of {wide}`)
			end
			before[name] = box.Position
			for other = 1, index - 1 do
				local at, size = boxes[other].Position, boxes[other].Size
				local isBeside = left >= at.X.Offset + size.X.Offset or left + box.Size.X.Offset <= at.X.Offset
				local isBelow = box.Position.Y.Offset >= at.Y.Offset + size.Y.Offset
				assert(isBeside or isBelow, `{name} lies on {names[other]} in a window of {wide}`)
			end
		end
	end
end
attributes.Queued = nil

-- A Galaxy A06 on its side leaves only 264 pixels under Roblox's strip. In a preview at that size on 2026-12-24 the
-- numbers and the rewards lay on the buttons. Nothing reaches past the buttons' row or out of the band now.
back()
isPhone, made = true, {}
band = load().create(thing())
player.Character = nil
-- As full as it gets: the big number with its note and three small ones, and Scrap with the part they save for.
state.earned.best = { id = "damage", value = 2140, note = "Most in the match" }
state.earned.stats = { damage = 2140, kills = 1, parts = 6, survived = 192 }
state.goal, state.bank = "RiotMissile", 21640
nextResults()
assert(find("2,140") and find("Parts shot off") and find("21,640"), "The results aren't full")
for _, high in { 264, 300, 332 } do
	show(roblox.Vector2.new(715, high))
	local foot = find("Back to hangar").Parent
	local content, edge = foot.Parent, foot.Position.Y.Offset
	local halves = 0
	for _, item in made do
		if item.Parent == content and item ~= foot and item.Visible and item.Size then
			local top = item.Position.Y.Offset
			halves += 1
			assert(top >= 0 and top + item.Size.Y.Offset <= edge, `At {high} a half lies on the buttons: {top}, {edge}`)
		end
	end
	assert(halves == 3, `The title and the two halves aren't all there: {halves}`)
	assert(edge + foot.Size.Y.Offset <= band.frame.Size.Y.Offset, "The buttons reach out of the band")
	assert(band.frame.Size.Y.Offset <= high, "The band is higher than the screen")
end

print("ok: the results queue again, close, keep the scores open and light the player's own row")
