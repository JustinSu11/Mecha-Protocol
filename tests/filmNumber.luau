--!strict
-- Each player's crate lands at another gate. Where the black hole of the film bends the number over it, the player has to see
-- their gate's own number, on every picture, where the drawn sign is, and without a jump.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")
local serde = require("@lune/serde")
local Vector2, UDim2 = roblox.Vector2, roblox.UDim2

local labels: { any } = {}
local FilmNumber = luau.load(fs.readFile("src/client/FilmNumber.luau"), {
	environment = setmetatable({
		script = {
			Parent = {
				WaitForChild = function(_, name)
					return name
				end,
			},
		},
		require = function()
			return {}
		end,
		Instance = {
			new = function()
				local label = {}
				table.insert(labels, label)
				return label
			end,
		},
		Vector2 = {
			new = Vector2.new,
			one = Vector2.new(1, 1),
			zero = Vector2.new(0, 0),
		},
		UDim2 = UDim2,
	}, { __index = getfenv() }),
})()

local digits = serde.decode("json", fs.readFile("src/shared/KingpinFilm/Digits.txt"))
local plates = serde.decode("json", fs.readFile("src/shared/KingpinFilm/Plates.txt"))
local function place(x: number, y: number): any
	return UDim2.fromOffset(x * 1000, y * 1000)
end
local STRAIGHT = { x = 0, y = 0, size = 1, turn = 0 }

-- Every gate that a crate lands at, and on the sheet no two digits in one place.
local taken: { [string]: string } = {}
for gate = 2, 32, 2 do
	table.clear(labels)
	local number = FilmNumber.new({
		kit = {
			picture = function(name)
				return name
			end,
			digits = digits,
			number = gate,
		},
		undo = {},
	})
	local shown = string.format("%02d", gate)
	for i in digits.spots do
		number.hide()
		number.draw(digits.runs[1], digits.at + (i - 1) * digits.step, STRAIGHT, place)
		for spot = 1, 2 do
			local at = labels[spot].ImageRectOffset
			local key, digit = `{at.X} {at.Y}`, `{i} {spot} {string.sub(shown, spot, spot)}`
			assert(at.X + 60 <= 1022 and at.Y + 60 <= 1022, `gate {gate} looks beyond the sheet`)
			assert((taken[key] or digit) == digit, `{digit} and {taken[key]} are in one place of the sheet`)
			taken[key] = digit
		end
	end
end

-- Every picture shows the number until the hole has left the sign, also where two runs meet, and from one to the next the digits
-- glide. A twentieth of the screen in a sixtieth of a second is a fast pan.
do
	table.clear(labels)
	local number = FilmNumber.new({
		kit = {
			picture = function(name)
				return name
			end,
			digits = digits,
			number = 14,
		},
		undo = {},
	})
	local last = digits.at + (#digits.spots - 1) * digits.step
	local before: { any }?
	local count = 0
	for _, name in digits.runs do
		local plate = plates[name]
		for i, start in plate.t do
			local made = (start + (plate.t[i + 1] or start + plate.step)) / 2
			if made < digits.at or made > last then
				continue
			end
			number.hide()
			number.draw(name, made, STRAIGHT, place)
			count += 1
			local now: { any } = {}
			for spot = 1, 2 do
				now[spot] = labels[spot].Position
				assert(spot == 2 or labels[spot].Size.X.Offset > 1, `no number at {made} s`)
				local moved = if before then before[spot] - now[spot] else UDim2.fromOffset(0, 0)
				local far = math.sqrt(moved.X.Offset ^ 2 + moved.Y.Offset ^ 2)
				assert(
					labels[spot].Size.X.Offset <= 1 or before == nil or far < 50 or count < 8,
					`digit {spot} jumps at {made} s`
				)
			end
			before = now
		end
	end
	assert(count > 40, `only {count} pictures have a number`)
end

-- A picture that has moved, grown and turned takes the digits along: a quarter turn puts what was on the right below.
local number = FilmNumber.new({
	kit = {
		picture = function(name)
			return name
		end,
		digits = { runs = { "rise" }, at = 15, step = 0.1, spots = { { 0.2, 0, 0.1, 0.3, 0, 0.1 } } },
		number = 14,
	},
	undo = {},
})
local first = labels[#labels - 1]
number.draw("rise", 15, { x = 0.1, y = 0, size = 2, turn = math.pi / 2 }, place)
assert(math.abs(first.Position.X.Offset - 100) <= 1, "the digit doesn't move along with its picture")
assert(math.abs(first.Position.Y.Offset - 400) <= 1, "the digit doesn't turn with its picture")
assert(math.abs(first.Size.X.Offset - 200) <= 1 and math.abs(first.Rotation - 90) < 0.01, "the digit doesn't grow")
number.hide()
assert(first.Size.X.Offset == 1, "the digits stay when their picture is gone")
number.draw("rise", 15.1, STRAIGHT, place)
number.draw("wide", 15, STRAIGHT, place)
assert(first.Size.X.Offset == 1, "digits show on a picture that has none")
print("ok: the black hole bends the number of the player's own gate")
