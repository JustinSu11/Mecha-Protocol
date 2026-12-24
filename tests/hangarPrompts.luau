--!strict
-- Watching a fight, E goes to the next mech. On 2026-12-24 it also plugged the player into their own mech, because their
-- pilot was still near their rig. So the prompts are out of reach while watching, and back afterwards.
local fs = require("@lune/fs")
local luau = require("@lune/luau")

local watching: string? = nil
local show: ((any) -> ())? = nil
local services: { [string]: any } = {
	Players = {
		LocalPlayer = {
			UserId = 7,
			GetAttribute = function()
				return watching
			end,
		},
	},
	ProximityPromptService = {
		PromptShown = {
			Connect = function(_, listener)
				show = listener
			end,
		},
		PromptHidden = { Connect = function() end },
	},
}
local HangarPrompts = luau.load(luau.compile(fs.readFile("src/client/HangarPrompts.luau")), {
	environment = {
		game = {
			GetService = function(_, name)
				return services[name]
			end,
		},
		script = { Parent = { WaitForChild = function() end } },
		require = function()
			return {
				isOpen = function()
					return false
				end,
			}
		end,
		task = {
			wait = function()
				coroutine.yield()
			end,
		},
	},
})()
local loop = coroutine.create(HangarPrompts.start)
local function look()
	assert(coroutine.resume(loop))
end
local prompt = {
	Name = "PilotPrompt",
	MaxActivationDistance = 10,
	GetAttribute = function()
		return 7
	end,
}
look()
assert(show, "Nothing listens for prompts")(prompt)
look()
assert(prompt.MaxActivationDistance == 10, "The player can't get into their mech")
watching = "8"
look()
assert(prompt.MaxActivationDistance == 0, "E gets a spectator into their own mech")
watching = nil
look()
assert(prompt.MaxActivationDistance == 10, "After watching, the player can't get into their mech")

-- The server doesn't trust that. Pressed together with WATCH, E still got them into their mech, and took the seat along.
local docks = fs.readFile("src/server/Docks.luau")
local from = assert(string.find(docks, "function Docks.board", 1, true))
local to = assert(string.find(docks, "bay.piloting = true", from, true))
local before = string.sub(docks, from, to)
assert(string.find(before, '"Watching") ~= nil', 1, true), "The server lets a spectator pilot")
assert(string.find(before, "humanoid.SeatPart", 1, true), "The server lets someone in a seat pilot")

print("hangarPrompts: ok")
