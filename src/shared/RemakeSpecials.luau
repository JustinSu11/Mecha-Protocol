--!strict
-- The effects of the missiles, seekers, drones and repair beams that were remade from the parts guide, in the format of `RemakeScenes`.
-- Each part has a file of its own in `Specials`.
local SceneTools = require("./SceneTools")
local ShowpieceKit = require("./ShowpieceKit")

-- The lamps were set in the preview. In Studio they threw a big colored spot and white glints on the blocks around the part, so
-- the game shows this share of their light and reach. The part itself glows through its own meshes.
local LIGHT, REACH = 0.3, 0.7

local scenes: { ShowpieceKit.Scene } = {
	require("./Specials/CataclysmDrone"),
	require("./Specials/CataclysmRepairBeam"),
	require("./Specials/CataclysmSeeker"),
	require("./Specials/ColossusDrone"),
	require("./Specials/ColossusMissile"),
	require("./Specials/ColossusRepairBeam"),
	require("./Specials/ColossusSeeker"),
	require("./Specials/ExtinctionMissile"),
	require("./Specials/ExtinctionRepairBeam"),
	require("./Specials/ExtinctionSeeker"),
	require("./Specials/ForbiddenDrone"),
	require("./Specials/ForbiddenMissile"),
	require("./Specials/GodDrone"),
	require("./Specials/GodMissile"),
	require("./Specials/GodRepairBeam"),
	require("./Specials/GodSeeker"),
	require("./Specials/JunkDrone"),
	require("./Specials/JunkMissile"),
	require("./Specials/JunkRepairBeam"),
	require("./Specials/JunkSeeker"),
	require("./Specials/MilitaryDrone"),
	require("./Specials/MilitaryMissile"),
	require("./Specials/MilitaryRepairBeam"),
	require("./Specials/MilitarySeeker"),
	require("./Specials/RiotDrone"),
	require("./Specials/RiotMissile"),
	require("./Specials/RiotRepairBeam"),
	require("./Specials/RiotSeeker"),
	require("./Specials/SalvageDrone"),
	require("./Specials/SalvageMissile"),
	require("./Specials/SalvageRepairBeam"),
	require("./Specials/SalvageSeeker"),
	require("./Specials/SiegeDrone"),
	require("./Specials/SiegeMissile"),
	require("./Specials/SiegeRepairBeam"),
	require("./Specials/SiegeSeeker"),
	require("./Specials/StreetDrone"),
	require("./Specials/StreetMissile"),
	require("./Specials/StreetRepairBeam"),
	require("./Specials/StreetSeeker"),
	require("./Specials/WarlordDrone"),
	require("./Specials/WarlordMissile"),
	require("./Specials/WarlordRepairBeam"),
	require("./Specials/WarlordSeeker"),
}

for _, scene in scenes do
	for _, lamp in scene.lamps do
		lamp.bright *= LIGHT
		lamp.reach *= REACH
	end
end

return SceneTools.clean(scenes)
