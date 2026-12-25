-- Run once in EDIT mode of the LOCAL copy with execute_luau. Puts the two test scripts in and turns on the game's test mode.
-- clean.luau takes all of it out again.
assert(not game:GetService("RunService"):IsRunning(), "PLAY STOP: run this in Edit, not in Play")
local function add(class: string, parent: Instance, source: string)
	local old = parent:FindFirstChild("WeakPlay")
	if old then
		old:Destroy()
	end
	local made = Instance.new(class) :: any
	made.Name, made.Source, made.Parent = "WeakPlay", source, parent
end
assert(workspace:FindFirstChild("SoloYard"), "PLAY STOP: this place has no SoloYard, is it the local copy?")
add("Script", game:GetService("ServerScriptService"), [===[-- PLAY TEST, only for ServerScriptService of the LOCAL copy, never for the repo or the shared place. Goes with client.luau.
-- Workspace attributes: MechTest = 0 (set in Edit, starts the game's own test mode), WeakPage = 1 to 15, WeakCam = 0 for the whole
-- page, 1 to 9 for one mech, -1 for the game's own camera. The pages were worked out and checked by make.luau.
local HttpService = game:GetService("HttpService")
local Lighting = game:GetService("Lighting")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local ServerScriptService = game:GetService("ServerScriptService")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local Server = ServerScriptService:WaitForChild("Server")
local DATA = HttpService:JSONDecode([==[{"pages":[[["CataclysmMortar","CataclysmArchSpiderLeg",1],["CataclysmLauncher","CataclysmSpiderLeg",2],["CataclysmScattergun","CataclysmQuadLeg",3],["CataclysmRailgun2","CataclysmLeg",4],["CataclysmMortar2","CataclysmArchSpiderLeg2",1],["CataclysmLauncher2","CataclysmSpiderLeg2",2],["CataclysmScattergun2","CataclysmQuadLeg2",3],["CataclysmRailgun3","CataclysmLeg2",4],["CataclysmMortar3","CataclysmArchSpiderLeg3",1]],[["CataclysmLauncher3","CataclysmSpiderLeg3",2],["CataclysmScattergun3","CataclysmQuadLeg3",3],["ColossusRailgun","CataclysmLeg3",4],["ColossusMortar","ColossusArchSpiderLeg",1],["ColossusLauncher","ColossusSpiderLeg",2],["ColossusScattergun","ColossusQuadLeg",3],["ColossusMortar2","ColossusLeg",5],["ColossusRailgun2","ColossusArchSpiderLeg2",6],["ColossusLauncher2","ColossusSpiderLeg2",2]],[["ColossusScattergun2","CataclysmSkateLeg",7],["ColossusMortar3","ColossusQuadLeg2",8],["ColossusLauncher3","ColossusArchSpiderLeg3",9],["ColossusRailgun3","ColossusSpiderLeg3",10],["ColossusScattergun3","ColossusLeg2",11],["ExtinctionMortar","ColossusQuadLeg3",8],["ExtinctionLauncher","ExtinctionArchSpiderLeg",9],["ExtinctionRailgun","ExtinctionSpiderLeg",10],["ExtinctionScattergun","ColossusLeg3",11]],[["ExtinctionMortar2","WarlordReverseLeg",12],["ExtinctionLauncher2","ExtinctionArchSpiderLeg2",9],["ExtinctionMortar3","ExtinctionSpiderLeg2",13],["ExtinctionScattergun2","ExtinctionQuadLeg",3],["ExtinctionRailgun2","ExtinctionLeg2",4],["ExtinctionLauncher3","ExtinctionArchSpiderLeg3",9],["ForbiddenMortar","ExtinctionSpiderLeg3",13],["ExtinctionScattergun3","ExtinctionQuadLeg2",3],["ExtinctionRailgun3","ForbiddenArchSpiderLeg",6]],[["ForbiddenLauncher","ForbiddenSpiderLeg",2],["ForbiddenMortar2","ExtinctionLeg3",5],["ForbiddenScattergun","ExtinctionQuadLeg3",3],["ForbiddenRailgun2","ForbiddenArchSpiderLeg2",6],["ForbiddenLauncher2","ForbiddenSpiderLeg2",2],["ForbiddenMortar3","ForbiddenLeg",5],["ForbiddenScattergun2","ForbiddenQuadLeg",3],["GodMortar","ForbiddenArchSpiderLeg3",1],["ForbiddenLauncher3","ForbiddenSpiderLeg3",2]],[["ForbiddenRailgun3","ForbiddenLeg2",4],["ForbiddenScattergun3","ForbiddenQuadLeg2",3],["GodMortar2","GodArchSpiderLeg",1],["GodLauncher","GodSpiderLeg",2],["GodRailgun","ForbiddenLeg3",4],["GodScattergun2","ForbiddenQuadLeg3",3],["GodMortar3","GodArchSpiderLeg2",1],["GodLauncher2","GodSpiderLeg2",2],["GodRailgun2","ColossusSkateLeg",14]],[["GodScattergun3","GodArchSpiderLeg3",15],["MilitaryMortar","GodSpiderLeg3",13],["GodLauncher3","GodQuadLeg",16],["MilitaryMortar3","GodLeg",5],["MilitaryScattergun","MilitaryArchSpiderLeg",15],["GodRailgun3","MilitarySpiderLeg",10],["MilitaryLauncher2","GodQuadLeg2",16],["RiotMortar2","GodLeg2",5],["MilitaryScattergun2","MilitaryArchSpiderLeg3",15]],[["MilitaryLauncher3","MilitarySpiderLeg2",2],["MilitaryRailgun2","GodQuadLeg3",17],["SiegeMortar","GodLeg3",5],["MilitaryScattergun3","MilitarySpiderLeg3",18],["SiegeLauncher2","RiotArchSpiderLeg",9],["SiegeRailgun2","MilitaryQuadLeg",17],["SiegeMortar2","MilitaryLeg2",5],["SiegeScattergun","RiotArchSpiderLeg2",15],["SiegeLauncher3","RiotSpiderLeg",2]],[["SiegeMortar3","MilitaryQuadLeg2",8],["WarlordRailgun","RiotArchSpiderLeg3",6],["WarlordScattergun","RiotSpiderLeg2",18],["WarlordLauncher","MilitaryLeg3",19],["WarlordMortar","MilitaryQuadLeg3",8],["WarlordRailgun2","RiotSpiderLeg3",10],["WarlordScattergun2","SiegeArchSpiderLeg",15],["WarlordLauncher2","SiegeLeg",19],["WarlordMortar2","WarlordReverseLeg2",12]],[["WarlordRailgun3","SiegeArchSpiderLeg2",6],["WarlordScattergun3","SiegeSpiderLeg",18],["WarlordLauncher3","RiotQuadLeg2",16],["WarlordMortar3","SiegeLeg2",5],["CataclysmMortar","SiegeArchSpiderLeg3",1],["CataclysmLauncher","SiegeSpiderLeg2",2],["CataclysmScattergun","SiegeQuadLeg",3],["CataclysmRailgun2","WarlordSkateLeg",14],["CataclysmMortar2","SiegeSpiderLeg3",13]],[["CataclysmLauncher2","StreetArchSpiderLeg",9],["CataclysmScattergun2","SiegeLeg3",11],["CataclysmRailgun3","SiegeQuadLeg2",17],["CataclysmMortar3","StreetArchSpiderLeg2",1],["CataclysmLauncher3","StreetSpiderLeg3",2],["CataclysmScattergun3","WarlordLeg",11],["ColossusRailgun","SiegeQuadLeg3",17],["ColossusMortar","WarlordArchSpiderLeg",1],["ColossusLauncher","WarlordSpiderLeg",2]],[["ColossusScattergun","WarlordLeg2",11],["ColossusMortar2","WarlordQuadLeg2",8],["ColossusRailgun2","WarlordArchSpiderLeg2",6],["ColossusLauncher2","WarlordSpiderLeg2",2],["ColossusScattergun2","WarlordLeg3",11],["ColossusMortar3","WarlordQuadLeg3",8],["ColossusLauncher3","WarlordArchSpiderLeg3",9],["ColossusRailgun3","WarlordSpiderLeg3",10]],[["ExtinctionDrone","",20],["ExtinctionFist","",21],["ForbiddenBlink2","",22],["ForbiddenEmp2","",23],["ForbiddenRamPlate2","",24],["ForbiddenShield2","",25],["ForbiddenThruster2","",26],["ForbiddenWheel2","",27],["GodFist","",28]],[["GodShield","",29],["MilitaryEmp","",30],["RiotEmp","",31],["RiotShield","",32],["SalvageRepairBeam","",33],["SalvageSeeker","",34],["SiegeEmp","",35],["StreetEmp","",36]],[["CataclysmRailgun2","CataclysmLeg",4],["CataclysmScattergun","CataclysmQuadLeg",3],["CataclysmLauncher","CataclysmSpiderLeg",2],["CataclysmMortar","CataclysmArchSpiderLeg",1]]],"shapes":[[["JunkFrame",-1,-1,0,1,0],["JunkFrame",-1,0,-2,5,0],["JunkFrame",-1,-1,1,6,0],["JunkFrame",-1,1,0,1,0],["L",1,-2,-3,4,0],["L",-2,-2,-3,3,0],["L",1,-2,2,4,0],["L",-2,-2,2,3,0],["G",1,3,-1,4,0],["G",-2,2,-1,3,0],["G",-1,3,0,1,0]],[["JunkFrame",-1,-1,0,1,0],["JunkFrame",-1,0,-2,5,0],["JunkFrame",-1,-1,1,6,0],["JunkFrame",-1,1,0,1,0],["L",1,-2,-3,4,0],["L",-2,-2,-3,3,0],["L",1,-2,2,4,0],["L",-2,-2,2,3,0],["G",1,2,0,4,0],["G",-2,2,0,3,2],["G",-1,3,0,1,0]],[["JunkFrame",-1,-1,0,1,0],["L",1,-1,0,4,0],["L",-2,-1,-1,3,0],["JunkFrame",-1,1,0,1,0],["JunkFrame",-1,0,-2,5,0],["JunkFrame",-1,-1,1,6,0],["JunkFrame",-1,1,1,6,0],["JunkCube",1,1,1,4,0],["JunkCube",-2,1,1,3,0],["JunkCube",1,2,1,1,0],["JunkCube",-2,2,1,1,0],["JunkCube",1,3,1,1,0],["JunkCube",-2,3,1,1,0],["G",2,3,1,4,0],["G",-3,3,1,3,2],["G",-2,4,1,1,0]],[["JunkFrame",-1,-1,0,1,0],["JunkFrame",1,0,0,4,0],["JunkFrame",-2,-1,0,3,0],["JunkFrame",-1,1,0,1,0],["JunkFrame",-1,0,-2,5,0],["JunkFrame",-1,-1,1,6,0],["L",2,-2,0,2,0],["L",-3,-2,0,2,0],["G",1,2,1,4,0],["G",-2,2,1,3,2],["G",-1,3,1,1,0]],[["JunkFrame",-1,-1,0,1,0],["JunkFrame",1,0,0,4,0],["JunkFrame",-2,-1,0,3,0],["JunkFrame",-1,1,0,1,0],["JunkFrame",-1,0,-2,5,0],["JunkFrame",-1,-1,1,6,0],["L",2,-2,0,2,0],["L",-3,-2,0,2,0],["G",1,3,-1,4,0],["G",-2,2,-1,3,0],["G",-1,3,0,1,0]],[["JunkFrame",-1,-1,0,1,0],["JunkFrame",-1,0,-2,5,0],["JunkFrame",-1,-1,1,6,0],["JunkFrame",-1,1,0,1,0],["L",1,-2,-3,4,0],["L",-2,-2,-3,3,0],["L",1,-2,2,4,0],["L",-2,-2,2,3,0],["G",1,2,1,4,0],["G",-2,2,1,3,2],["G",-1,3,1,1,0]],[["JunkFrame",-1,-1,0,1,0],["JunkFrame",1,0,0,4,0],["JunkFrame",-2,-1,0,3,0],["JunkFrame",-1,1,0,1,0],["JunkFrame",-1,0,-2,5,0],["JunkFrame",-1,-1,1,6,0],["L",2,-2,0,2,0],["L",-3,-2,0,2,0],["G",1,2,-1,4,0],["G",-2,2,-1,3,2],["G",-1,3,0,1,0]],[["JunkFrame",-1,-1,0,1,0],["L",1,-1,0,4,0],["L",-2,-1,-1,3,0],["JunkFrame",-1,1,0,1,0],["JunkFrame",-1,0,-2,5,0],["JunkFrame",-1,-1,1,6,0],["JunkFrame",-1,1,1,6,0],["JunkCube",1,1,1,4,0],["JunkCube",-2,1,1,3,0],["JunkCube",1,2,1,1,0],["JunkCube",-2,2,1,1,0],["JunkCube",1,3,1,1,0],["JunkCube",-2,3,1,1,0],["G",2,4,1,4,0],["G",-3,3,1,3,0],["G",-1,3,0,1,0]],[["JunkFrame",-1,-1,0,1,0],["JunkFrame",-1,0,-2,5,0],["JunkFrame",-1,-1,1,6,0],["JunkFrame",-1,1,0,1,0],["L",1,-2,-3,4,0],["L",-2,-2,-3,3,0],["L",1,-2,2,4,0],["L",-2,-2,2,3,0],["G",1,2,0,4,0],["G",-2,2,0,3,2],["G",-1,3,0,1,0]],[["JunkFrame",-1,-1,0,1,0],["JunkFrame",-1,0,-2,5,0],["JunkFrame",-1,-1,1,6,0],["JunkFrame",-1,1,0,1,0],["L",1,-2,-3,4,0],["L",-2,-2,-3,3,0],["L",1,-2,2,4,0],["L",-2,-2,2,3,0],["G",1,2,1,4,0],["G",-2,2,1,3,2],["G",-1,3,1,1,0]],[["JunkFrame",-1,-1,0,1,0],["JunkFrame",1,0,0,4,0],["JunkFrame",-2,-1,0,3,0],["JunkFrame",-1,1,0,1,0],["JunkFrame",-1,0,-2,5,0],["JunkFrame",-1,-1,1,6,0],["L",2,-2,0,2,0],["L",-3,-2,0,2,0],["G",1,2,-1,4,0],["G",-2,2,-1,3,2],["G",-1,3,0,1,0]],[["JunkFrame",-1,-1,0,1,0],["JunkFrame",1,0,0,4,0],["JunkFrame",-2,-1,0,3,0],["JunkFrame",-1,1,0,1,0],["JunkFrame",-1,0,-2,5,0],["L",2,-2,0,2,0],["L",-3,-2,0,2,0],["G",1,3,-1,4,0],["G",-2,2,-1,3,0],["G",-1,3,0,1,0]],[["JunkFrame",-1,-1,0,1,0],["JunkFrame",-1,0,-2,5,0],["JunkFrame",-1,-1,1,6,0],["JunkFrame",-1,1,0,1,0],["L",1,-2,-3,4,0],["L",-2,-2,-3,3,0],["L",1,-2,2,4,0],["L",-2,-2,2,3,0],["G",1,3,-1,4,0],["G",-2,2,-1,3,0],["G",-1,3,0,1,0]],[["JunkFrame",-1,-1,0,1,0],["JunkFrame",1,0,0,4,0],["JunkFrame",-2,-1,0,3,0],["JunkFrame",-1,1,0,1,0],["JunkFrame",-1,0,-2,5,0],["JunkFrame",-1,-1,1,6,0],["L",2,-2,0,2,0],["L",-3,-2,0,2,0],["G",1,2,1,4,0],["G",-2,2,1,3,2],["G",-1,3,1,1,0]],[["JunkFrame",-1,-1,0,1,0],["JunkFrame",-1,0,-2,5,0],["JunkFrame",-1,-1,1,6,0],["JunkFrame",-1,1,0,1,0],["L",1,-2,-3,4,0],["L",-2,-2,-3,3,0],["L",1,-2,2,4,0],["L",-2,-2,2,3,0],["G",1,2,-1,4,0],["G",-2,2,-1,3,2],["G",-1,3,0,1,0]],[["JunkFrame",-1,-1,0,1,0],["L",1,-1,0,4,0],["L",-2,-1,-1,3,0],["JunkFrame",-1,1,0,1,0],["JunkFrame",-1,0,-2,5,0],["JunkFrame",-1,-1,1,6,0],["JunkFrame",-1,1,1,6,0],["JunkCube",1,1,1,4,0],["JunkCube",-2,1,1,3,0],["JunkCube",1,2,1,1,0],["JunkCube",-2,2,1,1,0],["JunkCube",1,3,1,1,0],["JunkCube",-2,3,1,1,0],["G",2,3,1,4,0],["G",-3,3,1,3,2],["G",-2,4,1,1,0]],[["JunkFrame",-1,-1,0,1,0],["L",1,-1,0,4,0],["L",-2,-1,-1,3,0],["JunkFrame",-1,1,0,1,0],["JunkFrame",-1,0,-2,5,0],["JunkFrame",-1,-1,1,6,0],["JunkFrame",-1,1,1,6,0],["JunkCube",1,1,1,4,0],["JunkCube",-2,1,1,3,0],["JunkCube",1,2,1,1,0],["JunkCube",-2,2,1,1,0],["JunkCube",1,3,1,1,0],["JunkCube",-2,3,1,1,0],["G",2,3,1,4,0],["G",-3,3,1,3,2],["G",-2,4,1,1,0]],[["JunkFrame",-1,-1,0,1,0],["JunkFrame",-1,0,-2,5,0],["JunkFrame",-1,-1,1,6,0],["JunkFrame",-1,1,0,1,0],["L",1,-2,-3,4,0],["L",-2,-2,-3,3,0],["L",1,-2,2,4,0],["L",-2,-2,2,3,0],["G",1,2,-1,4,0],["G",-2,2,-1,3,2],["G",-1,3,0,1,0]],[["JunkFrame",-1,-1,0,1,0],["JunkFrame",1,0,0,4,0],["JunkFrame",-2,-1,0,3,0],["JunkFrame",-1,1,0,1,0],["JunkFrame",-1,0,-2,5,0],["JunkFrame",-1,-1,1,6,0],["L",2,-2,0,2,0],["L",-3,-2,0,2,0],["G",1,2,0,4,0],["G",-2,2,0,3,2],["G",-1,3,0,1,0]],[["JunkFrame",-1,-1,0,1,0],["JunkFrame",1,0,0,4,0],["JunkFrame",-2,-1,0,3,0],["JunkFrame",-1,1,0,1,0],["JunkFrame",-1,0,-2,5,0],["JunkFrame",-1,-1,1,6,0],["JunkLeg",2,-2,0,2,0],["JunkMachineGun",3,-1,0,4,0],["JunkLeg",-3,-2,0,2,0],["JunkMachineGun",-4,-1,0,3,2],["G",-1,3,-1,1,0]],[["JunkFrame",-1,-1,0,1,0],["JunkFrame",1,0,0,4,0],["JunkFrame",-2,-1,0,3,0],["JunkFrame",-1,1,0,1,0],["JunkFrame",-1,-1,1,6,0],["JunkLeg",2,-2,0,2,0],["JunkLeg",-3,-2,0,2,0],["JunkCannon",1,2,1,4,0],["JunkMachineGun",-2,2,0,3,2],["G",3,0,0,4,0],["G",-4,0,0,3,0]],[["JunkFrame",-1,-1,0,1,0],["JunkFrame",1,0,0,4,0],["JunkFrame",-2,-1,0,3,0],["JunkFrame",-1,1,0,1,0],["JunkFrame",-1,0,-2,5,0],["JunkFrame",-1,-1,1,6,0],["JunkLeg",2,-2,0,2,0],["JunkMachineGun",3,-1,0,4,0],["JunkLeg",-3,-2,0,2,0],["JunkMachineGun",-4,-1,0,3,2],["G",-1,3,-1,1,0]],[["JunkFrame",-1,-1,0,1,0],["JunkFrame",1,0,0,4,0],["JunkFrame",-2,-1,0,3,0],["JunkFrame",-1,1,0,1,0],["JunkFrame",-1,0,-2,5,0],["JunkFrame",-1,-1,1,6,0],["JunkLeg",2,-2,0,2,0],["JunkMachineGun",3,-1,0,4,0],["JunkLeg",-3,-2,0,2,0],["JunkMachineGun",-4,-1,0,3,2],["G",-1,3,-1,1,0]],[["JunkFrame",-1,-1,0,1,0],["JunkFrame",-1,0,-2,5,0],["JunkFrame",-1,-1,1,6,0],["LightJunkFrame",-1,1,0,1,0],["JunkFrame",1,0,-2,4,0],["JunkFrame",-2,-1,-2,3,0],["G",-1,-1,-4,5,0],["JunkFrame",1,0,2,4,0],["JunkFrame",-2,-1,2,3,0],["JunkBlade",0,2,-2,5,0],["JunkWheel",2,-2,-2,2,0],["JunkWheel",-3,-2,-2,2,0],["JunkWheel",2,-2,2,2,0],["JunkWheel",-3,-2,2,2,0]],[["JunkFrame",-1,-1,0,1,0],["JunkFrame",1,0,0,4,0],["JunkFrame",-2,-1,0,3,0],["JunkFrame",-1,1,0,1,0],["JunkFrame",-1,0,-2,5,0],["JunkFrame",-1,-1,1,6,0],["JunkLeg",2,-2,0,2,0],["JunkMachineGun",3,-1,0,4,0],["JunkLeg",-3,-2,0,2,0],["JunkMachineGun",-4,-1,0,3,2],["G",-1,3,-1,1,0]],[["JunkFrame",-1,-1,0,1,0],["JunkFrame",1,0,0,4,0],["JunkFrame",-2,-1,0,3,0],["JunkFrame",-1,0,-2,5,0],["JunkFrame",-1,-1,1,6,0],["JunkLeg",2,-2,0,2,0],["JunkMachineGun",3,-1,0,4,0],["JunkLeg",-3,-2,0,2,0],["JunkMachineGun",-4,-1,0,3,2],["G",0,-2,-2,2,0],["G",-1,-2,-2,2,0],["G",0,-2,2,2,0],["G",-1,-2,2,2,0]],[["JunkFrame",-1,-1,0,1,0],["JunkFrame",-1,0,-2,5,0],["JunkFrame",-1,-1,1,6,0],["JunkScattergun",1,0,0,4,0],["JunkScattergun",-2,-1,0,3,2],["JunkFrame",1,0,-2,4,0],["JunkFrame",-2,-1,-2,3,0],["JunkFrame",1,0,2,4,0],["JunkFrame",-2,-1,2,3,0],["G",2,-2,-2,2,0],["G",-3,-2,-2,2,0],["G",2,-2,2,2,0],["G",-3,-2,2,2,0]],[["JunkFrame",-1,-1,0,1,0],["JunkFrame",1,0,0,4,0],["JunkFrame",-2,-1,0,3,0],["JunkFrame",-1,1,0,1,0],["JunkFrame",-1,-1,1,6,0],["JunkLeg",2,-2,0,2,0],["JunkLeg",-3,-2,0,2,0],["JunkCannon",1,2,1,4,0],["JunkMachineGun",-2,2,0,3,2],["G",3,0,0,4,0],["G",-4,0,0,3,0]],[["JunkFrame",-1,-1,0,1,0],["JunkFrame",1,0,0,4,0],["JunkFrame",-2,-1,0,3,0],["JunkFrame",-1,1,0,1,0],["JunkFrame",-1,0,-2,5,0],["JunkFrame",-1,-1,1,6,0],["JunkLeg",2,-2,0,2,0],["JunkMachineGun",3,-1,0,4,0],["JunkLeg",-3,-2,0,2,0],["JunkMachineGun",-4,-1,0,3,2],["G",-1,3,-1,1,0]],[["JunkFrame",-1,-1,0,1,0],["JunkFrame",1,0,0,4,0],["JunkFrame",-2,-1,0,3,0],["JunkFrame",-1,1,0,1,0],["JunkFrame",-1,0,-2,5,0],["JunkFrame",-1,-1,1,6,0],["JunkLeg",2,-2,0,2,0],["JunkMachineGun",3,-1,0,4,0],["JunkLeg",-3,-2,0,2,0],["JunkMachineGun",-4,-1,0,3,2],["G",-1,3,-1,1,0]],[["JunkFrame",-1,-1,0,1,0],["JunkFrame",1,0,0,4,0],["JunkFrame",-2,-1,0,3,0],["JunkFrame",-1,1,0,1,0],["JunkFrame",-1,0,-2,5,0],["JunkFrame",-1,-1,1,6,0],["JunkLeg",2,-2,0,2,0],["JunkMachineGun",3,-1,0,4,0],["JunkLeg",-3,-2,0,2,0],["JunkMachineGun",-4,-1,0,3,2],["G",-1,3,-1,1,0]],[["JunkFrame",-1,-1,0,1,0],["JunkFrame",1,0,0,4,0],["JunkFrame",-2,-1,0,3,0],["JunkFrame",-1,1,0,1,0],["JunkFrame",-1,0,-2,5,0],["JunkFrame",-1,-1,1,6,0],["JunkLeg",2,-2,0,2,0],["JunkMachineGun",3,-1,0,4,0],["JunkLeg",-3,-2,0,2,0],["JunkMachineGun",-4,-1,0,3,2],["G",-1,3,-1,1,0]],[["JunkFrame",-1,-1,0,1,0],["JunkFrame",1,0,0,4,0],["JunkFrame",-2,-1,0,3,0],["JunkFrame",-1,1,0,1,0],["JunkFrame",-1,0,-2,5,0],["JunkFrame",-1,-1,1,6,0],["JunkLeg",2,-2,0,2,0],["JunkMachineGun",3,-1,0,4,0],["JunkLeg",-3,-2,0,2,0],["JunkMachineGun",-4,-1,0,3,2],["G",-1,3,0,1,0]],[["JunkFrame",-1,-1,0,1,0],["JunkFrame",-1,0,-2,5,0],["JunkFrame",-1,-1,1,6,0],["G",1,0,0,4,0],["G",-2,-1,0,3,2],["JunkHoverStabilizer",0,1,0,1,0],["JunkFrame",1,0,-2,4,0],["JunkFrame",-2,-1,-2,3,0],["JunkFrame",1,0,2,4,0],["JunkFrame",-2,-1,2,3,0],["JunkHoverPad",1,-2,-2,2,0],["JunkHoverPad",-3,-2,-2,2,0],["JunkHoverPad",1,-2,2,2,0],["JunkHoverPad",-3,-2,2,2,0]],[["JunkFrame",-1,-1,0,1,0],["JunkFrame",1,0,0,4,0],["JunkFrame",-2,-1,0,3,0],["JunkFrame",-1,1,0,1,0],["JunkFrame",-1,0,-2,5,0],["JunkFrame",-1,-1,1,6,0],["JunkLeg",2,-2,0,2,0],["JunkMachineGun",3,-1,0,4,0],["JunkLeg",-3,-2,0,2,0],["JunkMachineGun",-4,-1,0,3,2],["G",-1,3,-1,1,0]],[["JunkFrame",-1,-1,0,1,0],["JunkFrame",1,0,0,4,0],["JunkFrame",-2,-1,0,3,0],["JunkFrame",-1,1,0,1,0],["JunkFrame",-1,0,-2,5,0],["JunkFrame",-1,-1,1,6,0],["JunkLeg",2,-2,0,2,0],["JunkMachineGun",3,-1,0,4,0],["JunkLeg",-3,-2,0,2,0],["JunkMachineGun",-4,-1,0,3,2],["G",-1,3,-1,1,0]]]}]==])
local PAGES = {}
-- A shape has [id, x, y, z, face, turn] for each part, with G for the gun and L for the leg.
local function unpackBuild(shape, gun, leg)
	local build = {}
	for index, part in shape do
		local id = if part[1] == "G" then gun elseif part[1] == "L" then leg else part[1]
		build[index] = {
			id = id, cell = { x = part[2], y = part[3], z = part[4] }, face = part[5], turn = if part[6] > 0 then part[6] else nil,
			paint = if #part[1] > 1 then { 3, 2, 5 } else nil, grid = if index == 1 then 10 else nil,
		}
	end
	return build
end
for number, list in DATA.pages do
	PAGES[number] = {}
	for n, item in list do
		PAGES[number][n] = { gun = item[1], leg = item[2], build = unpackBuild(DATA.shapes[item[3]], item[1], item[2]) }
	end
end

local results = Instance.new("RemoteEvent")
results.Name = "WeakPlay"
results.Parent = ReplicatedStorage
local BuildRules = require(Shared.BuildRules)
local Energy = require(Shared.Energy)
local MechDrive = require(Shared.MechDrive)
local MechLayout = require(Shared.MechLayout)
local Parts = require(Shared.Parts)
local MechAssembly = require(Server:WaitForChild("MechAssembly"))
local Abilities = require(Server.Abilities)
local Fire = require(Server.Remotes.Fire)
local Weapons = require(Server.Weapons)
-- The game's own test mode makes this folder and the remotes. The devices animate every mech in it.
local folder = workspace:WaitForChild("Mechs", 120)
assert(folder, "PLAY STOP: no Workspace.Mechs. Was MechTest = 0 set in Edit before Play?")
assert(ReplicatedStorage:WaitForChild("Shots", 30), "PLAY STOP: the game's Fire remote never started")

-- The test field, high above the map, so nothing is in the way: two rows, each with flat ground and then a slope of 15 degrees down.
local MIDDLE = Vector3.new(0, 3000, 0)
local FLAT, SLOPE, DROP, WIDE = 150, 150, 40, 1100
local ROW = FLAT + SLOPE
local field = Instance.new("Folder")
field.Name, field.Parent = "WeakField", workspace
local function slab(from: Vector3, to: Vector3)
	local along = to - from
	local part = Instance.new("Part")
	part.Anchored, part.Size = true, Vector3.new(WIDE, 40, along.Magnitude + 1)
	part.Material, part.Color = Enum.Material.Slate, Color3.fromRGB(104, 96, 84)
	part.TopSurface, part.BottomSurface = Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth
	part.CFrame = CFrame.lookAt((from + to) / 2, to) * CFrame.new(0, -20, 0)
	part.Parent = field
end
-- Forward is -Z. The back row stands higher, so a camera in front sees both.
slab(MIDDLE + Vector3.new(0, DROP, ROW + 200), MIDDLE + Vector3.new(0, DROP, ROW - FLAT))
slab(MIDDLE + Vector3.new(0, DROP, ROW - FLAT), MIDDLE + Vector3.new(0, 0, 0))
slab(MIDDLE, MIDDLE + Vector3.new(0, 0, -FLAT))
slab(MIDDLE + Vector3.new(0, 0, -FLAT), MIDDLE + Vector3.new(0, -DROP, -ROW))
slab(MIDDLE + Vector3.new(0, -DROP, -ROW), MIDDLE + Vector3.new(0, -DROP, -ROW - 400))
local center = Instance.new("Part")
center.Name, center.Anchored, center.Transparency = "Center", true, 1
center.CanCollide, center.CanQuery, center.CanTouch = false, false, false
center.Position, center.Parent = MIDDLE + Vector3.new(0, 60, -60), field

type Tester = {
	-- A mech for one of the other parts has no leg to measure, so `leg` is empty.
	mech: Model, gun: string, leg: string, home: Vector3, slope: Vector3, facing: Vector3, wish: Vector3,
	shots: { [string]: number }, walked: number, tilt: number, last: Vector3, docked: boolean,
}
local testers: { Tester } = {}
local sides: { [BasePart]: string } = {}
local page, startedAt, sinceFire = 0, 0, 0
local measured: { [string]: any } = {}
results.OnServerEvent:Connect(function(_, from, values)
	if from == page then
		measured = values
	end
end)

-- One round: down onto the slope, stand and fire, turn once around, stand, walk back up, turn to the front, fire with a moving aim.
local ROUND = 36
local function phaseOf(clock: number): string
	local t = clock % ROUND
	return if t < 7 then "down" elseif t < 12 then "fireSlope" elseif t < 18 then "turn" elseif t < 21 then "stand"
		elseif t < 28 then "back" elseif t < 30 then "front" else "sweep"
end

local AHEAD = Vector3.new(0, 0, -1)
local function drive(one: Tester, phase: string, clock: number, seconds: number)
	local root = one.mech.PrimaryPart
	if not root or one.docked then
		return
	end
	local goal = if phase == "down" or phase == "fireSlope" or phase == "turn" or phase == "stand" then one.slope else one.home
	local away = (goal - root.Position) * Vector3.new(1, 0, 1)
	one.wish, one.facing = Vector3.zero, AHEAD
	if phase == "turn" then
		local angle = ((clock % ROUND) - 12) / 6 * 2 * math.pi
		one.facing = Vector3.new(-math.sin(angle), 0, -math.cos(angle))
	elseif (phase == "down" or phase == "back") and away.Magnitude > 4 then
		one.wish = away.Unit * math.clamp(away.Magnitude / 30, 0.2, 1)
		one.facing = away.Unit
	end
	-- The thrusters fire on the way back up. On a mech with a player, the player's own device says so.
	one.mech:SetAttribute("Thrusting", if Parts.list[one.gun].thrust and phase == "back" then true else nil)
	MechDrive.step(one.mech, one.wish, seconds, false, one.facing)
	local moved = (root.Position - one.last) * Vector3.new(1, 0, 1)
	one.last = root.Position
	one.walked += moved.Magnitude
	one.tilt = math.max(one.tilt, math.deg(math.acos(math.clamp(root.CFrame.UpVector.Y, -1, 1))))
end

local function fire(one: Tester, phase: string, clock: number)
	local root = one.mech.PrimaryPart
	if not root or one.docked then
		return
	end
	if phase ~= "fireSlope" and phase ~= "sweep" then
		Weapons.release(one.mech)
		return
	end
	local t = clock % ROUND
	local aside = if phase == "sweep" then math.sin((t - 30) / 6 * 2 * math.pi) * math.rad(20) else 0
	local target = root.Position + Vector3.new(math.sin(aside) * 420, 0, -math.cos(aside) * 420)
	-- The weapon energy would run out, which isn't what this tests.
	Energy.refill(one.mech)
	local shots = Weapons.fire(one.mech, target, math.floor(clock / ROUND) * 2 + (if phase == "sweep" then 2 else 1))
	-- A gun with pellets makes one entry for each pellet.
	local fired: { [BasePart]: boolean } = {}
	for _, shot in shots do
		if shot.gun and not fired[shot.gun] then
			fired[shot.gun] = true
			local side = sides[shot.gun]
			if side then
				one.shots[side] += 1
			end
		end
	end
	Fire.show(shots)
end

local function report(final: boolean)
	print(`PLAY page {page} after {math.floor(os.clock() - startedAt)} s{if final then "" else " (so far)"}`)
	for n, one in testers do
		local seen = measured[tostring(n)] or {}
		local isOther = one.leg == ""
		for _, side in if isOther then { "top" } else { "left", "right", "top" } do
			local gun = seen[side] or {}
			local fires = Parts.list[one.gun].gun ~= nil
			local bad = not one.docked and fires and (one.shots[side] == 0 or (gun.muzzle and math.abs(gun.muzzle) > 6))
			bad = bad or not gun.model or string.sub(gun.model, 1, #one.gun) ~= one.gun
			print(`PLAY {one.gun} {side} model={gun.model or "NONE"}`
				.. (if one.docked then " in dock" else ` shots={one.shots[side]}`)
				.. (if gun.muzzle then string.format(" muzzle=%.1f", gun.muzzle) else "")
				.. ` mech={n}{if bad then " LOOK" else ""}`)
		end
		if isOther then
			print(string.format("PLAY   its mech walks=%.0f tilt=%.0f uses=%s", one.walked, one.tilt, tostring(one.mech:GetAttribute("AbilityUses"))))
			continue
		end
		local bad = (seen.foot and seen.foot > 4) or (not one.docked and one.walked < 100) or string.sub(seen.leg or "", 1, #one.leg) ~= one.leg
		print(`PLAY {one.leg} model={seen.leg or "NONE"}`
			.. (if one.docked then " in dock" else string.format(" walks=%.0f tilt=%.0f", one.walked, one.tilt))
			.. (if seen.foot then string.format(" foot=%.1f", seen.foot) else "")
			.. ` mech={n}{if bad then " LOOK" else ""}`)
	end
end

local function clear()
	for _, one in testers do
		MechDrive.forget(one.mech)
		one.mech:Destroy()
	end
	table.clear(testers)
	table.clear(sides)
	measured = {}
end

local function put(item: any, n: number, ground: CFrame, docked: boolean)
	-- Read and checked the same way as a build from a player's device.
	local build = assert(BuildRules.read(item.build), `PLAY STOP: can't read the build of {item.gun} on {item.leg}`)
	local plenty: { [string]: number } = {}
	for id in Parts.list do
		plenty[id] = 100
	end
	local problems = BuildRules.problems(build, plenty)
	table.move(MechLayout.problems(build), 1, 9, #problems + 1, problems)
	if #problems > 0 then
		warn(`PLAY WRONG BUILD {item.gun} {item.leg}: {table.concat(problems, "; ")}`)
	end
	local mech = MechAssembly.create(build, ground)
	mech.Name = `Weak{n}`
	mech:SetAttribute("WeakNumber", n)
	mech:SetAttribute("Armed", not docked)
	mech:SetAttribute("WeakOther", item.leg == "" or nil)
	local root = mech.PrimaryPart :: BasePart
	-- It never goes into MechHealth, so no shot can hurt it and nothing breaks off.
	root.Anchored = docked
	mech.Parent = folder
	if not docked then
		root:SetNetworkOwner(nil)
	end
	-- The last three parts of every build are the guns: right, left, top.
	local names: { [number]: string } = { [#build - 2] = "right", [#build - 1] = "left", [#build] = "top" }
	if item.leg == "" then
		names = {}
		for index, placed in build do
			names[index] = if placed.id == item.gun then "top" else nil :: any
		end
		if Parts.list[item.gun].shield then
			mech:SetAttribute("Shield", 100)
			mech:SetAttribute("ShieldFull", 100)
		end
	end
	for _, block in mech:GetChildren() do
		local side = block:IsA("BasePart") and names[block:GetAttribute("Index") :: any]
		if side then
			sides[block :: BasePart] = side
			block:SetAttribute("WeakSide", side)
		end
	end
	testers[n] = {
		mech = mech, gun = item.gun, leg = item.leg, home = root.Position, docked = docked,
		slope = root.Position + Vector3.new(0, 0, -150), facing = AHEAD, wish = Vector3.zero,
		shots = { left = 0, right = 0, top = 0 }, walked = 0, tilt = 0, last = root.Position,
	}
end

-- The floor of four docks, as src/server/Docks.luau finds it.
local function docks(): { CFrame }
	local yard = workspace:FindFirstChild("SoloYard")
	local ring = yard and yard:FindFirstChild("HangarRing")
	local all = ring and ring:FindFirstChild("Docks")
	local grounds = {}
	for _, dock in if all then all:GetChildren() else {} do
		local spot = dock:FindFirstChild("MechSpot")
		if spot and spot:IsA("BasePart") and #grounds < 4 then
			table.insert(grounds, spot.CFrame * CFrame.new(0, spot.Size.Y / 2, 0))
		end
	end
	return grounds
end

local function open(number: number)
	if page > 0 then
		report(true)
	end
	clear()
	page = 0
	local items = PAGES[number]
	if not items then
		print(`PLAY there is no page {number}`)
		return
	end
	local isDocks = number == #PAGES
	local grounds = if isDocks then docks() else {}
	if isDocks and #grounds < 4 then
		warn("PLAY WRONG: found no four docks in SoloYard.HangarRing.Docks. Do the dock by hand, see JOB.md")
	end
	local front = math.ceil(#items / 2)
	for n, item in items do
		local ground = grounds[n]
		if not isDocks then
			local isFront = n <= front
			local place = if isFront then n - (front + 1) / 2 else n - front - (#items - front + 1) / 2
			-- The back row stands in the gaps of the front row.
			local shift = if not isFront and (#items - front) == front then 0.5 else 0
			local z = if isFront then -FLAT / 2 else ROW - FLAT / 2
			ground = CFrame.new(MIDDLE + Vector3.new((place + shift) * 190, if isFront then 0 else DROP, z))
		end
		if ground then
			local ok, problem = pcall(put, item, n, ground, isDocks)
			if not ok then
				warn(`PLAY WRONG {item.gun} {item.leg}: {problem}`)
			end
		end
	end
	page, startedAt = number, os.clock()
	workspace:SetAttribute("WeakShown", number)
	local names = {}
	for n, one in testers do
		names[n] = `{n}={one.gun}+{one.leg}`
	end
	print(`PLAY page {number} of {#PAGES} is up: {table.concat(names, " ")}`)
end

RunService.PreSimulation:Connect(function(seconds)
	if page == 0 then
		return
	end
	local clock = os.clock() - startedAt
	local phase = phaseOf(clock)
	if phase ~= workspace:GetAttribute("WeakPhase") then
		for _, one in testers do
			-- The ability goes off when the mech stands on the slope, and a shield breaks while it turns and is back when it stands.
			if phase == "fireSlope" and Parts.list[one.gun].ability then
				Abilities.use(one.mech)
			end
			if Parts.list[one.gun].shield and (phase == "turn" or phase == "stand") then
				one.mech:SetAttribute("Shield", if phase == "turn" then 0 else 100)
			end
		end
	end
	workspace:SetAttribute("WeakPhase", phase)
	sinceFire += seconds
	local fires = sinceFire >= 0.1
	if fires then
		sinceFire = 0
	end
	for _, one in testers do
		drive(one, phase, clock, seconds)
		if fires then
			fire(one, phase, clock)
		end
	end
end)

-- The map around a device only loads near its focus, and the test field is far from the pilot.
task.spawn(function()
	while true do
		local cam = workspace:GetAttribute("WeakCam")
		local one = testers[if typeof(cam) == "number" and cam > 0 then cam else 1]
		local focus = if one and one.docked then one.mech.PrimaryPart else center
		for _, player in Players:GetPlayers() do
			if cam ~= -1 and player.ReplicationFocus ~= focus then
				player.ReplicationFocus = focus
			end
		end
		task.wait(0.5)
	end
end)

Lighting.ClockTime = 14
if #Players:GetPlayers() == 0 then
	Players.PlayerAdded:Wait()
end
-- The game puts the pilot's own mech into the arena first.
task.wait(8)
if typeof(workspace:GetAttribute("WeakCam")) ~= "number" then
	workspace:SetAttribute("WeakCam", 0)
end
if typeof(workspace:GetAttribute("WeakPage")) ~= "number" then
	workspace:SetAttribute("WeakPage", 1)
end
local function changed()
	open(workspace:GetAttribute("WeakPage"))
end
workspace:GetAttributeChangedSignal("WeakPage"):Connect(changed)
changed()
while true do
	task.wait(1)
	-- After one whole round, so nobody has to change the page to get the lines.
	if page > 0 and not workspace:GetAttribute(`WeakDone{page}`) and os.clock() - startedAt > (if page == #PAGES then 12 else ROUND + 1) then
		workspace:SetAttribute(`WeakDone{page}`, true)
		report(false)
		print(`PLAY page {page} is measured`)
	end
end
]===])
add("LocalScript", game:GetService("StarterPlayer").StarterPlayerScripts, [===[-- PLAY TEST, only for StarterPlayer.StarterPlayerScripts of the LOCAL copy, as a LocalScript. Goes with server.luau.
-- The game turns the guns and moves the legs on each device, so where a shot starts and where a foot stands is measured here.
-- It also sets the camera from the Workspace attribute WeakCam, see server.luau.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local Barrel = require(Shared:WaitForChild("Barrel"))
local Parts = require(Shared:WaitForChild("Parts"))
local results = ReplicatedStorage:WaitForChild("WeakPlay", 120)
local mechs = workspace:WaitForChild("Mechs", 120)
if not results or not mechs then
	warn("PLAY STOP: the server part of the play test isn't running")
	return
end
local params = RaycastParams.new()
params.FilterType = Enum.RaycastFilterType.Exclude
params.FilterDescendantsInstances = { mechs }
params.CollisionGroup = "Mechs"
params.RespectCanCollide = true

local values: { [string]: any } = {}
local shownPage, phaseSince, phase = 0, 0, ""
local function of(n: number): any
	local key = tostring(n)
	values[key] = values[key] or {}
	return values[key]
end
-- How far a box reaches from its middle along a direction in the world.
local function reach(item: BasePart, way: Vector3): number
	local at = item.CFrame:VectorToObjectSpace(way)
	return (math.abs(at.X) * item.Size.X + math.abs(at.Y) * item.Size.Y + math.abs(at.Z) * item.Size.Z) / 2
end

-- How far the front of the barrel is ahead of where the shot starts, in studs. Below 0, the shot starts in the air in front.
local function muzzle(gun: BasePart, aim: Vector3, from: Vector3): number?
	local skin, joint = gun:FindFirstChild("Skin"), gun:FindFirstChild("SkinJoint")
	if not skin or not joint or not joint:IsA("Weld") or not joint.Part0 then
		return nil
	end
	local part = Parts.list[gun.Name]
	local isLob = part and part.gun and part.gun.lob ~= nil
	local start = if isLob then Barrel.mouth(gun, aim) else Barrel.tip(gun, aim, from, os.clock())
	if not start then
		return nil
	end
	-- Both are compared in the model's own space, because the model may still be turning or kicking back.
	local goal = joint.Part0.CFrame * Barrel.facing(gun, aim)
	local now = joint.Part0.CFrame * joint.C0
	local spot = now * goal:PointToObjectSpace(start)
	local way = if isLob then now:VectorToWorldSpace(Vector3.new(0, math.cos(math.rad(28)), -math.sin(math.rad(28)))) else now.LookVector
	local front = -math.huge
	for _, item in skin:GetDescendants() do
		if item:IsA("MeshPart") then
			front = math.max(front, item.Position:Dot(way) + reach(item, way))
		end
	end
	return if front > -math.huge then front - spot:Dot(way) else nil
end

local shots = ReplicatedStorage:WaitForChild("Shots", 120)
shots.OnClientEvent:Connect(function(list)
	for gun, aim in Barrel.aims(list) do
		local mech, side = gun.Parent, gun:GetAttribute("WeakSide")
		local n = mech and mech:GetAttribute("WeakNumber")
		if n and side then
			for _, shot in list do
				if shot.gun == gun then
					local gap = muzzle(gun, aim, shot.from)
					local entry = of(n)[side]
					if gap and entry and (not entry.muzzle or math.abs(gap) > math.abs(entry.muzzle)) then
						entry.muzzle = gap
					end
					break
				end
			end
		end
	end
end)

local function modelOf(block: Instance): string?
	local skin = block:FindFirstChild("Skin")
	return if skin then tostring(skin:GetAttribute("Model") or "?") else nil
end
-- How far the lowest point of a leg's model is from the ground under it. Boxes around tilted meshes make this a little too big.
local function footGap(block: BasePart): number?
	local skin = block:FindFirstChild("Skin")
	local low, at = math.huge, nil
	for _, item in if skin then skin:GetDescendants() else {} do
		if item:IsA("MeshPart") then
			local bottom = item.Position.Y - reach(item, Vector3.yAxis)
			if bottom < low then
				low, at = bottom, item.Position
			end
		end
	end
	if not at then
		return nil
	end
	local hit = workspace:Raycast(Vector3.new(at.X, low + 25, at.Z), Vector3.new(0, -80, 0), params)
	return if hit then math.abs(low - hit.Position.Y) else nil
end

task.spawn(function()
	while true do
		task.wait(0.25)
		local page = workspace:GetAttribute("WeakShown")
		if page ~= shownPage then
			shownPage = page
			table.clear(values)
			phaseSince = os.clock() + 3
		end
		local now = workspace:GetAttribute("WeakPhase")
		if now ~= phase then
			phase, phaseSince = now, math.max(phaseSince, os.clock())
		end
		for _, mech in mechs:GetChildren() do
			local n, root = mech:GetAttribute("WeakNumber"), mech.PrimaryPart
			if not n or not root then
				continue
			end
			-- Every foot is down once the mech stood still for 1.5 seconds.
			local stands = root.Anchored or phase == "stand" or phase == "fireSlope" or phase == "sweep"
			stands = stands and os.clock() - phaseSince > 1.5 and root.AssemblyLinearVelocity.Magnitude < 1
			for _, block in mech:GetChildren() do
				local side = block:GetAttribute("WeakSide")
				if side then
					local entry = of(n)[side] or {}
					entry.model = modelOf(block) or entry.model
					of(n)[side] = entry
				elseif block:IsA("BasePart") and Parts.list[block.Name] and Parts.list[block.Name].kind == "Movement" then
					of(n).leg = modelOf(block)
					local gap = if stands then footGap(block) else nil
					if gap then
						of(n).foot = math.max(of(n).foot or 0, gap)
					end
				end
			end
		end
		if shownPage then
			results:FireServer(shownPage, values)
		end
	end
end)

-- The camera. The game sets its own first, and this one comes last.
local MIDDLE = Vector3.new(0, 3000, 0)
local hidden: { [ScreenGui]: boolean } = {}
RunService:BindToRenderStep("WeakCam", Enum.RenderPriority.Last.Value + 10, function()
	local cam, camera = workspace:GetAttribute("WeakCam"), workspace.CurrentCamera
	if typeof(cam) ~= "number" or cam < 0 or not camera or not workspace:GetAttribute("WeakShown") then
		for gui, was in hidden do
			gui.Enabled = was
		end
		table.clear(hidden)
		return
	end
	-- The screens would cover the picture.
	for _, gui in Players.LocalPlayer.PlayerGui:GetChildren() do
		if gui:IsA("ScreenGui") and gui.Enabled then
			hidden[gui] = true
			gui.Enabled = false
		end
	end
	local picked = mechs:FindFirstChild(`Weak{if cam > 0 then cam else 1}`)
	local root = picked and picked.PrimaryPart
	-- One of the other parts, seen up close. WeakBack = true looks at it from behind.
	local close: BasePart? = nil
	for _, block in if picked and cam > 0 and picked:GetAttribute("WeakOther") then picked:GetChildren() else {} do
		if block:GetAttribute("WeakSide") then
			close = block :: BasePart
			break
		end
	end
	if close then
		local far = math.max(close.Size.X, close.Size.Y, close.Size.Z) * 1.7 + 14
		local way = if workspace:GetAttribute("WeakBack") then 1 else -1
		camera.CameraType, camera.FieldOfView = Enum.CameraType.Scriptable, 55
		camera.CFrame = CFrame.lookAt(close.Position + Vector3.new(0.5, 0.35, 0.8 * way).Unit * far, close.Position)
		camera.Focus = camera.CFrame * CFrame.new(0, 0, -far)
		return
	end
	camera.CameraType, camera.FieldOfView = Enum.CameraType.Scriptable, 55
	if root and (cam > 0 or root.Anchored) then
		-- In front, a little to its right, at the height of its body. In a dock it is closer, so no wall gets in between.
		local far = if root.Anchored then 120 else 150
		local flat = CFrame.lookAlong(root.Position, root.CFrame.LookVector * Vector3.new(1, 0, 1))
		if not root.Anchored then
			flat = CFrame.new(root.Position)
		end
		camera.CFrame = CFrame.lookAt(flat * Vector3.new(far * 0.55, 35, -far * 0.85), root.Position - Vector3.new(0, 12, 0))
	else
		camera.CFrame = CFrame.lookAt(MIDDLE + Vector3.new(0, 330, -820), MIDDLE + Vector3.new(0, 10, 0))
	end
	camera.Focus = camera.CFrame * CFrame.new(0, 0, -150)
end)
]===])
workspace:SetAttribute("MechTest", 0)
print("PLAY setup is in, start Play now")
