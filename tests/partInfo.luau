--!strict
local Grades = require("../src/shared/Grades")
local PartInfo = require("../src/shared/PartInfo")
local Parts = require("../src/shared/Parts")

assert(PartInfo.number(126.00000000000001) == "126" and PartInfo.number(12.6) == "12.6")
assert(PartInfo.number(0.15) == "0.2" and PartInfo.number(7750) == "7,750")

local function has(id: string, line: string)
	assert(
		table.find(PartInfo.lines(id), line),
		`{id} should say "{line}", got:\n{table.concat(PartInfo.lines(id), "\n")}`
	)
end
has("JunkCannon", "Junk-Grade weapon")
has("JunkCannon", "Power 100, health 305, weight 25")
has("JunkCannon", "Shoots for 224 damage every 1.5 s")
has("JunkCannon", "Reaches 2,260 studs")
has("JunkCannon", "Nothing attaches to it")
has("JunkFist", "Punches for 150 damage every 1 s")
has("JunkMachineGun", "Shoots for 32 damage every 0.29 s")
has("JunkScattergun", "Shoots for 8 pellets of 51 damage every 0.87 s")
has("JunkLauncher", "Bursts over 44 studs, weaker toward the edge")
has("JunkMortar", "Drops from above 2 s after firing, over cover")
has("JunkFlak", "Bursts over 85 studs near a mech that is off the ground")
has("JunkFlak", "Each burst in a row hits harder, up to 4 times as hard")
has("JunkMissile", "Shoots for 93 damage every 0.56 s")
has("JunkMissile", "Locks for 2.5 s before it fires")
has("JunkMissile", "Turns onto a mech up to 12 degrees off the aim")
has("JunkRepairBeam", "Repairs a squadmate by 13 health every 0.15 s")
-- The words fit a keyboard, a controller and a touch screen alike, so they name no key.
has("JunkBlink", "Its ability jumps the mech 150 studs the way it faces")
has("JunkEmp", "Its ability jams the weapons of enemies within 200 studs for 3 s")
has("JunkEmp", "Works again after 16 s. A mech can carry one ability part")
has("JunkCloak", "Hides the mech for 15.5 s with full weapon energy")
has("JunkCloak", "Ends when it attacks or takes damage")
has("JunkCloak", "Others see it shimmer within 200 studs")
has("JunkCloak", "Works again after 10 s. A mech can carry one ability part")
has("RiotCloak", "Others see it shimmer within 100 studs")
has("JunkLeg", "Speed 205, carries 120 weight")
has("JunkLeg", "Keeps 70% of its speed on steep heaps")
has("JunkReverseLeg", "Jumps up to 35 studs high")
has("JunkQuadLeg", "Hold jump in the air to hover for 4 s")
has("JunkQuadLeg", "Pushed around 20% less")
has("RiotQuadLeg", "Pushed around 40% less")
has("JunkSkateLeg", "Can switch to skating: speed 250, 50% of the grip")
has("JunkFrame", "5 attachment points")
has("JunkShield", "Soaks up 300 damage for the whole mech")
has("JunkShield", "Each extra shield adds 25% of its own, up to 4 extra")
has("ForbiddenShield", "A mech of Calamity parts takes 33% less damage from bots")
has("MilitaryLeg", "A mech of Military parts takes 12% less damage from bots")
has("JunkShield", "Refills after 10 s without damage")
has("JunkHoverStabilizer", "Cuts the spin of a floating or flying mech by 75%")
has("JunkThruster", "Pushes the mech the way it points with 5,000 thrust")
has("JunkBlade", "Cuts for 22 damage 4.5 times a second while it touches an enemy")
-- Below a closing speed of 20 a bump is free, and driving counts 1/2.5 of its speed, so that is 50 studs a second.
has("JunkRamPlate", "Ramming deals 1.2 damage for each stud per second above 50")
has("JunkTrack", "Anchor: pushed around 30% less")
has("JunkTrack", "Pushed around 20% less")
has("JunkTrack", "Too heavy to jump. Only thrusters lift it")
has("JunkSpiderLeg", "Keeps the mech at full speed until more than half of these legs are lost")
has("StreetWheel", "Street-Grade movement part, Racer style")
has("StreetWheel", "+ 20% faster")
has("StreetWheel", "- 25% less health")
has("MilitaryLeg", "Military-Grade movement part")
has("StreetLeg", "Street-Grade movement part, Springer style")
has("StreetLeg", "- 15% less health")
-- The World-Breaker's reload includes its charge.
has("ForbiddenCannon", "Calamity-Grade weapon, Charger style")
has("ForbiddenCannon", "Charges for 0.9 s before each shot")
has("ForbiddenCannon", "Shoots for 347.2 damage every 1.5 s")

-- The second line of the design's cards: only what the part is, because the strip above it already names the grade.
for id, name in
	{
		SiegeMissile = "Missile",
		MilitaryRepairBeam = "Repair beam",
		ColossusDrone = "Drone",
		CataclysmEmp = "EMP",
		SalvageRotor = "Rotor",
	}
do
	assert(PartInfo.short(id) == name, `{id} is called "{PartInfo.short(id)}" on its card, not "{name}"`)
end

-- Every part gets a short description without stray decimals.
for id, part in Parts.list do
	-- A phone's inventory row has room for this much.
	local longest = `{Grades.shown[part.grade]}-Grade movement part`
	assert(#PartInfo.short(id) <= #longest, `{PartInfo.short(id)} is too long for a row`)
	local lines = PartInfo.lines(id)
	assert(#lines >= 3, `{id} needs a description`)
	for _, line in lines do
		-- Only the time between shots may have two decimals, and it has to be the real one.
		local every = string.match(line, "damage every ([%d%.]+) s$")
		if every and part.gun then
			local real = part.gun.cooldown + (if part.gun.fly then 0 else part.gun.charge or 0)
			assert(math.abs(assert(tonumber(every)) - real) < 0.0051, `{id} shoots every {real} s, not {every}`)
			assert(not string.find(every, "%.%d%d%d"), `{id} shows too many decimals: {line}`)
		end
		local rest = string.gsub(line, "every [%d%.]+ s$", "")
		assert(not string.find(rest, "%.%d%d"), `{id} shows too many decimals: {line}`)
		local isBroken = string.find(line, "%f[%a]nan%f[%A]") or string.find(line, "%f[%a]inf%f[%A]")
		assert(not isBroken, `{id} shows a broken number: {line}`)
	end
end
print("ok: what every part says about itself")
