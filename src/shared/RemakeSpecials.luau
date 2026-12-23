--!strict
-- The effects of the missiles, seekers, drones and repair beams that were remade from the parts guide, in the format of `RemakeScenes`.
-- Each part has a file of its own in `Specials`.
local SceneTools = require("./SceneTools")
local ShowpieceKit = require("./ShowpieceKit")

-- The lamps were set in the preview. In Studio they colored whole blocks around the part, so the game shows this share of their
-- reach. `ShowpieceScenes` dims them, like those of every remade part.
local REACH = 0.7

local scenes: { ShowpieceKit.Scene } = {
	require("./Specials/CataclysmDrone"),
	require("./Specials/CataclysmMissile"),
	require("./Specials/CataclysmRepairBeam"),
	require("./Specials/CataclysmSeeker"),
	require("./Specials/ColossusDrone"),
	require("./Specials/ColossusMissile"),
	require("./Specials/ColossusRepairBeam"),
	require("./Specials/ColossusSeeker"),
	require("./Specials/ExtinctionDrone"),
	require("./Specials/ExtinctionMissile"),
	require("./Specials/ExtinctionRepairBeam"),
	require("./Specials/ExtinctionSeeker"),
	require("./Specials/ForbiddenDrone"),
	require("./Specials/ForbiddenMissile"),
	require("./Specials/ForbiddenRepairBeam"),
	require("./Specials/ForbiddenSeeker"),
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
		lamp.reach *= REACH
	end
end

return SceneTools.clean(scenes)
