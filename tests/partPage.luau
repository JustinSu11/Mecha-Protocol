-- The row under a part's numbers, run as it is with stand-ins for Roblox. Justin approved on 2026-12-24: "TRY IT on a
-- part's page puts it on your own mech for a minute in the yard." TRY IT is there for the parts the shop sells, for
-- Scrap or Robux. The part a player saves for can be picked and dropped on the same page. Its words are Claude's choice.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")

local realInstance = roblox.Instance
local signals: { [any]: { () -> () } } = {}
local function signal(owner: any)
	return {
		Connect = function(_, run)
			signals[owner] = signals[owner] or {}
			table.insert(signals[owner], run)
		end,
	}
end
roblox.implementProperty("TextButton", "Activated", signal)
roblox.implementMethod("Frame", "GetPropertyChangedSignal", signal)
local function press(button: any)
	for _, run in signals[button] do
		run()
	end
end

local function make(class: string, parent: any): any
	local item = realInstance.new(class)
	item.Parent = parent
	return item
end
local scrap = 100
local Ui = {
	colors = setmetatable({}, {
		__index = function()
			return roblox.Color3.new()
		end,
	}),
	fonts = {},
	pick = function(pc: number)
		return pc
	end,
	tall = function(pixels: number)
		return pixels
	end,
	text = function(design: number)
		return design
	end,
	scrap = function()
		return scrap
	end,
	list = function() end,
	hug = function() end,
	fitText = function() end,
	pad = function() end,
	label = function(parent, text)
		local label = make("TextLabel", parent)
		label.Text = text
		return label
	end,
	button = function(parent, text)
		local button = make("TextButton", parent)
		button.Text = text
		return button
	end,
	bar = function(parent)
		return { frame = make("Frame", parent), set = function() end }
	end,
}

local goal: string? = nil
local goalChanged = {}
local picked: { string } = {}
local tried: { string } = {}
local closed = 0
local refusal: string? = nil
-- How many pixels the page has for its buttons: a PC's panel.
local wide = 400
local client = {
	ShopUi = Ui,
	HangarMenu = {
		close = function()
			closed += 1
		end,
	},
	PartGoalAsk = {
		set = function(id: string)
			table.insert(picked, id)
			goal = if id == "" then nil else id
			for _, run in signals[goalChanged] do
				run()
			end
			return true
		end,
	},
	TestDrive = {
		try = function(id: string): (boolean, string?)
			table.insert(tried, id)
			return refusal == nil, refusal
		end,
	},
	TvScale = {
		size = function()
			return { X = wide }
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
local bytecode = luau.compile(fs.readFile("src/client/PartSheet.luau"))
local PartSheet: any = luau.load(bytecode, {
	debugName = "PartSheet",
	environment = {
		game = {
			GetService = function(_, name: string)
				return if name == "Players"
					then {
						LocalPlayer = {
							GetAttribute = function()
								return goal
							end,
							GetAttributeChangedSignal = function()
								return signal(goalChanged)
							end,
						},
					}
					else { WaitForChild = named }
			end,
		},
		script = { Parent = named() },
		require = function(name: string): any
			return client[name] or (require :: any)(`../src/shared/{name}`)
		end,
		Instance = realInstance,
		UDim = roblox.UDim,
		UDim2 = roblox.UDim2,
		Vector2 = roblox.Vector2,
		Enum = roblox.Enum,
		utf8 = utf8,
	},
})()

local panel = realInstance.new("Frame")
local buy = make("TextButton", panel)
local row = PartSheet.row(panel, 2, buy)

-- The visible button or label with these words, or nothing.
local function shown(words: string): any
	for _, item in row.frame:GetDescendants() do
		if (item:IsA("TextLabel") or item:IsA("TextButton")) and item.Text == words then
			local at: any = item
			while at and at ~= panel and at.Visible do
				at = at.Parent
			end
			if at == panel then
				return item
			end
		end
	end
	return nil
end

assert(not row.frame.Visible, "The row shows with no part")
row.show("SalvageCannon")
assert(shown("TRY IT") and shown("SAVE FOR THIS"), "A part Scrap buys can't be tried or saved for")
assert(shown("Try it: 60 seconds in the yard, on your own mech."), "Nothing says what TRY IT does")
assert(buy.Parent.Parent == row.frame and buy.Position.X.Offset > 0, "BUY doesn't stand beside TRY IT")

-- An upright iPad's page is 287 pixels wide. BUY 24,000 SCRAP took 137 of them, and stood out of its button there.
wide = 287
row.show("RiotMissile")
local tryIt = shown("TRY IT")
assert(wide + buy.Size.X.Offset >= 137 + 2 * 8, "BUY's words don't fit in it on an upright iPad")
assert(tryIt.Size.X.Offset <= buy.Position.X.Offset and tryIt.Size.X.Offset >= 80, "TRY IT is too small or under BUY")
wide = 400

-- A part that costs Robux can be tried, but Scrap can't be saved for it.
row.show("WarlordCannon")
assert(shown("TRY IT") and not shown("SAVE FOR THIS"), "A Robux part can't be tried, or can be saved for")
assert(buy.Position.X.Offset > 0, "BUY doesn't stand beside TRY IT for a Robux part")

-- A free block, and a part that only crates give, have neither.
for _, id in { "JunkCube", "ForbiddenCannon" } do
	row.show(id)
	assert(not shown("TRY IT") and not shown("SAVE FOR THIS"), `{id} can be tried or saved for`)
	assert(buy.Position.X.Offset == 0, "BUY leaves room for a button that isn't there")
end

-- Picking the goal, then dropping it.
row.show("SalvageCannon")
press(shown("SAVE FOR THIS"))
assert(picked[1] == "SalvageCannon" and shown("YOUR GOAL") and not shown("SAVE FOR THIS"), "The goal wasn't picked")
assert(shown("1,180 Scrap to go, about 1 good fight"), "Nothing says how far it is")
scrap = 1280
row.show("SalvageCannon")
assert(shown("Ready to buy"), "A goal they can pay for isn't ready")
press(shown("X"))
assert(picked[2] == "" and shown("SAVE FOR THIS") and not shown("YOUR GOAL"), "The goal can't be dropped")

-- TRY IT closes the shop when it works, and says why when it doesn't.
refusal = "Your mech has no room for it"
press(shown("TRY IT"))
assert(tried[1] == "SalvageCannon" and closed == 0 and shown(refusal), "A refused try says nothing")
row.show("SalvageLeg")
assert(not shown(refusal), "Another part keeps the last one's refusal")
refusal = nil
press(shown("TRY IT"))
assert(tried[2] == "SalvageLeg" and closed == 1, "The shop stays in front of the mech")

-- What the screen says about a purchase shows on the row.
row.show("SalvageLeg", "Bought one.")
assert(shown("Bought one."))
print("ok: a part's page offers TRY IT and the goal for the parts the shop sells")
