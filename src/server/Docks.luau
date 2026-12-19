--!strict
-- Gives every player a dock where their mech stands, and lets them pilot it from the rig there.
-- A mech is docked whenever nobody is piloting it: leaving the mech sends it back.
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local Collisions = require(script.Parent.Collisions)
local MechAssembly = require(script.Parent.MechAssembly)
local MechHealth = require(script.Parent.MechHealth)
local MoveGuard = require(script.Parent.MoveGuard)
local PlayerData = require(script.Parent.PlayerData)
local Squads = require(script.Parent.Squads)

local Docks = {}

type Dock = { rig: BasePart, spot: BasePart, controls: Instance }
type Bay = {
	dock: Dock,
	pilotPrompt: ProximityPrompt,
	buildPrompt: ProximityPrompt,
	mech: Model?,
	piloting: boolean,
}

local bays: { [Player]: Bay } = {}
-- Docks without a player, and the ones among them that hold a bot's pilot.
local free: { Dock } = {}
local lent: { [Model]: Dock } = {}
local mechs: Folder

local function bodyOf(character: Model?): (BasePart?, Humanoid?)
	local body = character and character:FindFirstChild("HumanoidRootPart")
	local humanoid = character and character:FindFirstChildOfClass("Humanoid")
	if body and body:IsA("BasePart") and humanoid and humanoid.Health > 0 then
		return body, humanoid
	end
	return nil, nil
end

-- Puts a new mech from the player's saved build in their dock.
local function stand(player: Player, bay: Bay)
	if bay.mech then
		bay.mech:Destroy()
		bay.mech = nil
	end
	local save = PlayerData.get(player)
	if not save then
		return
	end
	local build = save.builds[save.selected]
	local ground = bay.dock.spot.CFrame * CFrame.new(0, bay.dock.spot.Size.Y / 2, 0)
	local mech = MechAssembly.create(build, ground)
	mech.Name = tostring(player.UserId)
	mech:SetAttribute("Pilot", player.DisplayName)
	mech:SetAttribute("Squad", Squads.of(player))
	local root = mech.PrimaryPart
	assert(root, "The mech has no root")
	root.Anchored = true
	MechHealth.add(mech, build, function()
		-- The mech's death travels back through the rig.
		local _, humanoid = bodyOf(player.Character)
		if humanoid and bay.mech == mech then
			humanoid.Health = 0
		end
	end)
	Collisions.add(mech)
	mech.Parent = mechs
	bay.mech = mech
end

-- The mech a player is piloting, if it still works.
function Docks.piloted(player: Player): Model?
	local bay = bays[player]
	local mech = bay and bay.mech
	if bay and bay.piloting and mech and mech.Parent and mech.PrimaryPart then
		return mech
	end
	return nil
end

-- Whether the player's mech is in its dock, so it can be changed.
function Docks.isDocked(player: Player): boolean
	local bay = bays[player]
	return bay ~= nil and not bay.piloting
end

-- Whether the player can shop and see alerts: in the hangar or a practice arena, but not in a match.
-- A destroyed pilot is neither docked nor piloting until they wake up in the hangar.
function Docks.isOutOfMatch(player: Player): boolean
	local mech = Docks.piloted(player)
	return Docks.isDocked(player) or (mech ~= nil and mech:GetAttribute("InMatch") ~= true)
end

-- Ends piloting and puts a full-health mech in the dock.
function Docks.dock(player: Player)
	local bay = bays[player]
	if not bay then
		return
	end
	bay.piloting = false
	local body = bodyOf(player.Character)
	if body then
		body.Anchored = false
	end
	player.ReplicationFocus = nil
	bay.pilotPrompt.Enabled = true
	bay.buildPrompt.Enabled = true
	stand(player, bay)
end

-- The rig markers face its cushion, and pilots have their back to it.
local function plugInAt(dock: Dock, body: Model)
	body:PivotTo(dock.rig.CFrame * CFrame.Angles(0, math.pi, 0))
end

-- Stands a bot's pilot at the rig of a free dock. Returns whether there was one.
function Docks.lend(pilot: Model): boolean
	local dock = table.remove(free)
	if not dock then
		return false
	end
	lent[pilot] = dock
	plugInAt(dock, pilot)
	return true
end

-- Frees the dock of a bot's pilot. A player may have it already.
function Docks.takeBack(pilot: Model)
	local dock = lent[pilot]
	if dock then
		lent[pilot] = nil
		table.insert(free, dock)
	end
end

-- Stands a player's body at their rig.
function Docks.bringHome(player: Player)
	local bay = bays[player]
	local character = player.Character
	if bay and character then
		plugInAt(bay.dock, character)
	end
end

-- Hands a mech to its pilot's device. Call it again after the server has moved the mech itself.
function Docks.handOver(player: Player, mech: Model)
	local root = mech.PrimaryPart
	local face = root and root:FindFirstChild("Face")
	if not root or not face or not face:IsA("AlignOrientation") then
		return
	end
	root.Anchored = false
	-- Otherwise it turns back to the way it faced before.
	face.CFrame = root.CFrame.Rotation
	root:SetNetworkOwner(player)
	MoveGuard.watch(mech)
