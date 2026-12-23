-- Moves the old models of these parts out of the way. Run it in Studio's command bar or through the Studio connector, right after
-- the backup version, with NAMES from out/<name>.txt. It changes nothing if a model is missing its place.
local NAMES: { string } = { "JunkBlink", "JunkEmp", "JunkRamPlate", "JunkShield", "MilitaryBlink", "MilitaryEmp", "MilitaryRamPlate", "MilitaryShield", "RiotBlink", "RiotEmp", "RiotRamPlate", "RiotShield", "SalvageBlink", "SalvageEmp", "SalvageRamPlate", "SalvageShield", "SiegeBlink", "SiegeEmp", "SiegeRamPlate", "SiegeShield", "StreetBlink", "StreetEmp", "StreetRamPlate", "StreetShield", "CataclysmCannon", "CataclysmFist", "ColossusCannon", "ColossusFist", "ExtinctionFist", "ForbiddenFist", "GodFist", "JunkFist", "MilitaryFist", "RiotFist", "SalvageFist", "SiegeFist", "StreetFist", "WarlordFist", "WarlordMachineGun", "ColossusSkateLeg", "JunkHoverPad", "JunkHoverStabilizer", "JunkReverseLeg", "JunkSkateLeg", "JunkThruster", "JunkTrack", "JunkWheel", "MilitaryHoverPad", "MilitaryHoverStabilizer", "MilitaryReverseLeg", "MilitarySkateLeg", "MilitaryThruster", "MilitaryTrack", "MilitaryWheel", "RiotHoverPad", "RiotHoverStabilizer", "RiotReverseLeg", "RiotSkateLeg", "RiotThruster", "RiotTrack", "RiotWheel", "SalvageHoverPad", "SalvageHoverStabilizer", "SalvageReverseLeg", "SalvageSkateLeg", "SalvageThruster", "SalvageTrack", "SalvageWheel", "SiegeHoverPad", "SiegeHoverStabilizer", "SiegeReverseLeg", "SiegeSkateLeg", "SiegeThruster", "SiegeTrack", "SiegeWheel", "StreetHoverPad", "StreetHoverStabilizer", "StreetReverseLeg", "StreetSkateLeg", "StreetThruster", "StreetTrack", "StreetWheel", "WarlordReverseLeg", "CataclysmDrone", "CataclysmMissile", "ColossusDrone", "ExtinctionDrone", "ExtinctionHoverPad", "ExtinctionMissile", "ForbiddenDrone", "ForbiddenHoverPad", "ForbiddenMissile", "ForbiddenThruster", "GodDrone", "GodMissile", "GodThruster", "JunkDrone", "JunkMissile", "JunkRepairBeam", "JunkSeeker", "MilitaryDrone", "MilitaryMissile", "MilitaryRepairBeam", "MilitarySeeker", "RiotDrone", "RiotMissile", "RiotRepairBeam", "RiotSeeker", "SalvageDrone", "SalvageMissile", "SalvageRepairBeam", "SalvageSeeker", "SiegeDrone", "SiegeMissile", "SiegeRepairBeam", "SiegeSeeker", "StreetDrone", "StreetMissile", "StreetRepairBeam", "StreetSeeker", "WarlordDrone" }
local FOLDER = "BeforeRemakes2"
local ServerStorage = game:GetService("ServerStorage")
local models = game:GetService("ReplicatedStorage").PartModels
local old = ServerStorage:FindFirstChild("OldPartModels") or Instance.new("Folder")
old.Name, old.Parent = "OldPartModels", ServerStorage
assert(not old:FindFirstChild(FOLDER), "this folder is there already: pick a new name")
local folder = Instance.new("Folder")
folder.Name, folder.Parent = FOLDER, old
local moved, none = 0, {}
for _, name in NAMES do
	for _, each in { name, name .. "Full", name .. "Left", name .. "LeftFull" } do
		local model = models:FindFirstChild(each)
		if model then
			model.Parent = folder
			moved += 1
		elseif not string.find(each, "Left") then
			table.insert(none, each)
		end
	end
end
print(`MOVED {moved}, had no model: {table.concat(none, " ")}`)
