--!strict
-- Controller shortcuts with the real client code: only while their screen shows, and a hold can't happen by accident.
local fs = require("@lune/fs")
local luau = require("@lune/luau")

local bound: { [string]: any } = {}
local later: { () -> () } = {}
local PadKeys = luau.load(fs.readFile("src/client/PadKeys.luau"), {
	environment = {
		game = {
			GetService = function()
				return {
					BindAction = function(_, name, run)
						assert(not bound[name], "Bound twice")
						bound[name] = run
					end,
					UnbindAction = function(_, name)
						bound[name] = nil
					end,
				}
			end,
		},
		Enum = {
			UserInputState = { Begin = "Begin", End = "End" },
			ContextActionResult = { Sink = "Sink", Pass = "Pass" },
		},
		task = {
			delay = function(_, run)
				table.insert(later, run)
			end,
		},
	},
})()
local function wait()
	for _, run in later do
		run()
	end
	table.clear(later)
end

local watched, skipped = 0, 0
local listen = PadKeys.create("Card", {
	Left = function()
		watched += 1
	end,
})
assert(not bound.Card, "It takes the button before its screen shows")
listen(true)
listen(true)
bound.Card("Card", "Begin", { KeyCode = "Left" })
bound.Card("Card", "End", { KeyCode = "Left" })
assert(watched == 1, `One press counted {watched} times`)
listen(false)
assert(not bound.Card, "The button has to be free again when the screen is gone")

local hold = PadKeys.create("Skip", {
	R1 = function()
		skipped += 1
	end,
}, 0.6)
hold(true)
bound.Skip("Skip", "Begin", { KeyCode = "R1" })
bound.Skip("Skip", "End", { KeyCode = "R1" })
wait()
assert(skipped == 0, "A short press skipped")
-- The controller's right bumper also spots enemies, and a new player's first fight shows the guide.
assert(bound.Skip("Skip", "Begin", { KeyCode = "R1" }) == "Pass", "A button that has to be held is lost to the game")
bound.Skip("Skip", "End", { KeyCode = "R1" })
wait()
bound.Skip("Skip", "Begin", { KeyCode = "R1" })
wait()
assert(skipped == 1, "Holding it has to skip")
bound.Skip("Skip", "Begin", { KeyCode = "R1" })
hold(false)
wait()
assert(skipped == 1, "It skipped after the screen was gone")
print("ok: controller shortcuts")