end

-- Only the dock's own player can use its rig.
function Docks.plugIn(player: Player, prompt: ProximityPrompt)
	local bay = bays[player]
	local mech = bay and bay.mech
	local root = mech and mech.PrimaryPart
	local body = bodyOf(player.Character)
	if not bay or prompt ~= bay.pilotPrompt or bay.piloting or not mech or not root or not body then
		return
	end
	bay.piloting = true
	bay.pilotPrompt.Enabled = false
	bay.buildPrompt.Enabled = false
	Docks.bringHome(player)
	body.Anchored = true
	player.ReplicationFocus = root
	Docks.handOver(player, mech)
	mech:SetAttribute("Piloted", true)
end

-- Leaves the mech, which goes back to the dock. Nobody can leave during a match.
function Docks.unplug(player: Player)
	local bay = bays[player]
	if not bay or not bay.piloting then
		return
	end
	local mech = Docks.piloted(player)
	if mech and mech:GetAttribute("InMatch") == true then
		return
	end
	Docks.dock(player)
end

local function prompt(parent: Instance, name: string, action: string, owner: Player): ProximityPrompt
	local made = Instance.new("ProximityPrompt")
	made.Name = name
	made.ActionText = action
	made.ObjectText = `{owner.DisplayName}'s mech`
	made.MaxActivationDistance = 10
	made.RequiresLineOfSight = false
	made:SetAttribute("Owner", owner.UserId)
	made.Parent = parent
	return made
end

local function wakeUp(player: Player, character: Model)
	local humanoid = character:WaitForChild("Humanoid", 10)
	local bay = bays[player]
	if not bay or not humanoid or not humanoid:IsA("Humanoid") then
		return
	end
	humanoid.Died:Once(function()
		-- A pilot who dies takes the mech with them.
		local mech = bay.mech
		if bay.piloting and mech then
			-- Deaths in a practice arena don't make a new clone.
			if mech:GetAttribute("InMatch") == true then
				PlayerData.countDeath(player)
			end
			mech:Destroy()
		end
	end)
	if not PlayerData.wait(player) then
		return
	end
	local streamed, problem = pcall(function()
		player:RequestStreamAroundAsync(bay.dock.rig.Position, 5)
	end)
	if not streamed then
		warn(`Could not load the dock early: {problem}`)
	end
	-- Roblox moves a new character to a spawn point first.
	while player.Character == character and not character:IsDescendantOf(workspace) do
		task.wait()
	end
	RunService.Heartbeat:Wait()
	if player.Character == character and bays[player] == bay then
		Docks.dock(player)
		Docks.bringHome(player)
	end
end

local function readDock(model: Instance): Dock
	local rig, spot = model:FindFirstChild("Rig"), model:FindFirstChild("MechSpot")
	local controls = model:FindFirstChild("BuilderControls")
	local buildHere = controls and controls:FindFirstChild("BuildHere")
	assert(rig and rig:IsA("BasePart"), `Missing Rig in {model.Name}`)
	assert(spot and spot:IsA("BasePart"), `Missing MechSpot in {model.Name}`)
	assert(buildHere, `Missing BuilderControls.BuildHere in {model.Name}`)
	return { rig = rig, spot = spot, controls = buildHere }
end

function Docks.start(yard: Model)
	local ring = yard:FindFirstChild("HangarRing")
	local folder = ring and ring:FindFirstChild("Docks")
	assert(folder, "Missing SoloYard.HangarRing.Docks")
	for _, model in folder:GetChildren() do
		table.insert(free, readDock(model))
	end

	mechs = Instance.new("Folder")
	mechs.Name = "Mechs"
	mechs.Parent = workspace

	local function join(player: Player)
		-- A player always comes before a bot's pilot.
		local pilot = next(lent)
		if #free == 0 and pilot then
			Docks.takeBack(pilot)
			pilot:Destroy()
		end
		local dock = table.remove(free)
		if not dock then
			warn(`No free dock for {player.UserId}`)
			return
		end
		bays[player] = {
			dock = dock,
			pilotPrompt = prompt(dock.rig, "PilotPrompt", "Pilot", player),
			buildPrompt = prompt(dock.controls, "BuildPrompt", "Build", player),
			mech = nil,
			piloting = false,
		}
		player.CharacterAdded:Connect(function(character)
			wakeUp(player, character)
		end)
		if player.Character then
			wakeUp(player, player.Character)
		end
	end
	Players.PlayerAdded:Connect(join)
	for _, player in Players:GetPlayers() do
		task.spawn(join, player)
	end
	Players.PlayerRemoving:Connect(function(player)
		local bay = bays[player]
		if not bay then
			return
		end
		bays[player] = nil
		bay.pilotPrompt:Destroy()
		bay.buildPrompt:Destroy()
		if bay.mech then
			bay.mech:Destroy()
		end
		table.insert(free, bay.dock)
	end)
end

return Docks
