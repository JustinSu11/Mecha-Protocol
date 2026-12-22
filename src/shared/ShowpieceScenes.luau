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

return scenes
