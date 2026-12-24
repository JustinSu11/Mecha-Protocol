-- Building with fingers and leaving again. Tried on a phone in Studio on 2026-12-24: after a drag that ended over a button
-- of the screen, no tap did anything any more. Runs the real src/client/Builder.luau with stand-ins for Roblox and for
-- the builder's stage and screen.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")

local Enum, Vector2, Vector3 = roblox.Enum, roblox.Vector2, roblox.Vector3

-- Something that takes every call, gives one more, and has every field.
local function thing(fields: any?): any
	return setmetatable(fields or {}, {
		__index = function(self, key)
			local made = thing()
			rawset(self, key, made)
			return made
		end,
		__call = function()
			return thing()
		end,
	})
end

local function signal(): any
	local made: any = { heard = {} }
	function made.Connect(_, run)
		table.insert(made.heard, run)
		return { Disconnect = function() end }
	end
	function made.Fire(_, ...)
		for _, run in made.heard do
			run(...)
		end
	end
	return made
end

local touches = thing({
	PreferredInput = Enum.PreferredInput.Touch,
	TouchPinch = signal(),
	InputEnded = signal(),
	GetFocusedTextBox = function() end,
})
local pointer: (string, any, any) -> any = function() end
local services: { [string]: any } = {
	UserInputService = touches,
	ContextActionService = thing({
		BindActionAtPriority = function(_, name: string, run)
			if name == "BuilderPointer" then
				pointer = run
			end
		end,
	}),
	GuiService = thing({
		GetGuiInset = function()
			return Vector2.zero
		end,
	}),
	Players = {
		LocalPlayer = thing({
			UserId = 7,
			GetAttribute = function() end,
			WaitForChild = function() end,
		}),
	},
	ProximityPromptService = { Enabled = true, PromptTriggered = signal() },
}

-- Every tap hits this side of the first cube.
local side = { x = 0, y = 1, z = 0 }
local parts = 0
local stage = thing({
	show = function(build)
		parts = #build
	end,
	cast = function()
		return { index = 1, point = { x = side.x * 5, y = side.y * 5, z = side.z * 5 }, normal = side }
	end,
	reach = function()
		return 100
	end,
})
local calls: any = {}
local question, answers = "", {}
local screen = thing({
	covers = function()
		return false
	end,
	asking = function()
		return false
	end,
	confirm = function(text: string, choices: { { text: string } })
		question, answers = text, {}
		for _, choice in choices do
			answers[choice.text] = true
		end
	end,
})
local clientModules: { [string]: any } = {
	BuilderStage = {
		new = function()
			return stage
		end,
	},
	BuilderUi = {
		new = function(_, given)
			calls = given
			return screen
		end,
	},
	Draft = {
		take = function() end,
	},
	MissingPanel = {
		new = function()
			return thing({
				covers = function()
					return false
				end,
			})
		end,
	},
	KeyNames = {
		onPad = function()
			return false
		end,
		pad = function()
			return ""
		end,
	},
	TopStrip = {
		follow = function() end,
		height = function()
			return 0
		end,
		taken = function()
			return 0, 0
		end,
	},
	TvScale = {
		fit = function() end,
		now = function()
			return 1
		end,
		size = function()
			return Vector2.new(844, 390)
		end,
	},
}
local function named(find: (string) -> any): any
	return {
		WaitForChild = function(_, name: string)
			return find(name)
		end,
	}
end
-- The only shared module that needs Roblox.
local PadBuild = luau.load(fs.readFile("src/shared/PadBuild.luau"), {
	environment = { Enum = Enum },
})()
local shared = named(function(name)
	return if name == "PadBuild" then PadBuild else (require :: any)(`../src/shared/{name}`)
end)

local cube = { id = "JunkCube", cell = { x = 0, y = 0, z = 0 }, face = 1, turn = 0 }
local docked: any = { cube }
local Builder = luau.load(fs.readFile("src/client/Builder.luau"), {
	environment = {
		game = {
			GetService = function(_, name: string)
				return services[name]
					or if name == "ReplicatedStorage"
						then named(function(child)
							return if child == "Shared"
								then shared
								else {
									IsA = function()
										return true
									end,
									InvokeServer = function()
										return {}, docked, {}
									end,
								}
						end)
						else thing()
			end,
		},
		script = {
			Parent = named(function(name)
				return clientModules[name] or thing()
			end),
		},
		require = function(module: any)
			return module
		end,
		workspace = { CurrentCamera = thing(), FindFirstChild = function() end },
		Enum = Enum,
		Instance = {
			new = function()
				return thing({ AbsolutePosition = Vector2.zero, AbsoluteSize = Vector2.new(844, 390) })
			end,
		},
		Vector2 = Vector2,
		Vector3 = Vector3,
		CFrame = roblox.CFrame,
		UDim2 = roblox.UDim2,
		Color3 = roblox.Color3,
		task = {
			defer = function(run)
				run()
			end,
			spawn = function() end,
		},
	},
})()
Builder.start()
Builder.open("JunkCube")

local function finger(x: number): any
	return {
		UserInputType = Enum.UserInputType.Touch,
		Position = Vector3.new(x, 200, 0),
		Delta = Vector3.zero,
	}
end
local function tap()
	local one = finger(400)
	pointer("", Enum.UserInputState.Begin, one)
	pointer("", Enum.UserInputState.End, one)
	touches.InputEnded:Fire(one)
end
-- One tap shows the part and the second one puts it on.
local function adds(): boolean
	local before = parts
	tap()
	tap()
	return parts > before
end
assert(parts == 1, "the mech in the dock isn't in the builder")
-- MIRROR puts the part on both sides, also of a cube, whose middle isn't the middle of the grid.
side = { x = 1, y = 0, z = 0 }
calls.mirror()
assert(adds() and parts == 3, `with the mirror on, two taps make a cube {parts} parts`)
calls.mirror()
side = { x = 0, y = 1, z = 0 }
assert(adds(), "two taps don't add a part")

-- Roblox tells an action nothing about a finger that lifts over a button of the screen.
local dragged = finger(400)
pointer("", Enum.UserInputState.Begin, dragged)
dragged.Position = Vector3.new(600, 200, 0)
pointer("", Enum.UserInputState.Change, dragged)
touches.InputEnded:Fire(dragged)
side = { x = 0, y = 0, z = 1 }
assert(adds(), "no tap works after a drag that ended over a button")

-- A pinch doesn't always say that it is over.
touches.TouchPinch:Fire({}, 1, 0, Enum.UserInputState.Begin)
touches.TouchPinch:Fire({}, 1.2, 0, Enum.UserInputState.Change)
side = { x = 0, y = 0, z = -1 }
assert(adds(), "no tap works after a pinch without an end")

-- Leaving with a mech that can't be saved says what is missing, and doesn't offer to save it.
calls.exit()
assert(string.find(question, "movement part", 1, true), "nobody hears why the mech can't be saved: " .. question)
assert(not answers["SAVE AND LEAVE"], "saving is offered for a mech that can't be saved")
assert(answers["KEEP BUILDING"] and answers["LEAVE WITHOUT SAVING"], "a player can't stay or leave")
print("ok: taps work after every drag, and an unfinished mech says so on the way out")
