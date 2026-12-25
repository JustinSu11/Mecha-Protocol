--!strict
-- The calm showpieces, by the ID of their part. The lightning dragon isn't here, because it has a player of its own.
local Parts = require("./Parts")
local ShowpieceKit = require("./ShowpieceKit")

-- Themes and effects start at this grade ("Part grades" in docs/DESIGN.md). The scenes of lower grades never play.
local FIRST_GRADE = 7

-- How much of their written brightness the lamps of the remade parts keep. At full strength they threw hard, colored spots on the
-- ground and on the mech by day, seen in Studio on 2026-12-23.
local LAMPS = 0.35

local scenes: { [string]: ShowpieceKit.Scene } = {}
for _, scene in
	{
		require("./BlackHoleGun") :: ShowpieceKit.Scene,
		require("./DyingStar") :: ShowpieceKit.Scene,
		require("./IceWolf") :: ShowpieceKit.Scene,
		require("./OtherMirror") :: ShowpieceKit.Scene,
		require("./RamClock") :: ShowpieceKit.Scene,
		require("./Spellbook") :: ShowpieceKit.Scene,
		require("./VolcanoWheel") :: ShowpieceKit.Scene,
	}
do
	scenes[scene.ID] = scene
end
for _, scene in require("./CalmScenes") do
	scenes[scene.ID] = scene
end
for _, list in
	{
		require("./RemakeScenes"),
		require("./RemakeWheels"),
		require("./RemakeTracks"),
		require("./RemakePads"),
		require("./RemakeThrusters"),
		require("./RemakeStabilizers"),
		require("./RemakeLegs"),
		require("./RemakeHighLegs"),
		require("./RemakeCannons"),
		require("./RemakeHeavyCannons"),
		require("./RemakeHeavyMachineGuns"),
		require("./RemakeForbiddenGuns"),
		require("./RemakeLateGuns"),
		require("./RemakeHeavyFlaks"),
		require("./RemakeHeavyBlades"),
		require("./RemakeSpecials"),
		require("./RemakeArmWarlord"),
		require("./RemakeArmColossus"),
		require("./RemakeArmCataclysm"),
		require("./RemakeArmExtinction"),
		require("./RemakeArmGod"),
		require("./RemakeArmForbidden"),
		require("./RemakeRams"),
		require("./RemakeShields"),
		require("./RemakeEmps"),
		require("./RemakeBlinks"),
		require("./RemakeDeadsky"),
		require("./RemakeVoid"),
		require("./RemakeWings"),
		require("./RemakeStarburner"),
		require("./RemakeCloakWarlord"),
		require("./RemakeCloakColossus"),
		require("./RemakeCloakCataclysm"),
		require("./RemakeCloakExtinction"),
		require("./RemakeCloakGod"),
		require("./RemakeCloakForbidden"),
	}
do
	for _, scene in list :: { ShowpieceKit.Scene } do
		if Parts.list[scene.ID].grade < FIRST_GRADE then
			continue
		end
		for _, lamp in scene.lamps do
			lamp.bright *= LAMPS
		end
		scenes[scene.ID] = scene
	end
end

return scenes
