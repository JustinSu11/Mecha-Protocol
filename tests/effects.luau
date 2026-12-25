--!strict
-- The effects of models from before the named sets of 2026-12-22, which `tests/sets.luau` checks. Back then Justin wanted "no
-- pieces share the same effects". The effects themselves are in Studio, so this checks their designs.
local fs = require("@lune/fs")

local Parts = require("../src/shared/Parts")

-- The share of words two effects may have in common.
local MOST_ALIKE = 0.5

local names: { [string]: boolean } = {}
local shooters: { [string]: boolean } = {}
-- Second and third designs take the effect of their set, see tests/designs.luau. The arched spider legs, the cloaking
-- parts, rotors and wings came after the sets, so they only have the effect of their set.
for id, part in Parts.list do
	local job = Parts.jobs[id]
	if
		part.grade >= 7
		and Parts.first[id] == id
		and job ~= "ArchSpiderLeg"
		and job ~= "Cloak"
		and job ~= "Rotor"
		and job ~= "Wing"
	then
		names[part.name] = true
		shooters[part.name] = if part.grade >= 10 and part.gun then true else nil
	end
end

local function wordsOf(text: string): ({ [string]: boolean }, number)
	local words, count = {}, 0
	for word in string.gmatch(string.lower(text), "%a+") do
		if #word > 3 and not words[word] then
			words[word] = true
			count += 1
		end
	end
	return words, count
end

local function likeness(one: string, other: string): number
	local words, count = wordsOf(one)
	local otherWords, otherCount = wordsOf(other)
	local same = 0
	for word in words do
		same += if otherWords[word] then 1 else 0
	end
	return same / math.max(1, math.min(count, otherCount))
end
assert(likeness("Sparks fall from the blade", "Sparks fall from the blade") == 1)
assert(likeness("Sparks fall from the blade", "Golden rings around a calm white eye") == 0)

local effects: { [string]: string } = {}
local hits: { [string]: string } = {}
for line in string.gmatch(fs.readFile("docs/references/effects/parts.md"), "[^\r\n]+") do
	local name, glow, movement = string.match(line, "^| ([^|]+) | ([^|]+) | ([^|]+) |$")
	local shooter, hit = string.match(line, "^| ([^|]+) | ([^|]+) |$")
	if name and glow and movement and name ~= "Part" and name ~= "---" then
		assert(names[name], `{name} isn't a part of grades 7 to 12`)
		assert(not effects[name], `{name} has two effects`)
		effects[name] = `{glow} {movement}`
	elseif shooter and hit and shooter ~= "Part" and shooter ~= "---" then
		assert(shooters[shooter], `{shooter} isn't a weapon that shoots or punches in grades 10 to 12`)
		hits[shooter] = hit
	end
end
for name in names do
	assert(effects[name], `{name} needs an effect of its own in docs/references/effects/parts.md`)
end
for name in shooters do
	assert(hits[name], `{name} needs its own effect where it hits`)
end
for _, list in { effects, hits } do
	for name, effect in list do
		for other, otherEffect in list do
			assert(
				name >= other or likeness(effect, otherEffect) < MOST_ALIKE,
				`{name} and {other} have nearly the same effect`
			)
		end
	end
end
print("ok: every high-grade part has an effect that no other part has")
