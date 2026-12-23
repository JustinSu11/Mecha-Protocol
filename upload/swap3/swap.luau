-- Moves the old models of these parts out of the way. Run it in Studio's command bar or through the Studio connector, right after
-- the backup version, with NAMES from out/<name>.txt. It changes nothing if a model is missing its place.
local NAMES: { string } = { "ForbiddenBlade", "JunkBlade", "JunkCannon", "JunkFlak", "JunkMachineGun", "MilitaryBlade", "MilitaryCannon", "MilitaryFlak", "MilitaryMachineGun", "RiotBlade", "RiotCannon", "RiotFlak", "RiotMachineGun", "SalvageBlade", "SalvageCannon", "SalvageFlak", "SalvageMachineGun", "SiegeBlade", "SiegeCannon", "SiegeFlak", "SiegeMachineGun", "StreetBlade", "StreetCannon", "StreetFlak", "StreetMachineGun", "SalvageWheel", "SiegeReverseLeg", "ForbiddenRepairBeam", "ForbiddenSeeker", "JunkDrone", "MilitaryDrone", "MilitaryMissile", "MilitarySeeker", "SiegeDrone" }
local FOLDER = "BeforeRemakes3"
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
