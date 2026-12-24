--!strict
-- What the bar at the top of the yard says during a test drive or while a part is tried, and where it goes. TestBar
-- draws it.
local BlackMarket = require("./BlackMarket")
local HudText = require("./HudText")
local Parts = require("./Parts")

local TestBarState = {}

export type Bar = {
	kind: "Test" | "Try",
	title: string,
	-- The line under the title of a test drive.
	detail: string?,
	-- The time left of a try, such as "0:42". It only informs: nothing about it blinks or hurries anyone.
	clock: string?,
	back: string,
	-- Under the bar, while they wait for a match.
	note: string?,
}

-- `trying` is the id of the part, and `endsAt` when the server takes it off. `mech` is which of their mechs is out.
function TestBarState.of(
	testing: boolean,
	trying: string?,
	mech: number?,
	endsAt: number?,
	now: number,
	queued: boolean
): Bar?
	local note = if queued then HudText.TEST_ENDS else nil
	local part = trying and Parts.list[trying]
	if part then
		return {
			kind = "Try",
			title = `TRYING {string.upper(part.name)}`,
			clock = if endsAt then HudText.clock(math.max(0, math.ceil(endsAt - now))) else nil,
			back = "BACK TO SHOP",
			note = note,
		}
	elseif testing then
		return {
			kind = "Test",
			title = if mech then `TESTING MECH {mech}` else "TESTING YOUR MECH",
			detail = "Nobody can hurt you in the yard",
			back = "BACK TO BUILD",
			note = note,
		}
	end
	return nil
end

-- The Black Market's offer for a part that was tried from there, unless it is gone or already bought. The usual price
-- would cost them more than the page they came from.
function TestBarState.offer(id: string, offers: { BlackMarket.Offer }, bought: { [string]: number }): BlackMarket.Offer?
	for _, offer in offers do
		if offer.id == id and not bought[id] then
			return offer
		end
	end
	return nil
end

-- Whether a try that just stopped ran out, and not that the player ended it or a match did.
function TestBarState.ranOut(endsAt: number?, now: number): boolean
	return endsAt ~= nil and now >= endsAt - 0.5
end

-- Whether the bar's key and controller button work: only while the bar shows, which is only while they drive, and never
-- while they type. The pilot menu has the same key and only listens on foot.
function TestBarState.listens(testing: boolean, trying: string?, typing: boolean): boolean
	return (testing or trying ~= nil) and not typing
end

-- How far the weapons' round buttons reach below the strip, with their names.
TestBarState.WEAPONS = 74

export type Spot = { x: number, y: number, h: number }

-- Where a bar `wide` pixels wide goes on a screen `width` wide, in pixels from the very top. It lies in the strip at the
-- top, between Roblox's buttons, which reach `left` and `right` pixels in. Where it doesn't fit there, as on an upright
-- phone, it goes under the strip of `strip` pixels and under the weapons, which a touch screen has there.
function TestBarState.place(
	width: number,
	compact: boolean,
	strip: number,
	wide: number,
	left: number,
	right: number
): Spot
	local h, y = if compact then 42 else 54, if compact then 6 else 14
	local x = (width - wide) // 2
	if wide <= width - left - right then
		return { x = math.clamp(x, left, width - right - wide), y = y, h = h }
	end
	return { x = x, y = strip + TestBarState.WEAPONS, h = h }
end

return TestBarState
