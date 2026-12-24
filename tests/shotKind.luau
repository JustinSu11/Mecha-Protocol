--!strict
-- What each gun shoots. Justin on 2026-12-24: "Some of our weapons are actual bullets, where some of our weapons are energy
-- and plasma. Their names should be pretty obvious as to which is which".
local Parts = require("../src/shared/Parts")
local ShotKind = require("../src/shared/ShotKind")

for id in ShotKind.guns do
	local part = Parts.list[id]
	assert(part and part.gun and not part.gun.punch, `{id} is no gun`)
end

-- A name that says it is never sorted as something else.
local SAYS: { [string]: ShotKind.Kind } = {
	Thunder = "Energy",
	Fire = "Plasma",
	Burning = "Plasma",
	Magma = "Plasma",
	Sun = "Plasma",
	Rivet = "Bullet",
	Nail = "Bullet",
	Shrapnel = "Bullet",
}
local count: { [string]: number } = {}
for id, part in Parts.list do
	if not part.gun or part.gun.punch then
		continue
	end
	local kind = ShotKind.of(id)
	count[kind] = (count[kind] or 0) + 1
	-- "railgun is more like energy sounding and less explosiony"
	if Parts.jobs[id] == "Railgun" then
		assert(kind == "Energy", `{part.name} is a railgun`)
	else
		-- Parts of grades 1 to 6 are what their grade is called, without themes.
		assert(part.grade >= 7 or part.gun.mend or kind == "Bullet", `{part.name} is a plain gun`)
		for word, wanted in SAYS do
			if part.grade >= 7 and string.find(part.name, `%f[%a]{word}`) then
				assert(kind == wanted, `{part.name} shoots {kind}`)
			end
		end
	end
end
print(`{count.Bullet} guns shoot bullets, {count.Energy} energy and {count.Plasma} plasma`)
