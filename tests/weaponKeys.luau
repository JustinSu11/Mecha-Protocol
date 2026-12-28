-- A mech can carry more kinds of weapon than there are number keys. The tenth is on 0, as in most games, and the row
-- with every kind stays on the screen. The row runs with the game's real code. Roblox is a stand-in: a screen's pieces
-- take anything, and the test reads what they were told to show.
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
-- Whether a window such as the shop is up over the mech.
local isWindowOpen = false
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
-- Eleven kinds of weapon, in build order.
for _, id in
	{
		"JunkMachineGun",
		"JunkCannon",
		"JunkScattergun",
		"JunkRailgun",
		"JunkMortar",
		"JunkFlak",
		"JunkLauncher",
		"JunkMissile",
		"JunkSeeker",
		"JunkDrone",
		"JunkFist",
	}
do
	part(id)
end

-- What the game bound to keys, what it asked the server for, and how big the screen is.
local bound: { [string]: any } = {}
local asked: string? = nil
local screenSize = Vector2.new(1920, 1080)
local badges: { any } = {}
local rowFrame: any = nil

-- What the screens made, in the order they made it.
local labels: { any } = {}
local mark: any = nil
local frames: { () -> () } = {}
local services: { [string]: any } = {
	Players = { LocalPlayer = { UserId = 7, WaitForChild = piece } },
	RunService = {
		PreRender = {
			Connect = function(_, run: () -> ())
				table.insert(frames, run)
			end,
		},
	},
	ContextActionService = {
		BindAction = function(_, name: string, run: any, _: boolean, ...: any)
			bound[name] = { run = run, keys = { ... } }
		end,
		UnbindAction = nothing,
	},
	UserInputService = {},
	-- The strip with Roblox's own buttons.
	GuiService = {
		GetGuiInset = function()
			return Vector2.new(0, 58)
		end,
	},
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
			FireServer = function(_, kind: string)
				asked = kind
			end,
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
		key = function()
			local made = piece()
			table.insert(badges, made)
			return made
		end,
		outline = nothing,
		text = function(size: number)
			return size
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
			return isWindowOpen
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
			return screenSize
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
					-- The row is the piece the code names "Kinds".
					setmetatable(made, {
						__index = getmetatable(made).__index,
						__newindex = function(self, name: string, value: any)
							rawset(self, name, value)
							if name == "Name" and value == "Kinds" then
								rowFrame = self
							end
						end,
					})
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
local function frame()
	for _, run in frames do
		run()
	end
end
frame()

-- Presses a key as a player does.
local Enum = roblox.Enum
local function press(key: any): string?
	asked = nil
	local pickAction = assert(bound.PickWeapon, "The number keys aren't bound")
	assert(table.find(pickAction.keys, key), `Nothing listens to the {key.Name} key`)
	pickAction.run("PickWeapon", Enum.UserInputState.Begin, { KeyCode = key })
	return asked
end
assert(press(Enum.KeyCode.Nine) == "Seeker", `9 picks {asked}`)
assert(press(Enum.KeyCode.Zero) == "Drone", `0 picks {asked}, not the tenth kind`)

for at = 1, 9 do
	assert(badges[at].Text == tostring(at), `Kind {at} shows the key {badges[at].Text}`)
end
assert(badges[10].Visible and badges[10].Text == "0", "The tenth kind shows no 0 key")
assert(not badges[11].Visible, "The eleventh kind shows a key that no key matches")

-- With a window open over the mech, its number keys and the D-pad are the window's: the shop's tabs are 1 to 6.
isWindowOpen = true
for name, key in { PickWeapon = Enum.KeyCode.Two, NextWeapon = Enum.KeyCode.DPadRight } do
	asked = nil
	local result = bound[name].run(name, Enum.UserInputState.Begin, { KeyCode = key })
	assert(result == Enum.ContextActionResult.Pass, `{key.Name} doesn't reach the open window`)
	assert(asked == nil, `{key.Name} switched weapons behind the open window`)
end
isWindowOpen = false

-- The server hears the pick, and then the pilot picks the last kind.
attributes.Weapon = "Drone"
frame()

-- The row and the picked kind's name stay on a PC, a phone on its side and an upright phone.
for _, size in { Vector2.new(1920, 1080), Vector2.new(705, 280), Vector2.new(359, 700) } do
	screenSize = size
	attributes.Weapon = "Fist"
	frame()
	local wide, position = rowFrame.Size.X.Offset, rowFrame.Position
	local left = position.X.Scale * size.X + position.X.Offset - rowFrame.AnchorPoint.X * wide
	assert(left >= 0 and left + wide <= size.X, `The row runs from {left} to {left + wide} on a screen {size.X} wide`)
	local name = labels[#labels]
	local each = wide / 11
	local middle = left + 10 * each + each * name.Position.X.Scale + name.Position.X.Offset
	local over = middle + name.Size.X.Offset / 2 - size.X
	assert(name.Visible and over <= 0, `The last kind's name runs {over} pixels off a screen {size.X} wide`)
end
print("ok: the tenth kind of weapon is on 0, and a row of eleven stays on the screen")
