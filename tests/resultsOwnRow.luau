--!strict
-- The results table lists every fighter by score, with the player's own row lit. The band is too short for all of
-- them, so someone further down takes the last row, with their place. The real ResultsBand runs against stand-ins.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")
local Scoreboard = require("../src/shared/Scoreboard")

local made: { any } = {}
local function thing(parent: any?): any
	local item: any = { Parent = parent, Visible = true, Text = "" }
	table.insert(made, item)
	return item
end
local colors = setmetatable({}, {
	__index = function()
		return roblox.Color3.new()
	end,
})
rawset(colors, "bone", roblox.Color3.new(1, 1, 1))
-- Two pilots with a name over their heads, and one whose body hasn't arrived.
local function pilot(): (any, any)
	local label = {
		Visible = true,
		IsA = function(_, class)
			return class == "TextLabel"
		end,
	}
	local function holding(name: string, child: any): any
		return {
			FindFirstChild = function(_, wanted)
				return if wanted == name then child else nil
			end,
		}
	end
	return { Character = holding("Head", holding("PilotTag", holding("Label", label))) }, label
end
local own, ownName = pilot()
local rival, rivalName = pilot()
local pilots = { own, rival, {} }
local modules: { [string]: any } = {
	HudText = require("../src/shared/HudText"),
	Scoreboard = Scoreboard,
	UiText = require("../src/shared/UiText"),
	TvScale = { limit = function() end },
	UiImages = { icon = function() end },
	ShopUi = {
		colors = colors,
		fonts = {},
		PANEL_FADE = 0,
		label = function(parent, text)
			local label = thing(parent)
			label.Text = text
			return label
		end,
		list = function(parent)
			return thing(parent)
		end,
		fade = function() end,
		text = function(size)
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
	Players = {
		LocalPlayer = { UserId = 7 },
		GetPlayers = function()
			return pilots
		end,
	},
	ReplicatedStorage = {
		WaitForChild = function()
			return shared
		end,
	},
}
local ResultsBand = luau.load(luau.compile(fs.readFile("src/client/ResultsBand.luau")), {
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
		Enum = roblox.Enum,
		Vector2 = roblox.Vector2,
		UDim2 = roblox.UDim2,
		UDim = roblox.UDim,
		Color3 = roblox.Color3,
	},
})()
local band = ResultsBand.create(thing())

local results =
	{ title = "DEFEAT", won = false, winner = "", scrap = 0, xp = 0, extras = "", level = 2, levelText = "" }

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
	band.show(results, screen, board, if place then (place - 1) // size + 1 else nil, 5, false)
	local names, lit: { string } = {}, {}
	for _, item in made do
		local row = item.Parent
		if row and row.Visible and (string.find(item.Text, "Bot%d") or string.find(item.Text, "Pat")) then
			table.insert(names, item.Text)
			if row.BackgroundColor3 == colors.bone then
				table.insert(lit, item.Text)
			end
		end
	end
	return names, lit
end

local computer, phone = roblox.Vector2.new(1920, 1022), roblox.Vector2.new(844, 332)
local function check(screen: any, size: number, place: number?, shown: string, mine: string)
	local names, lit = rows(screen, size, place)
	local got = table.concat(names, ", ")
	assert(got == shown, `Squads of {size}, place {place}: the table shows {got}`)
	assert(table.concat(lit) == mine, `Squads of {size}, place {place}: lit is "{table.concat(lit)}"`)
end

local eight = "Bot1, Bot2, Bot3, Bot4, Bot5, Bot6, Bot7, "
for _, size in { 1, 2, 3 } do
	check(computer, size, 9, eight .. "9. Pat", "9. Pat")
	check(computer, size, 32, eight .. "32. Pat", "32. Pat")
	check(phone, size, 5, "Bot1, Bot2, Bot3, 5. Pat", "5. Pat")
	-- Near enough to the top, the table is as before. So is the row after someone was further down.
	check(computer, size, 8, eight .. "Pat", "Pat")
	check(phone, size, 1, "Pat, Bot2, Bot3, Bot4", "Pat")
	-- Someone who only watched has no row of their own.
	check(computer, size, nil, eight .. "Bot8", "")
end

-- No name shows through the results, and all are back once they close.
assert(not ownName.Visible and not rivalName.Visible, "A name tag shows through the results band")
band.show(nil, computer, {}, nil, 0, false)
assert(ownName.Visible and rivalName.Visible, "The name tags never came back")

print("ok: the player's own row is always in the results table")
