--!strict
-- The calm showpieces, by the ID of their part. The lightning dragon isn't here, because it has a player of its own.
local ShowpieceKit = require("./ShowpieceKit")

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
		require("./RemakeCannons"),
		require("./RemakeHeavyCannons"),
		require("./RemakeMachineGuns"),
		require("./RemakeHeavyMachineGuns"),
		require("./RemakeForbiddenGuns"),
		require("./RemakeLateGuns"),
		require("./RemakeFlaks"),
		require("./RemakeHeavyFlaks"),
		require("./RemakeBlades"),
		require("./RemakeHeavyBlades"),
		require("./RemakeSpecials"),
		require("./RemakeRams"),
		require("./RemakeShields"),
		require("./RemakeEmps"),
		require("./RemakeBlinks"),
	}
do
	for _, scene in list do
		scenes[scene.ID] = scene
	end
end

return scenes
