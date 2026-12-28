--!strict
-- The number over the gate, where the black hole bends it. The pictures around the hole show an empty sign there, because the
-- crate lands at another gate for each player. This lays the two digits of that gate over them, bent and lit in the same way.
local FilmKit = require(script.Parent:WaitForChild("FilmKit"))

local FilmNumber = {}

type Lie = { x: number, y: number, size: number, turn: number }
export type Number = {
	-- Lays the digits over a picture of the run `name` that shows the moment `made`, in seconds. `now` is how that picture lies on
	-- the screen, and `place` turns heights of the screen into a size or a place. Call `hide` first, because most runs have none.
	draw: (name: string, made: number, now: Lie, place: (x: number, y: number) -> UDim2) -> (),
	hide: () -> (),
}

-- The digits on the sheet for the first and the second place of a number. The crate only lands at even ones (FilmPlace).
local DIGITS = { { 0, 1, 2, 3 }, { 0, 2, 4, 6, 8 } }
local ALL = #DIGITS[1] + #DIGITS[2]
-- The sheet has this many of them in a row, each this many pixels wide and high with a border of 2.
local PER_ROW, PIXELS, BORDER = 16, 64, 2

-- Where the digit lies on the sheet for the entry `index` of those that have digits, counted from 0.
function FilmNumber.onSheet(index: number, spot: number, digit: number): Vector2
	local own = assert(table.find(DIGITS[spot], digit), `the sheet has no {digit} for place {spot}`)
	local cell = index * ALL + (if spot == 1 then 0 else #DIGITS[1]) + own - 1
	return Vector2.new(cell % PER_ROW, cell // PER_ROW) * PIXELS + Vector2.one * BORDER
end

function FilmNumber.new(stage: FilmKit.Stage): Number
	local kit = stage.kit
	local labels: { ImageLabel } = {}
	for spot = 1, 2 do
		local label = Instance.new("ImageLabel")
		label.BackgroundTransparency = 1
		label.Image = kit.picture("digits")
		label.ImageRectSize = Vector2.one * (PIXELS - 2 * BORDER)
		label.ZIndex = 3
		label.Parent = kit.gui
		labels[spot] = label
	end
	table.insert(stage.undo, function()
		for _, label in labels do
			label:Destroy()
		end
	end)
	local values = { kit.number // 10, kit.number % 10 }

	return {
		hide = function()
			-- One dot in the corner, so the sheet stays loaded.
			for _, label in labels do
				label.Size = UDim2.fromOffset(1, 1)
				label.AnchorPoint = Vector2.zero
				label.Position = UDim2.fromScale(0, 0)
				label.Rotation = 0
			end
		end,
		draw = function(name, made, now, place)
			local digits = kit.digits
			local last = #digits.spots - 1
			local at = (made - digits.at) / digits.step
			if not table.find(digits.runs, name) or at < -0.5 or at > last + 0.5 then
				return
			end
			-- There are more pictures than entries, so a digit glides from one entry to the next.
			local low = math.clamp(math.floor(at), 0, math.max(last - 1, 0))
			local near = math.clamp(math.round(at), 0, last)
			local own, from, to =
				digits.spots[near + 1], digits.spots[low + 1], digits.spots[math.min(low + 1, last) + 1]
			local cos, sin = math.cos(now.turn), math.sin(now.turn)
			for i, label in labels do
				local isGliding = from[i * 3] > 0 and to[i * 3] > 0
				local function glide(column: number): number
					local value = if isGliding
						then from[column] + (to[column] - from[column]) * (at - low)
						else own[column]
					return value * now.size
				end
				-- The middle of the digit and how high it is, in heights of the screen, from the picture's middle.
				local x, y, high = glide(i * 3 - 2), glide(i * 3 - 1), glide(i * 3)
				label.AnchorPoint = Vector2.new(0.5, 0.5)
				label.Size = place(high, high)
				label.Position = UDim2.fromScale(0.5, 0.5) + place(now.x + x * cos - y * sin, now.y + x * sin + y * cos)
				label.Rotation = math.deg(now.turn)
				label.ImageRectOffset = FilmNumber.onSheet(near, i, values[i])
			end
		end,
	}
end

return FilmNumber
