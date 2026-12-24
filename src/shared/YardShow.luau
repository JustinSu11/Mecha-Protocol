--!strict
-- What the big screens on the yard's stage show, as docs/maps/yard-look.md says: one pilot's mech at a time, in turns.
local BuildRules = require("./BuildRules")

local YardShow = {}

-- The remote that tells the players in the hangar what to show, and the tags of the four screens and of the strip for text
-- below each one.
YardShow.REMOTE, YardShow.SCREEN, YardShow.STRIP = "YardShow", "StageScreen", "StageStrip"
-- How long each mech stays, in seconds.
YardShow.SECONDS = 12

-- One turn. `note` is a line of its own under the level, and `at` is this turn's place among the `count` that come around.
export type Turn = {
	id: number,
	name: string,
	level: number,
	note: string?,
	bay: number,
	-- Whether the mech is out in the yard, and not in its dock.
	isOut: boolean,
	build: BuildRules.Build,
	at: number,
	count: number,
}

-- Whose turn is next after `last`, and their place in the round. Going by ID, nobody loses or repeats a turn when others
-- come and go.
function YardShow.next(ids: { number }, last: number?): (number?, number)
	local order = table.clone(ids)
	table.sort(order)
	for at, id in order do
		if last == nil or id > last then
			return id, at
		end
	end
	return order[1], 1
end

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
