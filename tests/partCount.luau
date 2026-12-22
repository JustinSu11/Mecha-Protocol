--!strict
-- What a crate held, as the reveal lists it: every kind once with its count, the best grade first.
local PartCount = require("../src/shared/PartCount")
local Parts = require("../src/shared/Parts")

local byGrade: { [number]: string } = {}
for id, part in Parts.list do
	byGrade[part.grade] = byGrade[part.grade] or id
end
local low, high = byGrade[1], byGrade[9]

local kinds, counts = PartCount.kinds({ low, high, low, low, "NotAPart" })
assert(#kinds == 2, "each kind shows once, and unknown ids are left out")
assert(kinds[1] == high and kinds[2] == low, "the best grade comes first")
assert(counts[low] == 3 and counts[high] == 1, "every copy is counted")
-- A crate lists its main part first. It stays in front of smaller parts of the same grade, in any order of the names.
for _, crate in { { "JunkBlade", "JunkArchSpiderLeg" }, { "JunkArchSpiderLeg", "JunkBlade" } } do
	assert(PartCount.kinds(crate)[1] == crate[1], "the main part comes first when the grades are equal")
end
assert(#PartCount.kinds({}) == 0, "nothing in, nothing out")
print("PartCount: OK")
