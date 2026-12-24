-- The line under the match results says when the results close. It can't promise a trip to the hangar: the winners are
-- already there, and a destroyed player wakes up there on their own time. The band runs with the game's real code.
-- Roblox is a stand-in: a screen's pieces take anything, and the test reads what they were told to show.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")

local function nothing() end
local pieces: { any } = {}
local function piece(): any
	local made = setmetatable({ Size = roblox.UDim2.new() }, {
		__index = function()
			return nothing
		end,
	})
	table.insert(pieces, made)
	return made
end

local Ui: any = setmetatable({
	colors = setmetatable({}, {
		__index = function()
			return roblox.Color3.new()
		end,
	}),
	fonts = {},
	text = function(size: number)
		return size
	end,
	bar = function()
		return { frame = piece(), set = nothing }
	end,
}, {
	__index = function()
		return piece
	end,
})
local modules: { [string]: any } = {
	HudText = {},
	Scoreboard = {
		sorted = function()
			return {}
		end,
	},
	UiText = { number = tostring },
	ShopUi = Ui,
	TvScale = { limit = nothing },
	UiImages = { icon = nothing },
}
local folder: any = {}
function folder.WaitForChild(_, name: string): any
	return if name == "Shared" then folder else name
end
local environment: { [string]: any } = {
	game = {
		GetService = function(_, name: string)
			return if name == "ReplicatedStorage" then folder else { LocalPlayer = {} }
		end,
	},
	script = { Parent = folder },
	Instance = { new = piece },
	require = function(name: string)
		return modules[name]
	end,
}
for _, name in { "Vector2", "Color3", "UDim2", "UDim", "Enum" } do
	environment[name] = (roblox :: any)[name]
end
local ResultsBand = luau.load(fs.readFile("src/client/ResultsBand.luau"), {
	environment = setmetatable(environment, { __index = getfenv() }),
})()

local band = ResultsBand.create(piece())
local results =
	{ title = "DEFEAT", winner = "Ada wins", won = false, scrap = 1, xp = 1, extras = "", level = 1, levelText = "" }
-- The last argument is for a player who went to practice while the match went on.
for _, isPracticing in { false, true } do
	band.show(results, roblox.Vector2.new(1920, 1080), {}, nil, 4, isPracticing)
	local found: string? = nil
	for _, made in pieces do
		local text = rawget(made, "Text")
		if type(text) == "string" and string.find(text, " IN ") then
			found = text
		end
	end
	assert(found == "CLOSES IN 4", `The line under the results says {found}`)
end
print("ok: the results say when they close")
