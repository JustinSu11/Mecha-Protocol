--!strict
-- The sparks for rewards and for BUY. Justin picked the places on 2027-01-02 and asked for the same sparks on all of
-- them. The real UiSparks runs against stand-ins for Roblox.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local SparkPlan = require("../src/shared/SparkPlan")

-- A picture of 60 pixels, a button on a PC and one on a phone, and the big number.
local TARGETS = { { 60, 60 }, { 320, 52 }, { 83, 44 }, { 250, 90 } }
local function count(layers: { SparkPlan.Layer }): number
	local all = 0
	for _, layer in layers do
		all += layer.count
	end
	return all
end
local function looks(layers: { SparkPlan.Layer }): { [string]: string }
	local found = {}
	for _, layer in layers do
		local words = { `{layer.life[1]} {layer.life[2]}` }
		for _, color in layer.colors do
			table.insert(words, color.hex)
		end
		found[`{layer.picture} {layer.order}`] = table.concat(words, " ")
	end
	return found
end
local first = looks(SparkPlan.burst(SparkPlan.USUAL, 60, 60))
for _, target in TARGETS do
	local width, height = target[1], target[2]
	for _, strength in { SparkPlan.USUAL, SparkPlan.SPECIAL } do
		local layers = SparkPlan.burst(strength, width, height)
		for name, look in looks(layers) do
			assert(first[name] == look, `{name} looks different behind {width} by {height}`)
		end
		-- The card Justin said yes to: each effect is gone in about two seconds.
		assert(SparkPlan.tail(layers) <= 2, "The burst stays too long")
		assert(count(layers) <= 260, `{count(layers)} particles behind {width} by {height}`)
		for _, layer in layers do
			if layer.picture == "Needle" then
				-- Streaks fly away from the middle, never across the picture.
				local turn = math.rad(layer.angle)
				local away = math.sin(turn) * layer.x * width - math.cos(turn) * layer.y * height
				assert(away > 0, `A streak at {layer.x}, {layer.y} flies inward`)
			end
			for _, point in layer.fade do
				assert(point[2] >= 0 and point[2] <= 1, `{layer.picture} fades to {point[2]}`)
			end
			assert(layer.differs <= 1, `{layer.picture} can be smaller than nothing`)
		end
	end
	assert(
		count(SparkPlan.burst(SparkPlan.SPECIAL, width, height))
			> count(SparkPlan.burst(SparkPlan.USUAL, width, height)),
		"A special burst isn't bigger"
	)
end

local frames: { any } = {}
local emitted = 0
local later: { () -> () } = {}
local isStill, isCalm = false, false
local function thing(kind: string): any
	local item: any = { kind = kind, children = {} }
	item.FindFirstChild = function(_, name)
		for _, other in frames do
			if other.Parent == item and other.Name == name then
				return other
			end
		end
		return nil
	end
	item.Destroy = function()
		item.Parent = nil
	end
	item.Emit = function(_, many)
		assert(item.Parent and not item.Enabled and many > 0, "A burst that keeps going, or an empty one")
		emitted += many
	end
	table.insert(frames, item)
	return item
end
local function pack(...: any): any
	return { ... }
end
local services: { [string]: any } = {
	ContentProvider = { PreloadAsync = function() end },
	GuiService = setmetatable({}, {
		__index = function()
			return isStill
		end,
	}),
	ReplicatedStorage = {
		WaitForChild = function()
			return {
				WaitForChild = function(_, name)
					return name
				end,
			}
		end,
	},
	RunService = {
		PreRender = {
			Wait = function()
				return 0.1
			end,
		},
	},
	TweenService = {
		Create = function()
			return { Play = function() end }
		end,
	},
}
local any: any = setmetatable({}, {
	__index = function()
		return setmetatable({}, {
			__index = function(_, name)
				return name
			end,
		})
	end,
})
local UiSparks = luau.load(luau.compile(fs.readFile("src/client/UiSparks.luau")), {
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
		require = function(name): any
			return if name == "PlayerSettings"
				then {
					hasFewerFlashes = function()
						return isCalm
					end,
				}
				else (require :: any)(`../src/shared/{name}`)
		end,
		task = {
			spawn = function(run)
				run()
			end,
			delay = function(_, run)
				table.insert(later, run)
			end,
		},
		Instance = { new = thing },
		Content = { fromUri = pack },
		Enum = any,
		UDim2 = { fromOffset = pack, fromScale = pack },
		Vector2 = { new = pack, zero = {} },
		NumberRange = { new = pack },
		NumberSequence = { new = pack },
		NumberSequenceKeypoint = { new = pack },
		ColorSequence = { new = pack },
		ColorSequenceKeypoint = { new = pack },
		Color3 = { fromHex = pack },
		TweenInfo = { new = pack },
	},
})()
local function shown(parent: any): number
	local all = 0
	for _, frame in frames do
		if frame.kind == "Frame" and frame.Parent == parent then
			all += 1
		end
	end
	return all
end
local function wait()
	while #later > 0 do
		table.remove(later, 1)()
	end
end
local SPOT = { x = 30, y = 30, width = 60, height = 60 }

local card = thing("Card")
UiSparks.burst(card, SPOT, UiSparks.USUAL)
local normal = emitted
assert(shown(card) == 1 and normal > 0, "No burst")
-- Pressing BUY again and again never piles them up.
UiSparks.burst(card, SPOT, UiSparks.USUAL)
assert(shown(card) == 1, "Bursts pile up")
wait()
assert(shown(card) == 0, "The particles stay behind")

isCalm, emitted = true, 0
UiSparks.burst(card, SPOT, UiSparks.USUAL)
assert(emitted > 0 and emitted < normal, "A player who asked for fewer flashes gets the same flash")
wait()
isCalm = false

-- The XP bar fills from what the player had to the full gain, with the spark at its tip, and the spark goes.
local bar, drawn = thing("Bar"), {}
local function fill(share: number): number
	table.insert(drawn, share)
	return share
end
UiSparks.weld(bar, 0.5, 40, fill)
assert(drawn[1] == 0, "The bar is full before it fills")
wait()
assert(drawn[#drawn] == 1, "The bar never gets full")
assert(shown(bar) == 0, "The welding spark stays behind")

-- Nothing moves for a player who asked for less movement, and the bar is simply full.
isStill, emitted, drawn = true, 0, {}
UiSparks.burst(card, SPOT, UiSparks.SPECIAL)
UiSparks.weld(bar, 0.5, 40, fill)
wait()
assert(emitted == 0 and #drawn == 0 and shown(card) == 0, "Sparks fly for a player who asked for less movement")
print("ok: the sparks look the same everywhere, go away, and stay away where they should")
