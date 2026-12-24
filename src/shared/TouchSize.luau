--!strict
-- The smallest a button may be for a thumb, and the smallest a text may be to read on a phone, in pixels.
local TouchSize = {}

-- Apple asks for 44 points, and Roblox's docs say to keep touch targets big.
TouchSize.LEAST = 44
TouchSize.LEAST_TEXT = 12

-- How tall or wide a button of `pixels` is. A PC and a TV keep the design's size.
function TouchSize.button(pixels: number, isTouch: boolean): number
	return if isTouch then math.max(pixels, TouchSize.LEAST) else pixels
end

return TouchSize
