-- On a controller B goes back one step inside Stats and Clan, from a pilot's page, the invite page and a pilot's open
-- buttons, and only closes the window from the first page. The real screens run here against stand-ins for Roblox.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")

-- Every button that was made, by what it says, and the ones a screen makes itself, such as a whole line to tap.
local buttons: { [string]: any } = {}
local taps: { any } = {}

local function thing(fields: any?): any
	local values: any = fields or {}
	local runs: { (...any) -> () } = {}
	local proxy: any = newproxy(true)
	local meta = getmetatable(proxy)
	function meta.__index(_, key)
		if key == "Connect" then
			return function(_, run)
				table.insert(runs, run)
			end
		elseif key == "Fire" then
			return function(_, ...)
				for _, run in runs do
					run(...)
				end
			end
		elseif type(key) == "string" and string.sub(key, 1, 9) == "FindFirst" then
			return function() end
		end
		if values[key] == nil then
			values[key] = thing()
		end
		return values[key]
	end
	function meta.__newindex(_, key, value)
		values[key] = value
	end
	function meta.__call()
		return thing()
	end
	meta.__add, meta.__sub, meta.__mul, meta.__div = meta.__call, meta.__call, meta.__call, meta.__call
	meta.__unm = meta.__call
	function meta.__lt()
		return false
	end
	meta.__le = meta.__lt
	function meta.__len()
		return 0
	end
	function meta.__iter()
		return next, {}
	end
	return proxy
end

local shown = false
local steps: (() -> boolean)? = nil
local Pad = {
	onBack = function() end,
	tabs = function() end,
	steps = function(_, run)
		steps = run
	end,
}
-- B presses what the window on top gave Pad, and says whether it stayed open.
local function back(): boolean
	return assert(steps, "B always closes the whole window")()
end

local function load(screen: string, modules: { [string]: any }, player: any)
	local services: { [string]: any } = {
		Players = thing({
			LocalPlayer = player,
			GetPlayers = function()
				return { player }
			end,
		}),
		ReplicatedStorage = thing({
			WaitForChild = function()
				return thing({
					WaitForChild = function(_, name)
						return name
					end,
				})
			end,
		}),
	}
	local loaded = luau.load(luau.compile(fs.readFile(`src/client/{screen}.luau`)), {
		debugName = screen,
		environment = setmetatable({
			game = {
				GetService = function(_, name)
					services[name] = services[name] or thing()
					return services[name]
				end,
			},
			workspace = thing({
				GetServerTimeNow = function()
					return 0
				end,
			}),
			script = {
				Parent = {
					WaitForChild = function(_, name)
						return name
					end,
				},
			},
			require = function(name: string): any
				if not modules[name] then
					modules[name] = if fs.isFile(`src/shared/{name}.luau`)
						then (require :: any)(`../src/shared/{name}`)
						else thing()
				end
				return modules[name]
			end,
			Instance = {
				new = function(class: string)
					local made = thing({ Activated = thing() })
					if class == "TextButton" then
						table.insert(taps, made)
					end
					return made
				end,
			},
			Enum = thing(),
			UDim = thing(),
			UDim2 = thing(),
			Vector2 = thing(),
			CFrame = thing(),
			RaycastParams = thing(),
			Color3 = roblox.Color3,
			task = {
				wait = function()
					coroutine.yield()
				end,
				-- What other screens' stand-ins would start isn't run.
				spawn = function(run, ...)
					if type(run) == "function" then
						assert(coroutine.resume(coroutine.create(run), ...))
					end
				end,
				defer = function() end,
			},
		}, { __index = getfenv() }),
	})()
	assert(coroutine.resume(coroutine.create(loaded.start)))
end

local function menus(toggle: any): any
	return {
		create = function()
			return {
				toggle = toggle,
				close = thing(),
				panel = thing(),
				window = { header = thing(), body = thing(), title = thing(), frame = thing(), close = thing() },
				isShown = function()
					return shown
				end,
				canOpen = function()
					return true
				end,
				show = function()
					shown = true
				end,
				hide = function()
					shown = false
				end,
				update = function() end,
			}
		end,
	}
end
local function ui(): any
	return thing({
		HEADER_HEIGHT = 48,
		tall = function(size: number)
			return size
		end,
		tabs = function()
			return thing()
		end,
		button = function(_, words: string)
			local button = thing({ Activated = thing() })
			buttons[words] = button
			return button
		end,
	})
end
local scale = {
	size = function()
		return roblox.Vector2.new(1280, 660)
	end,
}

-- Stats: the page of another pilot, opened from the wheel over them.
local wanted = thing()
load("StatsScreen", {
	Pad = Pad,
	HangarMenu = menus(thing()),
	ShopUi = ui(),
	TvScale = scale,
	StatsLink = {
		canOpen = true,
		wanted = wanted,
		ask = function()
			return false, "Not now"
		end,
	},
}, thing({ UserId = 1 }))
wanted:Fire(2)
-- The window is drawn over stand-ins only as far as these checks need it.
assert(back(), "B on a pilot's page closes all of Stats")
assert(not back(), "B on the list of pilots doesn't close Stats")

-- Clan: the invite page, and the buttons under a pilot's line.
shown, steps = false, nil
local toggle = thing()
local clan = {
	id = "c",
	name = "Scrappers",
	tag = "SCR",
	founded = 0,
	roles = { ["1"] = "Leader", ["2"] = "Member" },
}
local pilots = {
	{ user = 1, name = "Justin", role = "Leader", online = true, score = 0 },
	{ user = 2, name = "Danny", role = "Member", online = true, score = 0 },
}
load("ClanScreen", {
	Pad = Pad,
	HangarMenu = menus(toggle),
	ShopUi = ui(),
	TvScale = scale,
	ClanLink = {
		ask = function(action: string)
			if action == "info" then
				return true, { clan = clan, pilots = pilots, score = 0, invites = {} }
			end
			return true, {}
		end,
		invites = function()
			return {}
		end,
		setInvites = function() end,
		invitesChanged = thing(),
	},
}, {
	UserId = 1,
	GetAttribute = function(_, name)
		return if name == "ClanId" then "c" else nil
	end,
	GetAttributeChangedSignal = function()
		return thing()
	end,
})
toggle.Activated:Fire()
assert(buttons.Invite, "the clan has no Invite button")
assert(not back(), "B on the clan's first page doesn't close it")
buttons.Invite.Activated:Fire()
assert(back(), "B on the invite page closes the whole window")
assert(not back(), "the invite page is still open after B")

-- A pilot's line opens their buttons.
assert(#taps > 0, "no pilot's line can be opened")
taps[#taps].Activated:Fire()
assert(buttons.Remove, "the pilot's line opened no buttons")
assert(back(), "B with a pilot's buttons open closes the whole window")
assert(not back(), "a pilot's buttons are still open after B")

print("B goes back one step")
