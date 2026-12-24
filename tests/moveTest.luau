-- A move test that is over must not start again by itself when the player moves to another server later. Seen in Studio on
-- 2026-12-24: Roblox refuses to store nil in a teleport setting, so the finished test stayed on the device.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local serde = require("@lune/serde")

local MoveStats = require("../src/shared/MoveStats")

local clock = 1_000_000
local settings: { [string]: unknown } = {}
local warnings: { string } = {}
local moves = 0

-- Anything the screens need: every field and every call gives another one.
local anything: any
anything = setmetatable({}, {
	__index = function()
		return anything
	end,
	__call = function()
		return anything
	end,
})
local services = {
	HttpService = {
		JSONEncode = function(_, value: unknown): string
			return serde.encode("json", value :: any)
		end,
		JSONDecode = function(_, text: string): unknown
			return serde.decode("json", text)
		end,
	},
	TeleportService = {
		SetTeleportSetting = function(...: unknown)
			-- As Roblox answered in Studio.
			assert(select(3, ...) ~= nil, "Argument 2 missing or nil")
			local _, key, value = ...
			settings[key :: string] = value
		end,
		GetTeleportSetting = function(_, key: string): unknown
			return settings[key]
		end,
	},
}

-- The player's scripts start on a server, which happens after every move.
local function join()
	local script = { Parent = {
		WaitForChild = function()
			return anything
		end,
	} }
	local environment = {
		game = {
			GetService = function(_, name: string)
				if name == "ReplicatedStorage" then
					return {
						WaitForChild = function()
							return {
								WaitForChild = function(_, module: string)
									return if module == "MoveStats" then MoveStats else anything
								end,
							}
						end,
					}
				end
				return (services :: any)[name] or anything
			end,
		},
		DateTime = {
			now = function()
				return { UnixTimestampMillis = clock }
			end,
		},
		script = script,
		require = function(module)
			return module
		end,
		warn = function(message: string)
			table.insert(warnings, message)
		end,
		task = {
			wait = function()
				-- The test goes on from here, so it did start.
				moves += 1
				error("stop")
			end,
			spawn = function() end,
		},
	}
	local MoveTest = luau.load(fs.readFile("src/client/MoveTest.luau"), { environment = environment :: any })()
	pcall(MoveTest.start, {})
end

-- A test that waits for its arrival goes on after the move.
local waiting: MoveStats.State = { moves = { { kind = "out", asked = clock - 5000, tries = 1 } }, stop = false }
settings.MoveTest = serde.encode("json", waiting)
join()
local wentOn = moves > 0 or #warnings > 0 or settings.MoveTest ~= serde.encode("json", waiting)
assert(wentOn, "A running test didn't go on after its move")

-- One that is over is gone, also for the next moves.
settings.MoveTest =
	serde.encode("json", { moves = { { kind = "out", asked = clock - 5000, tries = 1, script = 5 } }, stop = true })
table.clear(warnings)
join()
assert(#warnings == 0, `The test couldn't be put away: {warnings[1]}`)
local left = settings.MoveTest
assert(
	type(left) == "string" and not pcall(serde.decode, "json" :: any, left),
	"A finished test is still on the device"
)

print("ok: a finished move test stays finished")
