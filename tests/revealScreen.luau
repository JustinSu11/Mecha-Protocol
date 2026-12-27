--!strict
-- Runs the real reveal of a crate. A match that starts takes it off the screen, and the hangar keeps it up as before.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local Parts = require("../src/shared/Parts")

-- A stand-in for anything on the screen.
local function thing(): any
	local made: any = { AbsoluteSize = { X = 1280, Y = 720 } }
	made.Activated = { Connect = function() end }
	made.GetPropertyChangedSignal = function()
		return { Connect = function() end }
	end
	made.GetChildren = function()
		return {}
	end
	return made
end
-- Any property of any enum or style.
local function anything(): any
	return setmetatable({}, {
		__index = function()
			return anything()
		end,
	})
end

local nothing = function() end
local gui: any = nil
local frame: () -> () = nil :: any
local inMatch = false
local restored, windowsClosed = 0, 0
local heard: { string } = {}
local mech = {
	GetAttribute = function(_, name: string)
		return if name == "InMatch" then inMatch else nil
	end,
}
local prompts = { Enabled = true }
local guiService = { TouchControlsEnabled = true }
-- The player's own pilot: one piece of the body, and the name over the head.
local function newPilot(): (any, any)
	local body, tag = { LocalTransparencyModifier = 0 }, { Name = "PilotTag", Enabled = true }
	function body.IsA(_, class: string)
		return class == "BasePart"
	end
	function tag.IsA(_, class: string)
		return class == "BillboardGui"
	end
	return body, tag
end
local body, tag = newPilot()
local afterCamera: () -> () = nil :: any
local player = {
	UserId = 7,
	Character = {
		GetDescendants = function()
			return { body, tag }
		end,
	},
	GetAttribute = function() end,
	WaitForChild = thing,
}
local labels: { any } = {}
local ui = {
	colors = anything(),
	fonts = anything(),
	gradeColor = anything,
	-- Only this one is light enough for words.
	gradeText = function()
		return "readable"
	end,
	label = function()
		local made = thing()
		table.insert(labels, made)
		return made
	end,
	panel = thing,
	scroll = thing,
	view = thing,
	list = thing,
	button = thing,
	pad = nothing,
	tint = nothing,
	corner = nothing,
	text = function(size)
		return size
	end,
}
local stubs: { [string]: any } = {
	ShopUi = ui,
	Builder = {},
	GameSounds = {
		has = function()
			return false
		end,
		play = function(name: string, _, _, steps: number?)
			table.insert(heard, `{name} {steps}`)
		end,
	},
	HangarMenu = {
		isOpen = function()
			return false
		end,
		close = function()
			windowsClosed += 1
		end,
		tuck = function()
			return function()
				restored += 1
			end
		end,
	},
	Pad = { onBack = nothing, panel = nothing },
	PartPreview = { TURN = 0, part = nothing, pad = nothing, aim = nothing },
	TvScale = {
		fit = nothing,
		size = function()
			return { X = 1280, Y = 720 }
		end,
		limit = nothing,
	},
}
local function named()
	return {
		WaitForChild = function(_, name: string)
			return name
		end,
	}
end
local services: { [string]: any } = {
	Players = { LocalPlayer = player },
	GuiService = guiService,
	ProximityPromptService = prompts,
	ReplicatedStorage = { WaitForChild = named },
	RunService = {
		BindToRenderStep = function(_, _, priority: number, run)
			assert(priority > 200, "The camera shows the pilot again after it was hidden")
			afterCamera = run
		end,
		PreRender = {
			Connect = function(_, run)
				frame = function()
					-- The camera decides each frame how see-through the pilot is.
					body.LocalTransparencyModifier = 0
					afterCamera()
					run(1 / 60)
				end
			end,
		},
	},
	TweenService = {
		Create = function()
			return { Play = nothing }
		end,
	},
}
local enum: any = anything()
rawset(enum, "RenderPriority", { Camera = { Value = 200 } })
stubs.OwnPilot = luau.load(fs.readFile("src/client/OwnPilot.luau"), {
	environment = {
		game = {
			GetService = function(_, name: string)
				return services[name]
			end,
		},
	},
})()
local Reveal = luau.load(fs.readFile("src/client/RevealScreen.luau"), {
	environment = {
		game = {
			GetService = function(_, name: string)
				return services[name]
			end,
		},
		script = { Parent = named() },
		require = function(name: string): any
			return stubs[name] or (require :: any)(`../src/shared/{name}`)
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
		Instance = {
			new = function(class: string)
				local made = thing()
				if class == "ScreenGui" then
					gui = made
				end
				return made
			end,
		},
		task = {
			delay = function(_, run)
				run()
			end,
		},
		UDim2 = { new = thing, fromOffset = thing, fromScale = thing },
		UDim = { new = thing },
		Vector2 = { new = thing },
		TweenInfo = { new = thing },
		Enum = enum,
	},
})()

-- In the hangar it stays. Each part that shows up sounds a note higher than the one before.
Reveal.show({ "JunkCannon", "JunkLeg", "JunkCube", "JunkRailgun" }, "Rustbox Crate")
frame()
assert(table.concat(heard, ", ") == "Reveal 0, Reveal 3, Reveal 7", table.concat(heard, ", "))
-- A Junk part's name was dark gray on dark gray (in Studio on 2026-12-25).
local names = 0
for _, label in labels do
	if
		label.Text == string.upper(Parts.list.JunkCannon.name)
		or label.Text == string.upper(Parts.list.JunkLeg.name)
	then
		names += 1
		assert(label.TextColor3 == "readable", `{label.Text} can't be read`)
		-- An upright iPhone showed "WASHING..." (in Studio on 2026-12-25).
		assert(label.TextScaled and not label.TextTruncate, `{label.Text} is cut off where it doesn't fit`)
	end
end
assert(names == 2, "The names of the parts aren't on the screen")
assert(Reveal.isOpen(), "The reveal doesn't show in the hangar")
assert(not prompts.Enabled, "The hangar's buttons show through the reveal")
assert(body.LocalTransparencyModifier == 1 and not tag.Enabled, "The pilot stands behind the parts")

-- The fight begins: it goes by itself, gives the screen and the controls back, and leaves no window behind.
inMatch = true
frame()
assert(not Reveal.isOpen(), "The reveal stays over the match")
assert(prompts.Enabled and guiService.TouchControlsEnabled, "The controls stay off in the match")
assert(restored == 1 and windowsClosed == 1, "The shop window behind it comes back in the match")
frame()
assert(windowsClosed == 1, "It closed again while it was already gone")
assert(body.LocalTransparencyModifier == 0 and tag.Enabled, "The pilot stays out of sight")

-- Something that arrives during a match doesn't cover it either.
Reveal.show({ "JunkCannon" })
assert(not Reveal.isOpen() and prompts.Enabled, "A reveal opens over a match")

-- After the match the next one shows as before.
inMatch = false
Reveal.show({ "JunkCannon" })
frame()
assert(Reveal.isOpen(), "No reveal after the match")

-- A pilot who respawns meanwhile is out of the way too, and comes back at the end.
body, tag = newPilot()
frame()
assert(body.LocalTransparencyModifier == 1 and not tag.Enabled, "The new pilot is in the way")
inMatch = true
frame()
frame()
assert(body.LocalTransparencyModifier == 0 and tag.Enabled, "The new pilot stays out of sight")
print("ok: the reveal closes when a match starts")
