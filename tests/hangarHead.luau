--!strict
-- The top right of the hangar: texts that share a line never stand on each other, whatever the numbers and names. The
-- real HangarHead runs against stand-ins for Roblox, on a PC and on a phone.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")
local TextPx = require("../src/shared/TextPx")

local function nothing() end

local function run(isPhone: boolean)
	local made: { any } = {}
	local function thing(): any
		local signal = { Connect = nothing }
		local item: any = { Text = "", Visible = true, Activated = signal, Size = roblox.UDim2.new() }
		item.GetPropertyChangedSignal = function()
			return signal
		end
		setmetatable(item, {
			__index = function()
				return nothing
			end,
		})
		table.insert(made, item)
		return item
	end
	local anything = setmetatable({}, {
		__index = function()
			return roblox.Color3.new()
		end,
	})
	local modules: { [string]: any } = {
		EdgeColumn = require("../src/shared/EdgeColumn"),
		PartGoal = require("../src/shared/PartGoal"),
		PartPrices = require("../src/shared/PartPrices"),
		Parts = require("../src/shared/Parts"),
		TextPx = TextPx,
		UiText = require("../src/shared/UiText"),
		HangarMenu = { open = nothing },
		BuyButton = {
			tag = function()
				return { frame = thing(), show = nothing }
			end,
		},
		HoverFlip = { watch = nothing },
		LevelBadge = {
			create = function()
				return { frame = thing(), show = nothing }
			end,
		},
		Pad = { addMenu = nothing },
		PartPreview = { part = nothing },
		TopStrip = {
			follow = nothing,
			taken = function()
				return 0, 0
			end,
		},
		TvScale = {
			size = function()
				return roblox.Vector2.new(844, 390)
			end,
		},
		ShopUi = {
			colors = anything,
			fonts = anything,
			PANEL_FADE = 0.1,
			pick = function(pc: number, phone: number)
				return if isPhone then phone else pc
			end,
			text = function(pc: number, phone: number)
				return TextPx.size(pc, isPhone, phone)
			end,
			label = function(parent: any)
				local item = thing()
				item.Parent = parent
				return item
			end,
			panel = thing,
			view = thing,
			art = thing,
			paintArt = nothing,
			list = thing,
			hug = nothing,
			stroke = thing,
			bar = function()
				return { frame = thing(), set = nothing }
			end,
			scrapPill = function()
				return thing(), nothing
			end,
			gradeColor = function()
				return roblox.Color3.new()
			end,
		},
	}
	local shared = {
		WaitForChild = function(_, name)
			return name
		end,
	}
	local HangarHead = luau.load(luau.compile(fs.readFile("src/client/HangarHead.luau")), {
		environment = {
			game = {
				GetService = function()
					return {
						WaitForChild = function()
							return shared
						end,
					}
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
			NumberSequence = { new = nothing },
			NumberSequenceKeypoint = { new = nothing },
		},
	})()
	local function find(pattern: string): any
		for _, item in made do
			if string.find(item.Text, pattern) then
				return item
			end
		end
		error(`Nothing says {pattern}`)
	end
	-- The letters of docs/screens/ten: a PC's, and a phone's.
	local small, levelLetters = if isPhone then 11 else 13, if isPhone then 11 else 15

	-- A long name with a saving of four digits, and READY once the Scrap is there, however full the purse.
	local goal = HangarHead.goal(thing())
	for _, scrap in { 1240, 10000000 } do
		goal.show("StreetSpiderLeg2", scrap)
		local name, count = find("BILLBOARD CRAWLER"), find(if scrap > 1000000 then "^READY$" else "^%d[%d,/ ]*$")
		local kept = -name.Size.X.Offset
		assert(kept >= TextPx.number(count.Text, small), `The part's name runs into "{count.Text}"`)
	end

	-- Levels never end, so the level and its XP have to fit side by side at three and four digits too.
	local row = HangarHead.level(thing())
	for _, level in { 2, 100, 1000 } do
		row.show(level, 0.5, "2,149 / 2,150", 0)
		local title, xp = find(`^LEVEL {level}$`), find("XP$")
		local words = title.Parent
		local needs = TextPx.capitals(title.Text, levelLetters) + TextPx.number(xp.Text, small)
		assert(words.Size.X.Offset >= needs, `"{title.Text}" and "{xp.Text}" stand on each other`)
	end

	-- With a purse of eight digits the level reaches so far in that "CLOAK READY" below FIGHT was cut to "CLOA" on a phone
	-- on its side. The lines there stand below the level, so its width doesn't count.
	if isPhone then
		local text, level = TextPx.capitals("Cloak ready", 14), 340
		assert(HangarHead.middle(thing(), 60, level) - 24 >= text, "The level cuts off the lines below FIGHT")
		assert(HangarHead.middle(thing(), -40, level) == 844 - 2 * level, "The lines beside the level run into it")
	end
end

run(false)
run(true)
print("ok: the hangar's level and part goal keep their texts apart")
