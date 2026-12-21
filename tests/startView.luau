--!strict
-- The first view in the hangar must not start inside the rig (Danny's agent saw it at 849 x 646 on 2026-12-21).
-- The camera tries behind the player first, then the nearest sides, and in front last, each direction once.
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
print("startView: ok")
