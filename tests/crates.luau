--!strict
local Crates = require("../src/shared/Crates")

for id, crate in Crates.list do
	-- Counted in hundredths of a percent, so rounding can't hide a mistake.
	local total = 0
	for grade, chance in crate.odds do
		assert(grade >= 1 and grade <= 12 and chance > 0, `{id} has a bad row`)
		total += math.round(chance * 100)
		assert(crate.paid or grade < 10 or id == "Doomsday", `{id} gives away a Robux grade`)
	end
	assert(total == 10000, `The odds of {id} add up to {total / 100}%, not 100%`)

	-- Every grade comes up exactly as often as the odds screen says.
	local counts: { [number]: number } = {}
	for step = 0, 9999 do
		local grade = Crates.gradeFor(crate, (step + 0.5) / 10000)
		counts[grade] = (counts[grade] or 0) + 1
	end
	for grade = 1, 12 do
		local expected = math.round((crate.odds[grade] or 0) * 100)
		assert((counts[grade] or 0) == expected, `{id} gave grade {grade} {counts[grade]} times, not {expected}`)
	end
	local best, worst = Crates.gradeFor(crate, 0), Crates.gradeFor(crate, 1 - 2 ^ -53)
	assert(crate.odds[best] and crate.odds[worst] and best > worst, `{id} broke at the ends`)
end
print("ok: every crate adds up to 100% and rolls exactly its odds")
