--!strict
-- What Justin asked for on 2026-12-23: the crate falls through the arena's dome, pilots take their mechs out to see what happened, and
-- they find the part. Nothing that was shown is hidden or revealed again. It is longer for rarer parts, and the light always tells the
-- true grade.
local CrateFilm = require("../src/shared/CrateFilm")

local before = 0
for grade = 1, 12 do
	local shots = CrateFilm.shots(grade)
	assert(shots[1].at == 0, "it starts right away")
	assert(shots[#shots].name == "Reveal", "the part is the last thing on the screen")
	local seen: { [string]: boolean } = {}
	for index, shot in shots do
		assert(not seen[shot.name], `grade {grade} shows {shot.name} twice`)
		assert(not (shot.name == "Outline" and seen.Reveal), "the outline came after the part itself")
		seen[shot.name] = true
		local last = shots[index - 1]
		assert(not last or math.abs(last.at + last.lasts - shot.at) < 0.001, "no gap between two shots")
	end
	-- Every grade tells the whole story: through the dome, mechs walk out, and the part is there.
	local dome, mechs = CrateFilm.starts(shots, "Dome"), CrateFilm.starts(shots, "Mechs")
	assert(dome and mechs and dome < mechs, "the crate breaks through the dome before the mechs come")
	assert(mechs < assert(CrateFilm.starts(shots, "Reveal")), "the mechs find the part")

	local length = CrateFilm.length(grade)
	assert(length >= before, "a rarer part never gets a shorter film")
	assert(length <= 13, "nobody waits longer than 13 seconds")
	before = length

	-- The part stays until the end, and after it.
	local reveal = assert(CrateFilm.starts(shots, "Reveal"))
	for step = 0, 150 do
		local now = step / 10
		assert((CrateFilm.at(shots, now).name == "Reveal") == (now >= reveal), "the part was hidden again")
	end

	-- The light turns from white to the grade's color once, before the crate hits the ground.
	local colored = 0
	for step = 0, 1500 do
		local share = CrateFilm.colored(shots, step / 100)
		assert(share >= colored, "the light changed back")
		colored = share
	end
	assert(CrateFilm.colored(shots, 0) == 0)
	assert(
		CrateFilm.colored(shots, assert(CrateFilm.starts(shots, "Impact"))) == 1,
		"it knows its color before it lands"
	)
end
assert(
	CrateFilm.length(1) < CrateFilm.length(4) and CrateFilm.length(9) < CrateFilm.length(10),
	"each strength is longer"
)
assert(
	math.abs(CrateFilm.over(0)) < 0.001 and CrateFilm.over(1) == 1 and CrateFilm.over(0.7) > 1,
	"it goes too far and settles"
)
