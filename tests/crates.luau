--!strict
local Crates = require("../src/shared/Crates")
local Parts = require("../src/shared/Parts")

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

-- Opening gives a main part of the chosen type and three structure parts of the crate's lowest grade.
local kinds = {
	Weapon = { Weapon = true },
	Movement = { Movement = true },
	Structure = { Structure = true, Cpu = true },
	Utility = { Utility = true, Joint = true, Arm = true },
}
for id, crate in Crates.list do
	local lowest = 12
	for grade in crate.odds do
		lowest = math.min(lowest, grade)
	end
	for _, choice in Crates.CHOICES do
		for _ = 1, 300 do
			local parts = Crates.open(crate, choice, math.random)
			assert(#parts == 4)
			local main = Parts.list[parts[1]]
			assert(kinds[choice][main.kind] and crate.odds[main.grade], `{id} gave {parts[1]} for {choice}`)
			for index = 2, 4 do
				local extra = Parts.list[parts[index]]
				assert(extra.kind == "Structure" and extra.grade == lowest, `{id} added {parts[index]}`)
			end
		end
	end
end
print("ok: every crate adds up to 100%, rolls exactly its odds and gives the chosen type")
