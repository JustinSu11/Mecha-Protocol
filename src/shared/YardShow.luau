--!strict
-- What the big screens on the yard's stage show, as docs/maps/yard-look.md says: the mechs of the best
-- pilots, one at a time.
local BuildRules = require("./BuildRules")

local YardShow = {}

-- The tags of the four screens and of the strip for text below each one.
YardShow.SCREEN, YardShow.STRIP = "StageScreen", "StageStrip"
-- How long each mech stays, in seconds, and how many of the best get a turn.
YardShow.SECONDS, YardShow.MOST = 12, 10

-- One turn. `place` is the pilot's place among the best, and `note` says of what, such as "No. 3 this week". `at` is this
-- turn's place among the `count` that come around.
export type Turn = {
	id: number,
	name: string,
	place: number,
	note: string,
	score: number,
	build: BuildRules.Build,
	at: number,
	count: number,
}

-- What the strips say about the next match, from left to right: one text if nobody waits for it, and three otherwise.
-- `timeLeft` is in seconds, and nothing while another match still runs.
function YardShow.strip(queued: number, timeLeft: number?): { string }
	if queued == 0 then
		return { "PRESS FIGHT TO PLAY" }
	end
	local starts = if not timeLeft
		then "SOON"
		elseif timeLeft <= 0 then "NOW"
		else string.format("%d:%02d", timeLeft // 60, timeLeft % 60)
	return { "NEXT FIGHT", starts, if queued == 1 then "1 PILOT IN" else `{queued} PILOTS IN` }
end

return YardShow
