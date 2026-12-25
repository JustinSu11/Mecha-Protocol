--!strict
-- WRECKED BY comes up at the moment a mech is destroyed, together with the card that shows the pay and the prompt to climb
-- into the next mech. On 2026-12-25 it covered both on every device. On a TV it was also as small as on a PC, because
-- making room for the next plate threw away what makes the screen bigger.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")

local card, prompts, fight = 0, 0, 0
local now = 0
local fire: ((string, string?) -> ())? = nil
local gui: any = nil
local HEIGHT = 720
local playerGui = roblox.Instance.new("Folder")
local services: { [string]: any } = {
	Players = {
		LocalPlayer = {
			WaitForChild = function()
				return playerGui
			end,
		},
	},
	ReplicatedStorage = {
		WaitForChild = function()
			return {
				IsA = function()
					return true
				end,
				OnClientEvent = {
					Connect = function(_, listener)
						fire = listener
					end,
				},
			}
		end,
	},
}
local function nothing() end
local modules: { [string]: any } = {
	AfterDeath = {
		room = function()
			return card
		end,
	},
	FightButton = {
		room = function()
			return fight
		end,
	},
	HangarPrompts = {
		room = function()
			return prompts
		end,
	},
	HangarMenu = {
		isOpen = function()
			return false
		end,
	},
	ShopUi = {
		PANEL_FADE = 0.1,
		colors = setmetatable({}, {
			__index = function()
				return roblox.Color3.new()
			end,
		}),
		fonts = {},
		label = function(parent)
			local label = roblox.Instance.new("TextLabel")
			label.Parent = parent
			return label
		end,
		pop = nothing,
		stroke = nothing,
	},
	TvScale = {
		fit = function(screen)
			gui = screen
			local bigger = roblox.Instance.new("UIScale")
			bigger.Parent = screen
		end,
		size = function()
			return roblox.Vector2.new(1280, HEIGHT)
		end,
	},
}
local WreckPlate = luau.load(luau.compile(fs.readFile("src/client/WreckPlate.luau")), {
	environment = {
		game = {
			GetService = function(_, name)
				return services[name]
			end,
		},
		script = {
			Parent = {
				WaitForChild = function(_, name)
					return name
				end,
			},
		},
		os = {
			clock = function()
				return now
			end,
		},
		require = function(name)
			return modules[name]
		end,
		task = {
			wait = function()
				coroutine.yield()
			end,
		},
		Instance = roblox.Instance,
		Enum = roblox.Enum,
		Color3 = roblox.Color3,
		ColorSequence = roblox.ColorSequence,
		ColorSequenceKeypoint = roblox.ColorSequenceKeypoint,
		UDim2 = roblox.UDim2,
		Vector2 = roblox.Vector2,
	},
})()
WreckPlate.start()
local destroyed = assert(fire, "Nothing listens for the one who did it")

-- How far the plate's lower edge is from the bottom of the screen.
local function bottom(): number
	local plates = {}
	for _, child in gui:GetChildren() do
		if child.ClassName == "Frame" then
			table.insert(plates, child)
		end
	end
	assert(#plates == 1, `{#plates} plates on the screen`)
	return -(plates[1].Position.Y.Offset + plates[1].Position.Y.Scale * HEIGHT - HEIGHT)
end

local showing = coroutine.create(destroyed)
local function look(...: any)
	assert(coroutine.resume(showing, ...))
end
look("Kestrel_09", nil)
local alone = bottom()
assert(alone > 0, "The plate is off the screen")
-- The card comes a moment later, then the prompt above it.
card = 208
look()
assert(bottom() > 208, "The plate covers the card with the pay")
prompts = 260
look()
assert(bottom() > 260, "The plate covers CLIMB IN")
card, prompts = 0, 0
look()
assert(bottom() == alone, "The plate doesn't come back down")
fight = 300
look()
assert(bottom() > 300, "The plate covers the FIGHT button")
-- The match results wait for it. See tests/resultsBand.luau.
assert(WreckPlate.isUp(), "The results don't know that the plate is up")
fight = 0
now += 3.9
look()
assert(
	gui:FindFirstChildOfClass("Frame").Visible and WreckPlate.isUp(),
	"The plate is gone before its 4 seconds are over"
)
now += 0.2
look()
assert(
	not gui:FindFirstChildOfClass("Frame") and not WreckPlate.isUp(),
	"The plate stays, and the results wait for ever"
)

assert(gui:FindFirstChildOfClass("UIScale"), "On a TV, the plate is as small as on a PC")
showing = coroutine.create(destroyed)
look("Someone", "Banner")
assert(gui:FindFirstChildOfClass("UIScale"), "On a TV, the second plate is as small as on a PC")
bottom()

-- When the match goes on without the player, the FIGHT button and the level came up under the plate after 0.2 seconds, seen in
-- Studio with two players on 2026-12-25. Both wait until it is gone and the pilot is awake. The HUD needs a whole game to
-- run, so this reads what each of them asks.
local hud = fs.readFile("src/client/Hud.luau")
assert(
	string.find(hud, "local isDown = WreckPlate.isUp() or not isAwake(player)", 1, true),
	"Nothing knows the pilot is down"
)
for name, part in { isThere = "The level row", isHidden = "The FIGHT button" } do
	local from = assert(string.find(hud, `\n\t\tlocal {name} = `, 1, true), `No {name} in the HUD`)
	local rule = string.sub(hud, from, (string.find(hud, "\n\t\t[^\t]", from + 1)))
	assert(string.find(rule, "isDown", 1, true), `{part} comes up under the plate that says who destroyed the mech`)
end

-- The card with the pay came up 0.7 seconds before the plate was gone, right under it.
assert(
	string.find(hud, "updateAfterDeath(shown.phase, shown.earned, isCovered or WreckPlate.isUp(), screen)", 1, true),
	"The card with the pay comes up under the plate"
)

-- No other screen may empty itself that way either.
for _, name in fs.readDir("src/client") do
	local path = `src/client/{name}`
	if fs.isDir(path) then
		continue
	end
	local source = fs.readFile(path)
	for screen in string.gmatch(source, "TvScale%.fit%((%w+)%)") do
		assert(not string.find(source, `[^%w]{screen}:ClearAllChildren%(%)`), `{path}: {screen} loses its size on a TV`)
	end
end
print("ok: who did it never covers the pay or the next step")
