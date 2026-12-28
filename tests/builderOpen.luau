--!strict
-- Runs the real way into the builder. It only opens while the mech stands in its dock, because nothing built from the
-- cockpit can be saved. See "Building only works while the mech is docked" in docs/DESIGN.md.
local fs = require("@lune/fs")
local luau = require("@lune/luau")

-- A stand-in for anything: every field is another one, and calling it gives one more.
local function anything(): any
	return setmetatable({}, {
		__index = function(self, key)
			local made = anything()
			rawset(self, key, made)
			return made
		end,
		__call = anything,
	})
end

-- How often the builder turned the prompts off, which it does each time it opens.
local hidden = 0
local state: { [string]: any } = { Enabled = true, PromptTriggered = { Connect = function() end } }
local prompts: any = setmetatable({}, {
	__index = state,
	__newindex = function(_, key: string, value: any)
		hidden += if key == "Enabled" and value == false then 1 else 0
		state[key] = value
	end,
})
local attributes: { [string]: boolean } = {}
local mustering: boolean? = nil
local mech = {
	GetAttribute = function(_, name: string)
		return attributes[name]
	end,
}
local remote = {
	IsA = function()
		return true
	end,
}
local modules: { [string]: any } = {}
local function named(): any
	return {
		WaitForChild = function(_, name: string)
			return name
		end,
	}
end
local services: { [string]: any } = {
	Players = {
		LocalPlayer = {
			UserId = 7,
			GetAttribute = function(_, name: string)
				return if name == "Mustering" then mustering else nil
			end,
			WaitForChild = function() end,
		},
	},
	ProximityPromptService = prompts,
	ReplicatedStorage = {
		WaitForChild = function(_, name: string)
			return if name == "Shared" then named() else remote
		end,
	},
}
local Builder = luau.load(fs.readFile("src/client/Builder.luau"), {
	environment = {
		game = {
			GetService = function(_, name: string)
				return services[name] or anything()
			end,
		},
		script = { Parent = named() },
		require = function(name: string): any
			return modules[name] or anything()
		end,
		workspace = {
			FindFirstChild = function()
				return {
					FindFirstChild = function()
						return mech
					end,
				}
			end,
		},
		Enum = anything(),
		Instance = { new = anything },
	},
})()
Builder.start()

-- Whether asking for the builder opened it.
local function opens(): boolean
	prompts.Enabled = true
	local before = hidden
	-- The builder's screen itself can't be drawn here. Turning the prompts off is as far as this has to get.
	pcall(Builder.open)
	return hidden > before
end

assert(opens(), "The builder doesn't open with the mech in its dock")
for _, state in { "Piloted", "InMatch" } do
	attributes = { [state] = true }
	assert(not opens(), `The builder opens while the mech is {state}`)
	assert(Builder.refusal() == "Your mech has to be in its dock", "Nobody is told why it stays shut")
end
attributes = {}
assert(Builder.refusal() == nil, "A docked mech is told it can't be built on")
-- Their match is about to start and takes them out of the hangar.
mustering = true
assert(not opens(), "The builder opens while their match takes them away")
assert(Builder.refusal() == "Your match is starting")
mustering = nil

-- It closes by itself then, and what they built isn't lost: it gets saved if it can be as it is, and waits for the next
-- visit otherwise.
local function putAway(changed: boolean, loose: boolean, takes: boolean): (boolean, boolean)
	local isUnsaved, saved, kept = changed, false, false
	Builder.putAway(
		function()
			return isUnsaved
		end,
		loose,
		function()
			saved = true
			isUnsaved = not takes
		end,
		function()
			kept = true
		end
	)
	return saved, kept
end
local saved, kept = putAway(true, false, true)
assert(saved and not kept, "Changes weren't saved")
saved, kept = putAway(true, false, false)
assert(saved and kept, "A build that the server refused was lost")
saved, kept = putAway(true, true, true)
assert(not saved and kept, "Saving took loose parts off without asking")
saved, kept = putAway(false, false, true)
assert(not saved and not kept)
print("ok: the builder only opens with the mech in its dock, and closes without losing anything when a match starts")
