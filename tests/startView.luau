--!strict
-- The first view in the hangar must not start inside the rig (Danny's agent saw it at 849 x 646 on 2026-12-21).
-- The camera tries behind the player first, then the nearest sides, and in front last, each direction once. The clearest
-- one wins: on 2026-12-24 the view after a match looked through a gap in the rig's frame, which covered the pilot.
local StartView = require("../src/shared/StartView")

local steps = StartView.order()
assert(#steps == StartView.DIRECTIONS, `Tries {#steps} directions instead of {StartView.DIRECTIONS}`)
assert(steps[1] == 0, "Doesn't try straight behind the player first")
assert(steps[#steps] == StartView.DIRECTIONS // 2, "Doesn't try in front of the player last")
local tried: { [number]: boolean } = {}
for index, step in steps do
	assert(not tried[step], `Tries direction {step} twice`)
	tried[step] = true
	local away = math.min(step, StartView.DIRECTIONS - step)
	if index > 1 then
		local before = math.min(steps[index - 1], StartView.DIRECTIONS - steps[index - 1])
		assert(away >= before, `Tries direction {step} before one nearer to behind`)
	end
end

local front = StartView.DIRECTIONS // 2
assert(StartView.pick(function()
	return 0.6
end) == 0, "Doesn't start behind the player though every view is just as clear")
assert(StartView.pick(function(step)
	return if step == front then 1 elseif step == 0 then 0 else 0.4
end) == front, "Looks through a gap in the frame though the view from the front is clear")
assert(StartView.pick(function(step)
	return if step == 1 then 0.1 else 0
end) == 1, "Doesn't take the only direction that shows the player")
assert(StartView.pick(function()
	return 0
end) == nil, "Picks a direction the player can't be seen from")

-- From straight behind, the menu at the left edge covered the BUILD sign of the desk in the first Studio try on
-- 2026-12-24. So the view turned by 20 degrees to the desk comes first, unless something stands in the way there.
local degrees = 360 / StartView.DIRECTIONS
assert(math.abs(StartView.toDesk(true) * degrees - 20) < 0.01, "Doesn't turn 20 degrees to a desk on the left")
assert(math.abs(StartView.toDesk(false) * degrees + 20) < 0.01, "Doesn't turn 20 degrees to a desk on the right")
local desk = StartView.toDesk(true)
assert(StartView.pick(function()
	return 1
end, desk) == desk, "Doesn't turn to the desk though every view is just as clear")
-- In the second Studio try an arm of the rig stood at the edge of that view, before one of the nine spots around the
-- player that are looked at. Straight behind was all clear, so it won, and the menu covered the sign again.
assert(StartView.pick(function(step)
	return if step == desk then 8 / 9 else 1
end, desk) == desk, "Doesn't turn to the desk because of an arm at the edge of the view")
assert(StartView.pick(function(step)
	return if step == desk then 0.5 else 1
end, desk) == 0, "Turns to the desk though half of the view is blocked there")
print("startView: ok")
