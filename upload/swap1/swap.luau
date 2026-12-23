-- Moves the old models of these parts out of the way. Run it in Studio's command bar or through the Studio connector, right after
-- the backup version, with NAMES from out/<name>.txt. It changes nothing if a model is missing its place.
local NAMES: { string } = { "WarlordRamPlate", "GodWheel", "WarlordTrack", "GodTrack", "WarlordWheel", "CataclysmWheel", "ColossusTrack", "WarlordThruster", "CataclysmEmp", "ColossusThruster", "ExtinctionThruster", "ColossusWheel", "GodHoverPad", "CataclysmHoverStabilizer", "CataclysmThruster", "CataclysmTrack", "ColossusHoverPad", "ExtinctionWheel", "WarlordHoverPad", "WarlordHoverStabilizer", "ColossusHoverStabilizer", "ExtinctionHoverStabilizer", "GodHoverStabilizer", "ForbiddenHoverStabilizer", "CataclysmHoverPad", "ExtinctionTrack", "ForbiddenTrack", "ForbiddenWheel", "WarlordSkateLeg", "CataclysmMachineGun", "ColossusMachineGun", "ExtinctionCannon", "ExtinctionMachineGun", "ForbiddenCannon", "CataclysmBlade", "ColossusBlade", "ExtinctionBlade", "GodBlade", "WarlordBlade", "WarlordCannon", "GodMachineGun", "ForbiddenMachineGun", "WarlordFlak", "CataclysmFlak", "ExtinctionFlak", "GodFlak", "ForbiddenFlak", "ColossusDrone", "ColossusMissile", "WarlordDrone", "WarlordMissile", "CataclysmDrone", "CataclysmRepairBeam", "CataclysmSeeker", "ColossusRepairBeam", "ColossusSeeker", "ExtinctionMissile", "ExtinctionRepairBeam", "ExtinctionSeeker", "ForbiddenDrone", "ForbiddenMissile", "GodDrone", "GodMissile", "GodRepairBeam", "GodSeeker", "WarlordRepairBeam", "WarlordSeeker", "WarlordEmp", "ColossusEmp", "ExtinctionEmp", "GodEmp", "ForbiddenEmp", "ColossusShield", "CataclysmShield", "ExtinctionShield", "WarlordShield", "ForbiddenShield", "ColossusRamPlate", "CataclysmRamPlate", "ExtinctionRamPlate", "GodRamPlate", "ForbiddenRamPlate", "WarlordBlink", "ColossusBlink", "CataclysmBlink", "ExtinctionBlink", "GodBlink", "ForbiddenBlink", "ColossusReverseLeg", "CataclysmReverseLeg", "ExtinctionReverseLeg", "GodReverseLeg", "ForbiddenReverseLeg", "ExtinctionSkateLeg", "GodSkateLeg", "ForbiddenSkateLeg", "GodShield", "ForbiddenRailgun", "ColossusFlak", "GodCannon", "WarlordLauncher", "WarlordReverseLeg2", "ColossusQuadLeg", "CataclysmSkateLeg", "GodArchSpiderLeg", "ForbiddenSpiderLeg2", "HoleRubble", "WarBanner", "WorldRing", "WorldTrail" }
local FOLDER = "BeforeRemakes"
local ServerStorage = game:GetService("ServerStorage")
local models = game:GetService("ReplicatedStorage").PartModels
local old = ServerStorage:FindFirstChild("OldPartModels") or Instance.new("Folder")
old.Name, old.Parent = "OldPartModels", ServerStorage
assert(not old:FindFirstChild(FOLDER), "this folder is there already: pick a new name")
local folder = Instance.new("Folder")
folder.Name, folder.Parent = FOLDER, old
local moved, none = 0, {}
for _, name in NAMES do
	for _, each in { name, name .. "Full" } do
		local model = models:FindFirstChild(each)
		if model then
			model.Parent = folder
			moved += 1
		else
			table.insert(none, each)
		end
	end
end
print(`MOVED {moved}, had no model: {table.concat(none, " ")}`)
