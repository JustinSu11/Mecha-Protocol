-- The weapon row and the crosshair ask about your mech's weapons in every frame. A mech can have 400 parts, so they read
-- them once and again only when it gains or loses a part. Both screens run with the game's real code. Roblox is a
-- stand-in: a screen's pieces take anything, and the test reads what they were told to show.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")

local Vector2, Vector3 = roblox.Vector2, roblox.Vector3

local function nothing() end

-- A piece of a screen, or anything else that only has to take what the code does with it.
local function piece(): any
	return setmetatable({ Activated = { Connect = nothing }, InputBegan = { Connect = nothing } }, {
		__index = function(self, name: string)
			local made = if name == "AbsoluteSize" or name == "AbsolutePosition" then Vector2.zero else nothing
			rawset(self, name, made)
			return made
		end,
	})
end

local function signal(): any
	local runs: { () -> () } = {}
	return {
		Connect = function(_, run: () -> ())
			table.insert(runs, run)
			return {
				Disconnect = function()
					table.remove(runs, table.find(runs, run) or 0)
				end,
			}
		end,
		Fire = function()
			for _, run in table.clone(runs) do
				run()
			end
		end,
	}
end

-- A mech with 400 parts, and how often its children were listed.
local listed = 0
local children: { any } = {}
local attributes: { [string]: any } = { Armed = true }
local changed: { [string]: any } = {}
local mech: any = {
	ChildAdded = signal(),
	ChildRemoved = signal(),
	AncestryChanged = signal(),
	IsA = function(_, class: string)
		return class == "Model"
	end,
	GetChildren = function()
		listed += 1
		return table.clone(children)
	end,
	GetAttribute = function(_, name: string)
		return attributes[name]
	end,
	GetAttributeChangedSignal = function(_, name: string)
		changed[name] = changed[name] or signal()
		return changed[name]
	end,
}
local function part(id: string): any
	local index = #children + 1
	local block = {
		Name = id,
		IsA = function(_, class: string)
			return class == "BasePart"
		end,
		GetAttribute = function(_, name: string)
			return if name == "Index" then index else nil
		end,
	}
	table.insert(children, block)
	return block
end
for _ = 1, 397 do
	part("JunkFrame")
end
local first, second = part("JunkCannon"), part("JunkCannon")
part("JunkMachineGun")

-- What the screens made, in the order they made it.
local labels: { any } = {}
local mark: any = nil
local frames: { () -> () } = {}
-- What the game wrote on the player.
local player: { [string]: any } = {}
local services: { [string]: any } = {
	Players = {
		LocalPlayer = {
			UserId = 7,
			WaitForChild = piece,
			GetAttribute = function(_, name: string)
				return player[name]
			end,
		},
	},
	RunService = {
		PreRender = {
			Connect = function(_, run: () -> ())
				table.insert(frames, run)
			end,
		},
	},
	ContextActionService = { BindAction = nothing, UnbindAction = nothing },
	UserInputService = {},
}
local mechs = {
	FindFirstChild = function()
		return mech
	end,
}

local loaded: { [string]: any }
local load: (path: string) -> any
local function folder(path: string): any
	return {
		WaitForChild = function(_, name: string)
			return if name == "Shared" then folder("src/shared") else { path = `{path}/{name}` }
		end,
		FindFirstChild = nothing,
	}
end
services.ReplicatedStorage = {
	WaitForChild = function(_, name: string)
		if name == "Shared" then
			return folder("src/shared")
		end
		return {
			IsA = function()
				return true
			end,
			FireServer = nothing,
		}
	end,
}
local function screen(): any
	return setmetatable({
		label = function()
			local made = piece()
			table.insert(labels, made)
			return made
		end,
		corner = piece,
		stroke = piece,
		view = piece,
		key = piece,
		outline = nothing,
		text = require("../src/shared/TextPx").size,
		pick = function(pc: number)
			return pc
		end,
		colors = {},
		fonts = {},
		CONTROL = "Control",
	}, { __index = piece })
