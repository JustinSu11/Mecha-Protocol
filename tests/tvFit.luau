--!strict
-- A TV is read from across the room, so the screens are drawn bigger there. Microsoft's Xbox accessibility guideline 101
-- wants console text at least 26 px high at 1080p.
local fs = require("@lune/fs")
local BuilderLayout = require("../src/shared/BuilderLayout")
local EdgeColumn = require("../src/shared/EdgeColumn")
local EmoteLayout = require("../src/shared/EmoteLayout")
local InventoryLayout = require("../src/shared/InventoryLayout")
local RevealLayout = require("../src/shared/RevealLayout")
local TvFit = require("../src/shared/TvFit")

for _, height in { 280, 338, 720, 1080, 1440, 2160 } do
	assert(TvFit.scale(false, height) == 1, `a screen {height} high that is no TV changed size`)
end
assert(15 * TvFit.scale(true, 1080) >= 26 - 0.05, "15 px text is under 26 px on a 1080p TV")
assert(math.abs(TvFit.scale(true, 2160) - 2 * TvFit.scale(true, 1080)) < 0.001, "a 4K TV isn't twice 1080p")

type Rect = { x: number, y: number, w: number, h: number }

local function inside(name: string, rect: Rect, width: number, height: number)
	assert(rect.x >= 0 and rect.y >= 0 and rect.w >= 0 and rect.h >= 0, `{name} starts off the screen`)
	assert(rect.x + rect.w <= width and rect.y + rect.h <= height, `{name} leaves the screen`)
end

-- Roblox's top bar, and a window's heading with its tape.
local INSET, HEADER = 58, 52

for _, tv in { { 1920, 1080 }, { 1280, 720 } } do
	local scale = TvFit.scale(true, tv[2])
	local width, whole = tv[1] / scale, tv[2] / scale
	-- A screen may start at the very top or below the top bar.
	for _, height in { whole, whole - INSET / scale } do
		local name = `a {tv[2]}p TV, {math.floor(height)} high`
		assert(not EdgeColumn.folds(width, height), `{name}: the menu buttons fold like a phone's`)
		assert(EdgeColumn.hasLevel(width, height), `{name}: there is no room for the level`)

		for _, drawer in { "none", "Parts", "Stats" } do
			local open: BuilderLayout.Drawer? = if drawer == "none" then nil else drawer :: BuilderLayout.Drawer
			local layout = BuilderLayout.of(width, height, open, false, true)
			assert(not layout.compact, `{name}: the builder has the phone layout`)
			for key, value in layout :: any do
				if type(value) == "table" and value.x then
					inside(`{name}: the builder's {key}`, value, width, height)
				end
			end
		end

		local parts = InventoryLayout.of(width, height - HEADER, true)
		assert(not parts.small, `{name}: the parts window has the phone layout`)
		inside(`{name}: the kinds`, parts.kinds, width, height - HEADER)
		inside(`{name}: the cards`, parts.cards, width, height - HEADER)
		inside(`{name}: the picked part`, assert(parts.detail), width, height - HEADER)

		-- The emote window is at most 780 by 560.
		local wide, tall = math.min(780, width - 20), math.min(560, height - 20) - HEADER
		assert(math.min(wide, tall) >= EmoteLayout.PHONE_HEIGHT, `{name}: the emotes have the phone layout`)
		local emotes = EmoteLayout.fit(wide, tall, 8)
		local cards = {
			x = emotes.left,
			y = emotes.top,
			w = EmoteLayout.COLUMNS * emotes.cardWidth + (EmoteLayout.COLUMNS - 1) * emotes.gap,
			h = 2 * emotes.cardHeight + emotes.gap,
		}
		local ring = {
			x = emotes.wheelX - emotes.outer,
			y = emotes.wheelY - emotes.outer,
			w = 2 * emotes.outer,
			h = 2 * emotes.outer,
		}
		inside(`{name}: the emote cards`, cards, wide, tall)
		inside(`{name}: the emote wheel`, ring, wide, tall)

		local reveal = RevealLayout.of(width, height, 10)
		assert(not reveal.isCompact, `{name}: the reveal has the phone layout`)
		inside(`{name}: the list of parts`, reveal.list, width, height)
		for at, pad in reveal.pads do
			inside(`{name}: part {at}`, pad, width, height)
		end
	end
end

-- Every screen we make has to be handed to TvScale.
for _, file in fs.readDir("src/client") do
	local lines = string.split(fs.readFile(`src/client/{file}`), "\n")
	for at, line in lines do
		if string.find(line, 'Instance.new("ScreenGui")', 1, true) then
			local name = assert(string.match(line, "local (%w+) ="), `{file}: a ScreenGui without a name`)
			assert(
				string.find(lines[at + 1] or "", `TvScale.fit({name})`, 1, true),
				`{file}: line {at} makes a screen that stays small on a TV`
			)
		end
	end
end

-- Text that is fitted to its box has a biggest size, which a UIScale leaves alone.
for _, file in fs.readDir("src/client") do
	local source = fs.readFile(`src/client/{file}`)
	assert(
		file == "TvScale.luau" or not string.find(source, "MaxTextSize", 1, true),
		`{file}: this text stays small on a TV. Use TvScale.limit`
	)
end

print("ok: the screens are bigger on a TV, and unchanged elsewhere")
