--!strict
-- Justin asked on 2026-12-21 that the filters of the shop's Parts tab start on every grade and type. In the design's
-- frame the first cards show one part of each grade, the lowest first.
local Grades = require("../src/shared/Grades")
local Parts = require("../src/shared/Parts")
local StoreList = require("../src/shared/StoreList")

assert(#Grades.names == 12, "The shop has a filter for each of the twelve grades")
local all = StoreList.of(nil, nil)
local seen: { [string]: boolean } = {}
for at = 1, 24 do
	assert(Parts.list[all[at]].grade == (at - 1) % 12 + 1, `Card {at} isn't the next grade`)
end
for _, id in all do
	assert(not seen[id], `{id} is listed twice`)
	seen[id] = true
end
local kinds: { [string]: number } = {}
for grade = 1, 12 do
	local ofGrade = StoreList.of(grade, nil)
	assert(#ofGrade > 0, `Grade {grade} has no parts`)
	for _, id in ofGrade do
		assert(seen[id] and Parts.list[id].grade == grade, `{id} isn't in the whole list, or has the wrong grade`)
		kinds[Parts.list[id].kind] = (kinds[Parts.list[id].kind] or 0) + 1
	end
end
local total = 0
for name, count in kinds do
	local ofKind = StoreList.of(nil, name :: Parts.Kind)
	assert(#ofKind == count, `Any grade of {name} lists {#ofKind} parts, not {count}`)
	total += count
	for _, id in StoreList.of(3, name :: Parts.Kind) do
		assert(Parts.list[id].grade == 3 and Parts.list[id].kind == name, `{id} passes both filters by mistake`)
	end
end
assert(total == #all, "The whole list has a part that no grade has")
print(`ok: the shop lists all {#all} parts, one grade after the other, and fewer with a filter`)
