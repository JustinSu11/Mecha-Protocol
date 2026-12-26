-- A squad or clan invite doesn't drop over the builder: it waits until the player leaves, and one that ran out meanwhile
-- never shows. The real SquadAlert, ClanAlert and ClanLink run here against stand-ins for Roblox.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")
local Clans = require("../src/shared/Clans")
local UiText = require("../src/shared/UiText")

local now = 1000
local prompts = { Enabled = true }

local function signal()
	local runs: { (...any) -> () } = {}
	return {
		Connect = function(_, run)
			table.insert(runs, run)
		end,
		Fire = function(_, ...)
			for _, run in runs do
				run(...)
			end
		end,
	}
end
local function thing(fields: any?): any
	local values: any = fields or {}
	local proxy: any = newproxy(true)
	local meta = getmetatable(proxy)
	function meta.__index(_, key)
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
	meta.__add = meta.__call
	return proxy
end

local squadArrived, clanArrived = signal(), signal()
local function remote(event: any?)
	return {
		OnClientEvent = event,
		IsA = function()
			return true
		end,
	}
end
local remotes: { [string]: any } =
	{ SquadInvite = remote(), SquadInvited = remote(squadArrived), ClanInvite = remote(clanArrived) }
local ReplicatedStorage = {
	WaitForChild = function(_, name)
		if name == "Shared" then
			return {
				WaitForChild = function(_, module)
					return module
				end,
			}
		end
		return remotes[name]
	end,
}
-- The cards' screens, by name.
local screens: { [string]: any } = {}
local player = {
	UserId = 1,
	WaitForChild = function()
		return {
			FindFirstChild = function(_, name: string)
				return screens[name]
			end,
		}
	end,
}
local services: { [string]: any } = {
	ReplicatedStorage = ReplicatedStorage,
	ProximityPromptService = prompts,
	Players = {
		LocalPlayer = player,
		PlayerRemoving = signal(),
		GetPlayerByUserId = function() end,
	},
}

-- The card of each alert, by the name of its screen.
local cards: { [string]: any } = {}
-- Whether the screen has room for one card only, and below what each card was told to stand.
local isPhone = false
local reached: { [string]: number } = {}
local InviteAlert = {
	create = function(name: string)
		local card = thing({ Visible = false, Position = { Y = { Offset = 60 } }, Size = { Y = { Offset = 100 } } })
		cards[name] = card
		local attributes: { [string]: any } = {}
		screens[name] = {
			SetAttribute = function(_, key: string, value: any)
				attributes[key] = value
			end,
			GetAttribute = function(_, key: string)
				return attributes[key]
			end,
		}
		return {
			gui = screens[name],
			card = card,
			from = thing(),
			name = thing(),
			fill = thing(),
			no = thing({ Activated = signal() }),
			join = thing({ Activated = signal() }),
			place = function(above: number)
				reached[name] = above
			end,
			isAlone = function()
				return isPhone
			end,
		}
	end,
}
local modules: { [string]: any } = {
	Clans = Clans,
	UiText = UiText,
	InviteAlert = InviteAlert,
	HangarMenu = {
		isOpen = function()
			return false
		end,
		showsResults = function()
			return false
		end,
	},
}

-- Each alert's own loop, which waits between two looks.
local loops: { thread } = {}
local function load(name: string)
	return luau.load(luau.compile(fs.readFile(`src/client/{name}.luau`)), {
		debugName = name,
		environment = setmetatable({
			game = {
				GetService = function(_, service)
					return services[service] or thing()
				end,
			},
			workspace = {
				WaitForChild = function()
					return {
						FindFirstChild = function() end,
					}
				end,
				GetServerTimeNow = function()
					return now
				end,
			},
			script = {
				Parent = {
					WaitForChild = function(_, module)
						return module
					end,
				},
			},
			require = function(module: string): any
				modules[module] = modules[module] or thing()
				return modules[module]
			end,
			Instance = {
				new = function()
					local made = signal()
					return {
						Event = made,
						Fire = function(_, ...)
							made:Fire(...)
						end,
					}
				end,
			},
			UDim2 = roblox.UDim2,
			Color3 = roblox.Color3,
			task = {
				wait = function()
					coroutine.yield()
				end,
			},
		}, { __index = getfenv() }),
	})()
end
modules.ClanLink = load("ClanLink")
modules.ClanLink.start()
local squadAlert, clanAlert = load("SquadAlert"), load("ClanAlert")
for name, run in
	{
		SquadAlert = squadAlert.start,
		ClanAlert = function()
			clanAlert.start("FFFFFF", function() end)
		end,
	}
do
	local loop = coroutine.create(run)
	assert(coroutine.resume(loop))
	table.insert(loops, loop)
	assert(cards[name], `{name} made no card`)
end

local function look()
	for _, loop in loops do
		assert(coroutine.resume(loop))
	end
end
local function invite()
	squadArrived:Fire({ id = 2, name = "Danny", ends = now + 60 })
	clanArrived:Fire({
		clan = "a",
		name = "Scrappers",
		tag = "SCR",
		from = "Danny",
		size = 2,
		expires = now + Clans.INVITE_SECONDS,
	})
	look()
end
local function shows(): (boolean, boolean)
	return cards.SquadAlert.Visible, cards.ClanAlert.Visible
end

-- The builder turns the prompts off while it is open.
prompts.Enabled = false
invite()
local squad, clan = shows()
assert(not squad, "a squad invite covers the builder")
assert(not clan, "a clan invite covers the builder")
now += 30
prompts.Enabled = true
look()
squad, clan = shows()
assert(squad and clan, "an invite that is still open is gone after the builder")

-- One that runs out while the player builds never pops up.
prompts.Enabled = false
look()
now += 600
prompts.Enabled = true
look()
squad, clan = shows()
assert(not squad and not clan, "an invite that ran out pops up after the builder")

-- One that is up goes away as the builder opens.
invite()
squad, clan = shows()
assert(squad and clan, "an invite doesn't show in the hangar")
prompts.Enabled = false
look()
squad, clan = shows()
assert(not squad and not clan, "an invite stays over the builder")

prompts.Enabled = true
look()
look()
assert(reached.SquadAlert == 160, "the squad's card doesn't stand below the clan's")

-- A phone on its side has room for one card. The squad's goes first, and then the clan's still has its turn.
isPhone = true
look()
look()
squad, clan = shows()
assert(squad and not clan, "two invites lie on top of each other on a phone")
assert(reached.SquadAlert == 0, "the squad's card leaves room for one that isn't there")
now += 61
look()
look()
squad, clan = shows()
assert(not squad and clan, "the clan's invite doesn't come after the squad's")

print("Invites wait until the builder closes, and for each other on a phone")
