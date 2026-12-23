--!strict
-- The effects of the missiles, seekers, drones and repair beams that were remade from the parts guide, in the format of `RemakeScenes`.
-- Each part has a file of its own in `Specials`.
local ShowpieceKit = require("./ShowpieceKit")

local scenes: { ShowpieceKit.Scene } = {
	require("./Specials/ColossusDrone"),
	require("./Specials/ColossusMissile"),
	require("./Specials/JunkDrone"),
	require("./Specials/JunkMissile"),
	require("./Specials/JunkRepairBeam"),
	require("./Specials/JunkSeeker"),
	require("./Specials/MilitaryDrone"),
	require("./Specials/MilitaryMissile"),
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
	require("./Specials/StreetDrone"),
	require("./Specials/StreetMissile"),
	require("./Specials/StreetRepairBeam"),
	require("./Specials/StreetSeeker"),
	require("./Specials/WarlordDrone"),
	require("./Specials/WarlordMissile"),
}

return scenes
