--!strict
-- Justin asked on 2026-12-21 that the filters of the shop's Parts tab start on "Any" and include it.
local Grades = require("../src/shared/Grades")
local Parts = require("../src/shared/Parts")
local StoreList = require("../src/shared/StoreList")

assert(#Grades.names == 12, "The shop has a filter for each of the twelve grades")
local all = StoreList.of(nil, nil)
local seen: { [string]: boolean } = {}
local last = 0
for _, id in all do
	assert(not seen[id], `{id} is listed twice`)
	seen[id] = true
	assert(Parts.list[id].grade >= last, "The lowest grade comes first")
	last = Parts.list[id].grade
end
local kinds: { [string]: number } = {}
for grade = 1, 12 do
	local ofGrade = StoreList.of(grade, nil)
	assert(#ofGrade > 0, `Grade {grade} has no parts`)
	for _, id in ofGrade do
		assert(seen[id] and Parts.list[id].grade == grade, `{id} isn't under Any, or has the wrong grade`)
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
assert(total == #all, "Any lists a part that no grade has")
print(`ok: the shop lists all {#all} parts under Any, and fewer with a filter`)
