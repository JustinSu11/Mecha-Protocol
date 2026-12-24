--!strict
-- The KNOCKED OVER panel never covers the weapon row. On 2026-12-24 a playtest on an iPhone 17 Pro held sideways had it
-- over the first weapon, which a pilot on the ground could then not pick. The real panel runs here against stand-ins
-- for Roblox. The first place below is the one that was measured.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")
local UDim2, Vector2 = roblox.UDim2, roblox.Vector2

-- Stands in for everything on the screen that doesn't matter here. It remembers what it is told.
local function anything(): any
	return setmetatable({}, {
		__index = function(self, key)
			local made = anything()
			rawset(self, key, made)
			return made
		end,
		__call = function()
			return anything()
		end,
	})
end

type Box = { x: number, y: number, w: number, h: number }
local screen = Vector2.new(0, 0)
local pieces: { [string]: Box? } = {}
local playerGui = {
	-- Every screen has only the piece that is asked for.
	FindFirstChild = function()
		return {
			FindFirstChild = function(_, name: string): any
				local box = pieces[name]
				return if box
					then {
						Visible = true,
						AbsolutePosition = Vector2.new(box.x, box.y),
						AbsoluteSize = Vector2.new(box.w, box.h),
						IsA = function()
							return true
						end,
					}
					else nil
			end,
		}
	end,
}
local gui = anything()
gui.AbsolutePosition = Vector2.new(0, 0)
local panel: any = nil
local frame: () -> () = function() end
local services: { [string]: any } = {
	Players = {
		LocalPlayer = {
			UserId = 1,
			WaitForChild = function()
				return playerGui
			end,
		},
	},
	ReplicatedStorage = anything(),
	RunService = {
		PreRender = {
			Connect = function(_, listener)
				frame = listener
			end,
		},
	},
}
local mech = {
	IsA = function()
		return true
	end,
	GetAttribute = function()
		return 2
	end,
}
local modules: { [string]: any } = {
	ShopUi = setmetatable({
		tall = function(pixels)
			return math.max(pixels, 44)
		end,
	}, { __index = anything() }),
	TvScale = {
		fit = function() end,
		at = function(point)
			return point
		end,
		size = function(item)
			return if item == gui then screen else item.AbsoluteSize
		end,
	},
}
luau.load(luau.compile(fs.readFile("src/client/TipPrompt.luau")), {
	debugName = "TipPrompt",
	environment = {
		Enum = roblox.Enum,
		UDim2 = UDim2,
		Vector2 = Vector2,
		Instance = {
			new = function(class: string)
				if class == "ScreenGui" then
					return gui
				end
				local made = anything()
				panel = panel or made
				return made
			end,
		},
		require = function(name)
			return modules[name] or anything()
		end,
		script = {
			Parent = {
				WaitForChild = function(_, name)
					return name
				end,
			},
		},
		game = {
			GetService = function(_, name)
				return services[name]
			end,
		},
		workspace = {
			WaitForChild = function()
				return {
					FindFirstChild = function()
						return mech
					end,
				}
			end,
		},
	},
})().start()

-- Where the panel is on a screen this wide and high, with the weapon row and the match lines where they are.
local function show(width: number, height: number, row: Box?, lines: Box?): Box
	screen = Vector2.new(width, height)
	pieces = { Kinds = row, MatchPlate = lines }
	frame()
	local w, h = panel.Size.X.Offset, panel.Size.Y.Offset
	local at = panel.Position
	return {
		x = at.X.Scale * width + at.X.Offset - w / 2,
		y = at.Y.Scale * height + at.Y.Offset,
		w = w,
		h = h,
	}
end
local function covers(one: Box, two: Box): boolean
	return one.x < two.x + two.w and two.x < one.x + one.w and one.y < two.y + two.h and two.y < one.y + one.h
end

local plain = show(750, 381, nil, nil)
assert(math.abs(plain.x + plain.w / 2 - 375) < 1, "it isn't in the middle without a row")

local LINES = { x = 8, y = 8, w = 180, h = 90 }
-- In the same playtest the lines ended at 212, just left of the room the panel needs.
local tight = show(750, 381, { x = 387, y = 62, w = 156, h = 63 }, { x = 62, y = 72, w = 150, h = 84 })
assert(tight.y == plain.y and tight.x >= 212, "it goes below the row though there is room at the left")

local PLACES: { { name: string, w: number, h: number, row: Box } } = {
	{ name = "iPhone 17 Pro, four kinds", w = 750, h = 381, row = { x = 387, y = 62, w = 312, h = 63 } },
	{ name = "iPhone 17 Pro, two kinds", w = 750, h = 381, row = { x = 543, y = 62, w = 156, h = 63 } },
	{ name = "iPhone 17 Pro, seven kinds", w = 750, h = 381, row = { x = 200, y = 62, w = 499, h = 63 } },
	{ name = "Galaxy A06, five kinds", w = 640, h = 280, row = { x = 240, y = 62, w = 390, h = 63 } },
	{ name = "a low window on a PC", w = 1000, h = 520, row = { x = 300, y = 419, w = 416, h = 87 } },
	{ name = "a PC", w = 1920, h = 1080, row = { x = 700, y = 979, w = 520, h = 87 } },
	{ name = "a phone held upright", w = 390, h = 750, row = { x = 24, y = 62, w = 356, h = 63 } },
}
for _, place in PLACES do
	for _, lines in { false, true } do
		local box = show(place.w, place.h, place.row, if lines then LINES else nil)
		local where = `on {place.name}{if lines then " with match lines" else ""}`
		assert(not covers(box, place.row), `it covers a weapon {where}`)
		assert(not lines or not covers(box, LINES), `it covers the match lines {where}`)
		assert(box.x >= 0 and box.x + box.w <= place.w, `it runs off the side {where}`)
		assert(box.y >= 0 and box.y + box.h <= place.h, `it runs off the bottom {where}`)
	end
end

-- It only moves when it has to.
local two = show(750, 381, PLACES[2].row, LINES)
assert(two.x == plain.x and two.y == plain.y, "it moved with nothing in its way")
local pc = show(1920, 1080, PLACES[6].row, nil)
assert(math.abs(pc.y - 0.62 * 1080) < 1, "it isn't where the design has it on a PC")

print("ok: the KNOCKED OVER panel leaves the weapons free")
