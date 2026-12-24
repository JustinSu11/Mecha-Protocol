--!strict
-- What the big screens on the yard's stage show, as docs/maps/yard-look.md says: one pilot's mech at a time, in turns.
local BuildRules = require("./BuildRules")

local YardShow = {}

-- The remote that tells the players in the hangar what to show, and the tag of the four screens.
YardShow.REMOTE, YardShow.SCREEN = "YardShow", "StageScreen"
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

return YardShow
