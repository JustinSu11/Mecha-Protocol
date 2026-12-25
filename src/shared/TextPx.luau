--!strict
-- Turns the letter sizes of a design into Roblox's. A design's size is the letters' own, and Roblox's TextSize is the
-- height of a whole line, so the same number shows letters a third smaller. Every text size in the code is the design's.
local TextPx = {}

-- A line of our two fonts is this many times as tall as its letters: Oswald 1.48, Titillium Web 1.52.
TextPx.LINE = 1.5
-- The phone frames have letters a fifth smaller than the PC frames, and none under this size.
TextPx.PHONE, TextPx.LEAST_PHONE = 0.8, 11
-- A screen whose short side is under this many pixels is a phone.
TextPx.PHONE_SIDE = 500

function TextPx.isPhone(width: number, height: number): boolean
	return math.min(width, height) < TextPx.PHONE_SIDE
end

-- The TextSize for letters of `design` pixels on a PC. A phone gets `phone` pixels, or a fifth less than a PC.
function TextPx.size(design: number, isPhone: boolean, phone: number?): number
	local letters = if not isPhone
		then design
		elseif phone then phone
		else math.max(design * TextPx.PHONE, math.min(design, TextPx.LEAST_PHONE))
	return math.round(letters * TextPx.LINE)
end

-- About how wide capitals of `design` pixels are in Oswald, in pixels: a little more than its average letter.
function TextPx.capitals(text: string, design: number): number
	return math.ceil((utf8.len(text) or #text) * design * 0.54)
end

-- The same in bold Titillium Web, never less than they are.
function TextPx.boldCapitals(text: string, design: number): number
	return math.ceil((utf8.len(text) or #text) * design * 0.6)
end

-- How wide a number such as "24,000" is in Titillium Web, whose digits are all as wide.
function TextPx.number(text: string, design: number): number
	local digits = select(2, string.gsub(text, "%d", ""))
	return math.ceil((digits * 0.56 + (#text - digits) * 0.263) * design)
end

return TextPx
