--!strict
-- The thanks after a Robux purchase says where the thing is or when it starts (2027-01-01). The real PurchaseShow runs
-- here against stand-ins, both where only words appear at the top and with the show in the dock.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local Products = require("../src/shared/Products")

local shown: { string } = {}
local handle: (id: unknown, isGift: unknown) -> ()
local prompts = { Enabled = false }
local later: { () -> () } = {}

local function gui(): any
	return { Destroy = function() end }
end
local function thing(): any
	return setmetatable({}, {
		__index = function()
			return function() end
		end,
	})
end
local services: { [string]: any } = {
	Players = {
		LocalPlayer = {
			GetAttribute = function() end,
			WaitForChild = function()
				return {}
			end,
		},
	},
	ProximityPromptService = prompts,
	ReplicatedStorage = {
		WaitForChild = function(_, name: string): any
			return if name == "Shared"
				then {
					WaitForChild = function(_, module)
						return module
					end,
				}
				else {
					IsA = function()
						return true
					end,
					OnClientEvent = {
						Connect = function(_, run)
							handle = run
						end,
					},
				}
		end,
	},
}
local modules: { [string]: any } = {
	CrateScene = {
		thank = function()
			-- The words of the show come a moment after it starts.
			for _, run in later do
				run()
			end
			table.clear(later)
			return true
		end,
	},
	HangarMenu = {
		tuck = function()
			return function() end
		end,
	},
	RevealScreen = { show = function() end },
	ShopUi = {
		colors = {},
		fonts = {},
		PANEL_FADE = 0,
		text = function(size: number)
			return size
		end,
		pick = function(pc: number)
			return pc
		end,
		label = function(_, words: string)
			table.insert(shown, words)
			return {}
		end,
		pad = function() end,
		corner = function() end,
		stroke = function() end,
		pop = function() end,
	},
	TvScale = { fit = function() end },
}
local PurchaseShow = luau.load(luau.compile(fs.readFile("src/client/PurchaseShow.luau")), {
	environment = setmetatable({
		game = {
			GetService = function(_, name: string)
				return services[name]
			end,
		},
		script = {
			Parent = {
				WaitForChild = function(_, name: string)
					return name
				end,
			},
		},
		require = function(name: string): any
			return modules[name] or (require :: any)(`../src/shared/{name}`)
		end,
		Instance = { new = gui },
		UDim2 = thing(),
		Vector2 = thing(),
		Enum = { AutomaticSize = {}, TextXAlignment = {} },
		task = {
			wait = function() end,
			delay = function(_, run)
				table.insert(later, run)
			end,
		},
	}, { __index = getfenv() }),
})()
PurchaseShow.start()

-- Everything the thanks for one purchase wrote.
local function thanks(kind: Products.Kind, id: string, isGift: boolean?): string
	table.clear(shown)
	local offer = assert(Products.offers(kind, id)[1], `No product for {kind} {id}`)
	handle(offer.product, isGift == true)
	return table.concat(shown, "\n")
end

local cases: { { kind: Products.Kind, id: string, where: string } } = {
	{ kind = "Palette", id = "Frostbite", where = "Paint" },
	{ kind = "Finish", id = "Foil", where = "Paint" },
	{ kind = "Look", id = "Overgrown", where = "Wear it: Shop, Extras, Looks" },
	{ kind = "Banner", id = "Wreck", where = "It is on already" },
	{ kind = "MechSlot", id = "", where = "Your parts, Mechs" },
	{ kind = "Crate", id = "Rustbox", where = "Shop, Crates" },
	{ kind = "Overtime", id = "", where = "next fight" },
	{ kind = "StarterPack", id = "", where = "Your parts" },
	{ kind = "Pack", id = "Welder", where = "Colors in Paint, slot in Your parts" },
	{ kind = "Pack", id = "Looks", where = "Shop, Extras, Looks" },
	{ kind = "Clan", id = "", where = "Clan window" },
	{ kind = "ServerBoost", id = "XP", where = "30 minutes" },
}
for _, inDock in { false, true } do
	prompts.Enabled = inDock
	for _, case in cases do
		-- A new clan only ever gets words, so its window stays open.
		local said = thanks(case.kind, case.id)
		assert(string.find(said, case.where, 1, true), `{case.kind} {case.id} doesn't say "{case.where}": "{said}"`)
	end
end
prompts.Enabled = false
local gift = thanks("Finish", "Foil", true)
assert(not string.find(gift, "Paint", 1, true), `A gift says where the friend's thing is: "{gift}"`)
print("ok: the thanks says where the thing is")