end
loaded = {
	["src/client/ShopUi"] = screen(),
	["src/client/KeyNames"] = {
		onKeys = function()
			return true
		end,
	},
	["src/client/PartPreview"] = { part = nothing },
	["src/client/HangarMenu"] = {
		isOpen = function()
			return false
		end,
	},
	["src/client/TouchButtons"] = {
		boxes = function()
			return {}
		end,
	},
	["src/client/TvScale"] = {
		fit = nothing,
		at = function(at: any)
			return at
		end,
		size = function()
			return Vector2.new(1920, 1080)
		end,
	},
	["src/client/Trigger"] = {
		aimSpot = function()
			return Vector2.new(960, 540)
		end,
		aimPoint = function()
			return Vector3.new(0, 0, -100)
		end,
	},
	-- Every gun can reach the target.
	["src/shared/Barrel"] = {
		muzzle = function()
			return Vector3.zero
		end,
	},
}
function load(path: string): any
	if loaded[path] == nil then
		local environment: { [string]: any } = {
			game = {
				GetService = function(_, name: string)
					return services[name]
				end,
			},
			script = { Parent = folder("src/client") },
			workspace = {
				WaitForChild = function()
					return mechs
				end,
				GetServerTimeNow = function()
					return 0
				end,
			},
			Instance = {
				new = function()
					local made = piece()
					made.AddTag = function(self)
						mark = self
					end
					return made
				end,
			},
			require = function(module: any)
				return load(if type(module) == "string" then `src/shared/{string.sub(module, 3)}` else module.path)
			end,
		}
		for _, name in { "Vector3", "Vector2", "Color3", "UDim2", "UDim", "Enum", "CFrame" } do
			environment[name] = (roblox :: any)[name]
		end
		loaded[path] = luau.load(fs.readFile(`{path}.luau`), {
			debugName = path,
			environment = setmetatable(environment, { __index = getfenv() }),
		})()
	end
	return loaded[path]
end

load("src/client/WeaponBar").start()
load("src/client/Crosshair").start()
local function frame()
	for _, run in frames do
		run(1 / 60)
	end
end
-- The names in the weapon row, as a player reads them.
local function row(): string
	local names = {}
	for _, label in labels do
		local text = rawget(label, "Text")
		if type(text) == "string" and string.find(text, "×") then
			table.insert(names, text)
		end
	end
	return table.concat(names, ", ")
end
local function leave(block: any)
	table.remove(children, table.find(children, block) or 0)
	mech.ChildRemoved:Fire()
end

frame()
assert(row() == "CANNON ×2, MACHINE GUN ×1", `The row shows {row()}`)
assert(mark.Visible, "The crosshair shows while a gun is left")
local before = listed
for _ = 1, 100 do
	frame()
end
assert(listed == before, `100 frames without a change listed the mech's parts {listed - before} times`)

leave(first)
frame()
assert(row() == "CANNON ×1, MACHINE GUN ×1", `A cannon broke off, but the row shows {row()}`)
table.insert(children, first)
mech.ChildAdded:Fire()
frame()
assert(row() == "CANNON ×2, MACHINE GUN ×1", `The cannon was repaired, but the row shows {row()}`)

-- The server writes the kinds of the whole build on the mech, maybe after the screens first looked.
attributes.Kinds = "MachineGun Cannon"
changed.Kinds:Fire()
frame()
assert(row() == "MACHINE GUN ×1, CANNON ×2", `The keys changed, but the row shows {row()}`)

-- A mech that left is read again if it comes back.
mech.AncestryChanged:Fire()
leave(second)
frame()
assert(row() == "MACHINE GUN ×1, CANNON ×1", `The row shows {row()}`)

leave(first)
leave(children[#children])
frame()
-- Losing the last gun must not look like a broken screen: the pilot still has to see where they look.
assert(mark.Visible, "The crosshair is gone once every gun broke off")
print("ok: the weapon row and crosshair read 400 parts once, and again after a change")
