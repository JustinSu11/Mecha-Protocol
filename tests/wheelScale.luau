-- The wheel of emotes on a big screen. A UIScale draws our screens bigger there, but Roblox draws a Path2D without it, so
-- the dark wedges came out at two thirds and lay beside the figures (Studio, 1920 by 1080, 2026-12-25). Runs the real
-- src/client/Wheel.luau.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")
local WheelShape = require("../src/shared/WheelShape")

-- A stand-in for an instance, or for anything that is only set up.
local function thing(fields: any?): any
	local item: any = fields or {}
	return setmetatable(item, {
		__index = function(_, name)
			local made = thing()
			rawset(item, name, made)
			return made
		end,
		__call = function()
			return thing()
		end,
	})
end

local scale = 1
local made: { any } = {}
local shared: any = {}
function shared.WaitForChild(self, name: string)
	return if name == "Shared" then self else name
end
local modules: { [string]: any } = {
	WheelShape = WheelShape,
	TvScale = {
		now = function()
			return scale
		end,
	},
	KeyNames = { follow = function() end },
	UiImages = { icon = function() end },
}
local Wheel = luau.load(luau.compile(fs.readFile("src/client/Wheel.luau")), {
	environment = setmetatable({
		game = {
			GetService = function()
				return shared
			end,
		},
		script = { Parent = shared },
		require = function(name: string): any
			return modules[name] or thing()
		end,
		Instance = {
			new = function(kind: string)
				local item = thing({ kind = kind })
				function item.SetControlPoints(_, points)
					item.points = points
				end
				table.insert(made, item)
				return item
			end,
		},
		Path2DControlPoint = {
			new = function(at, left, right)
				return { at = at, left = left, right = right }
			end,
		},
		UDim2 = roblox.UDim2,
		Vector2 = roblox.Vector2,
		Enum = thing({ ContextActionPriority = { High = { Value = 3000 } } }),
	}, { __index = getfenv() }) :: any,
})() :: any

-- A PC window of 1280 by 720, full HD, a TV and a 4K monitor.
for _, screen in { 1, 1.5, 1080 / 624, 3 } do
	scale = screen
	local outer, inner = WheelShape.radii(720, false, false)
	for index = 1, 8 do
		table.clear(made)
		Wheel.wedge({}, outer, inner, index, 8, { label = "Wave", draw = function() end }, false)
		local least, most, box = math.huge, 0, nil
		for _, item in made do
			if item.kind == "Path2D" then
				assert(item.Thickness <= 100, `Roblox can't draw a line {item.Thickness} thick`)
				for _, point in item.points do
					-- In real pixels from the middle of the wheel.
					local x, y = point.at.X.Offset - outer * scale, point.at.Y.Offset - outer * scale
					local away = math.sqrt(x * x + y * y)
					least, most = math.min(least, away), math.max(most, away)
					local isIn = WheelShape.at(x, y, 8, 0) == index
					assert(isIn, `wedge {index} is drawn in another one's place at {scale}`)
				end
			elseif item.kind == "Frame" and not box then
				box = item
			end
		end
		assert(math.abs(most - outer * scale) < 2, `the wedges end at {most} of {outer * scale} pixels at {scale}`)
		assert(math.abs(least - inner * scale) < 2, `the wedges start at {least}, not {inner * scale}, at {scale}`)
		-- The figure and its name, which the UIScale does make bigger.
		local x = (box.Position.X.Offset - outer) * scale
		local y = (box.Position.Y.Offset - outer) * scale
		local away = math.sqrt(x * x + y * y)
		assert(away > least and away < most, `the figure of wedge {index} stands outside of it at {scale}`)
	end
end
print("ok: the wedges of the wheel lie under their figures on every screen")
