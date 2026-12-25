--!strict
-- Gives every player a dock where their mech stands, and lets them pilot it from the rig there.
-- A mech is docked whenever nobody is piloting it: leaving the mech sends it back.
local Debris = game:GetService("Debris")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local BuildRules = require(ReplicatedStorage.Shared.BuildRules)
local Visits = require(ReplicatedStorage.Shared.Visits)
local DockPlan = require(ReplicatedStorage.Shared.DockPlan)
local Looks = require(ReplicatedStorage.Shared.Looks)
local MechSize = require(ReplicatedStorage.Shared.MechSize)
local Collisions = require(script.Parent.Collisions)
local FriendsHere = require(script.Parent.FriendsHere)
local Funnels = require(script.Parent.Funnels)
local KillFeed = require(script.Parent.KillFeed)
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
-- A dock that a bot uses: where its pilot stands, and the floor under its mech.
export type Loan = { rig: CFrame, ground: CFrame }

-- Docks without anyone, and the ones that bots use, each with what makes its bot leave.
local free: { Dock } = {}
local lent: { [Loan]: { dock: Dock, leave: () -> () } } = {}
local mechs: Folder
-- A mech of up to 120 studs this close to the middle of a dock is in the way of another one, in studs.
local OCCUPIED = 130
-- How long their dock may take to load on a player's device, and what marks the place of their wreck stays, in seconds.
local LOAD_MOST, WRECK_FOR = 5, 20

local function bodyOf(character: Model?): (BasePart?, Humanoid?)
	local body = character and character:FindFirstChild("HumanoidRootPart")
	local humanoid = character and character:FindFirstChildOfClass("Humanoid")
	if body and body:IsA("BasePart") and humanoid and humanoid.Health > 0 then
		return body, humanoid
	end
	return nil, nil
end

-- The rig markers face its cushion, and pilots have their back to it.
local function rigOf(dock: Dock): CFrame
	return dock.rig.CFrame * CFrame.Angles(0, math.pi, 0)
end

local function groundOf(dock: Dock): CFrame
	return dock.spot.CFrame * CFrame.new(0, dock.spot.Size.Y / 2, 0)
end

-- Whether a mech stands in a dock, such as one that drives through.
local function isOccupied(dock: Dock): boolean
	local ground = groundOf(dock).Position
	for _, mech in mechs:GetChildren() do
		if mech:IsA("Model") then
			local away = ((mech:GetPivot().Position - ground) * Vector3.new(1, 0, 1)).Magnitude
			if away < OCCUPIED + MechSize.beyond(mech) then
				return true
			end
		end
	end
	return false
end

-- Takes a free dock that nobody's mech is in the way of: the one closest to any of these places, if there are some.
local function takeClear(near: { Vector3 }?): Dock?
	local indexes: { number }, spots: { Vector3 } = {}, {}
	for index = #free, 1, -1 do
		if not isOccupied(free[index]) then
			if not near or #near == 0 then
				return table.remove(free, index)
			end
			table.insert(indexes, index)
			table.insert(spots, groundOf(free[index]).Position)
		end
	end
	local pick = Visits.nearest(spots, near or {})
	return if pick then table.remove(free, indexes[pick]) else nil
end

-- Where the friends of a player have their docks, or those of the squadmates if no friend is here.
local function companyDocks(player: Player): { Vector3 }
	local friends: { Vector3 }, mates: { Vector3 } = {}, {}
	for other, bay in bays do
		if FriendsHere.are(player, other) then
			table.insert(friends, groundOf(bay.dock).Position)
		elseif Squads.together(player, other) then
			table.insert(mates, groundOf(bay.dock).Position)
		end
	end
	return if #friends > 0 then friends else mates
end

-- Asks Roblox to load a player's dock on their device before they get there, however far away it is. Waits for that.
function Docks.load(player: Player)
	local bay = bays[player]
	if not bay then
		return
	end
	local streamed, problem = pcall(function()
		player:RequestStreamAroundAsync(bay.dock.rig.Position, LOAD_MOST)
	end)
	if not streamed then
		warn(`Could not load the dock early: {problem}`)
	end
end

-- Roblox loads the world around the mech, and around the pilot in the hangar once the mech is gone. The hangar is far from an
-- arena and not loaded then, so Roblox stops the device until it is, with a box over the wreck that the player looks at.
-- So it keeps loading around the wreck until the player wakes up, and their dock loads meanwhile.
local function stayAt(player: Player, place: Vector3)
	local spot = Instance.new("Part")
	spot.Name = "WreckSpot"
	spot.Anchored = true
	spot.CanCollide, spot.CanQuery, spot.CanTouch = false, false, false
	spot.Transparency = 1
	spot.Position = place
	spot.Parent = workspace
	Debris:AddItem(spot, WRECK_FOR)
	player.ReplicationFocus = spot
	task.spawn(Docks.load, player)
end

local function clear(bay: Bay)
	if bay.mech then
		bay.mech:Destroy()
		bay.mech = nil
	end
end

-- Lets mechs through a pilot who is plugged into a rig: a wide, low one stood on its pilot's head there and jumped.
-- Pilots on foot are as solid to mechs as before.
function Docks.setInRig(pilot: Model, inRig: boolean)
	for _, item in pilot:GetDescendants() do
		if item:IsA("BasePart") then
			item.CollisionGroup = if inRig then MechAssembly.DOCKS else "Default"
		end
	end
end

-- Puts a new mech from the player's saved build in their dock, or from `instead`, which isn't saved.
local function stand(player: Player, bay: Bay, instead: BuildRules.Build?)
	clear(bay)
	-- This can take a moment. The player can be gone by then, or be in a mech from a faster call.
	local squad = Squads.of(player)
	if bays[player] ~= bay or bay.piloting then
		return
	end
	clear(bay)
	local save = PlayerData.get(player)
	if not save then
		return
	end
	local build = instead or save.builds[save.selected]
	local look = Looks.worn(save.extras)
	if look then
		build = Looks.painted(build, look)
	end
	local mech = MechAssembly.create(build, groundOf(bay.dock))
	mech:SetAttribute(Looks.ATTRIBUTE, if look then look.id else nil)
	mech.Name = tostring(player.UserId)
	-- The hangar's menus need the player's own mech, also when they stand on the far side of the ring.
	mech.ModelStreamingMode = Enum.ModelStreamingMode.PersistentPerPlayer
	mech:AddPersistentPlayer(player)
	mech:SetAttribute("Pilot", player.DisplayName)
	mech:SetAttribute("Squad", squad)
	local root = mech.PrimaryPart
	assert(root, "The mech has no root")
	root.Anchored = true
	-- The mech's death travels back through the rig.
	local function die()
		local _, humanoid = bodyOf(player.Character)
		if humanoid and bay.mech == mech then
			humanoid.Health = 0
		end
	end
	MechHealth.add(mech, build, die)
	-- Roblox takes the blocks of a mech away when it falls out of the world. No hit did that, but the mech is just as
	-- lost, and its pilot would stay plugged in to nothing.
	root.AncestryChanged:Connect(function()
		if bays[player] == bay and bay.piloting and not root:IsDescendantOf(workspace) then
			stayAt(player, root.Position)
			die()
		end
	end)
	Collisions.add(mech)
	mech.Parent = mechs
	bay.mech = mech
end

-- Call when a player changed squads, so their mech shows and fights for the new one.
function Docks.refreshSquad(player: Player)
	local bay = bays[player]
	if bay and bay.mech then
		bay.mech:SetAttribute("Squad", Squads.of(player))
	end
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

-- Ends piloting and puts a full-health mech in the dock. `instead` is a build to stand there in place of the saved one.
function Docks.dock(player: Player, instead: BuildRules.Build?)
	local bay = bays[player]
	if not bay then
		return
	end
	bay.piloting = false
	-- A test drive or a tried part is over once the mech is docked again. See TryDrive.
	player:SetAttribute("Testing", nil)
	player:SetAttribute("Trying", nil)
	player:SetAttribute("TryEndsAt", nil)
	local body = bodyOf(player.Character)
	if body then
		body.Anchored = false
	end
	if player.Character then
		Docks.setInRig(player.Character, false)
	end
	player.ReplicationFocus = nil
	bay.pilotPrompt.Enabled = true
	bay.buildPrompt.Enabled = true
	stand(player, bay, instead)
	-- Also after a match or a death, or someone who quits in the hangar looks like they quit in the match.
	Funnels.went(player, "Hangar")
end

-- Lends a free dock to a bot, if there is one without a mech in it. `leave` runs when a player needs it, and has to give it back at once.
function Docks.lend(leave: () -> ()): Loan?
	local dock = takeClear()
	if not dock then
		return nil
	end
	local loan: Loan = { rig = rigOf(dock), ground = groundOf(dock) }
	lent[loan] = { dock = dock, leave = leave }
	return loan
end

-- Safe to call twice.
function Docks.takeBack(loan: Loan)
	local entry = lent[loan]
	if entry then
		lent[loan] = nil
		table.insert(free, entry.dock)
	end
end

-- Stands a player's body at their rig.
function Docks.bringHome(player: Player)
	local bay = bays[player]
	local character = player.Character
	if bay and character then
		local body, humanoid = bodyOf(character)
		local rise = if body and humanoid then DockPlan.pilotRise(humanoid.HipHeight, body.Size.Y) else 0
		character:PivotTo(rigOf(bay.dock) + Vector3.yAxis * rise)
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

-- Where a pilot stands at the rig of the player's dock, looking at the mech.
function Docks.rigFrame(player: Player): CFrame?
	local bay = bays[player]
	return bay and rigOf(bay.dock)
end

-- Where the player's mech stands when it is docked.
function Docks.homeOf(player: Player): Vector3?
	local bay = bays[player]
	return bay and groundOf(bay.dock).Position
end

-- Where the player gets into their mech.
function Docks.rigPosition(player: Player): Vector3?
	local bay = bays[player]
	return bay and bay.dock.rig.Position
end

-- Plugs a player into their docked mech. Returns whether it worked. It doesn't from a spectator seat, which would come
-- along to the rig.
function Docks.board(player: Player): boolean
	local bay = bays[player]
	local mech = bay and bay.mech
	local root = mech and mech.PrimaryPart
	local body, humanoid = bodyOf(player.Character)
	if not bay or bay.piloting or not mech or not root or not body or not humanoid then
		return false
	end
	if humanoid.SeatPart or player:GetAttribute("Watching") ~= nil then
		return false
	end
	bay.piloting = true
	bay.pilotPrompt.Enabled = false
	bay.buildPrompt.Enabled = false
	Docks.bringHome(player)
	body.Anchored = true
	if player.Character then
		Docks.setInRig(player.Character, true)
	end
	player.ReplicationFocus = root
	Docks.handOver(player, mech)
	mech:SetAttribute("Piloted", true)
	return true
end

-- Only the dock's own player can use its rig.
function Docks.plugIn(player: Player, prompt: ProximityPrompt)
	local bay = bays[player]
	if bay and prompt == bay.pilotPrompt then
		Docks.board(player)
	end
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
	-- Its thrusters stop with nobody at the controls.
	if mech then
		mech:SetAttribute("Thrusting", nil)
		mech:SetAttribute("Lifting", nil)
	end
	Docks.dock(player)
end

-- Each prompt of a dock has its own key and both always show, or the closer one hides the other: Pilot stands next
-- to Build, and both used E.
local function prompt(
	parent: Instance,
	name: string,
	action: string,
	owner: Player,
	key: Enum.KeyCode,
	pad: Enum.KeyCode
): ProximityPrompt
	local made = Instance.new("ProximityPrompt")
	made.Name = name
	made.Style = Enum.ProximityPromptStyle.Custom
	made.ActionText = action
	made.KeyboardKeyCode = key
	made.GamepadKeyCode = pad
	made.Exclusivity = Enum.ProximityPromptExclusivity.AlwaysShow
	made.ObjectText = `{owner.DisplayName}'s mech`
	made.MaxActivationDistance = 10
	made.RequiresLineOfSight = false
	made:SetAttribute("Owner", owner.UserId)
	-- So a phone finds the one for building also while Roblox hides it. See HangarPrompts.
	made:AddTag(name)
	made.Parent = parent
	return made
end

local function wakeUp(player: Player, character: Model)
	-- From here on it loads around the new clone, not around their wreck. The clone would fall through a floor that isn't
	-- there yet.
	player.ReplicationFocus = nil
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
			KillFeed.send(mech)
			mech:Destroy()
		end
	end)
	if not PlayerData.wait(player) then
		return
	end
	Docks.load(player)
	-- Roblox moves a new character to a spawn point first.
	while player.Character == character and not character:IsDescendantOf(workspace) do
		task.wait()
	end
	RunService.Heartbeat:Wait()
	if player.Character == character and bays[player] == bay then
		Docks.dock(player)
		Docks.bringHome(player)
		-- Their device keeps the view at their wreck until now.
		character:SetAttribute("Home", true)
	end
end

local function readDock(model: Instance): Dock
	local rig, spot = model:FindFirstChild("Rig"), model:FindFirstChild("MechSpot")
	local controls = model:FindFirstChild("BuilderControls")
	local buildHere = controls and controls:FindFirstChild("BuildHere")
	assert(rig and rig:IsA("BasePart"), `Missing Rig in {model.Name}`)
	assert(spot and spot:IsA("BasePart"), `Missing MechSpot in {model.Name}`)
	assert(buildHere, `Missing BuilderControls.BuildHere in {model.Name}`)
	for _, item in model:GetDescendants() do
		if item:IsA("BasePart") and DockPlan.isInTheWay(spot.CFrame:ToObjectSpace(item.CFrame), item.Size) then
			item.CollisionGroup = MechAssembly.DOCKS
		end
	end
	return { rig = rig, spot = spot, controls = buildHere }
end

function Docks.start(yard: Model)
	local ring = yard:FindFirstChild("HangarRing")
	local folder = ring and ring:FindFirstChild("Docks")
	assert(ring and folder, "Missing SoloYard.HangarRing.Docks")
	for _, model in folder:GetChildren() do
		table.insert(free, readDock(model))
	end
	-- The plinths of the hall's walls keep only pilots on foot away. They would trip a mech that drives along a wall.
	for _, item in ring:GetDescendants() do
		if item:IsA("BasePart") and item.Name == DockPlan.WALL_FOOT then
			item.CollisionGroup = MechAssembly.DOCKS
		end
	end
	-- The elevator stands beside Dock 01. A mech that turned there climbed it from ledge to ledge, up to its roof.
	local elevator = yard:FindFirstChild("Elevator")
	for _, item in if elevator then elevator:GetDescendants() else {} do
		if item:IsA("BasePart") then
			item.CollisionGroup = MechAssembly.DOCKS
		end
	end

	mechs = Instance.new("Folder")
	mechs.Name = "Mechs"
	mechs.Parent = workspace

	local function join(player: Player)
		-- A player always comes before a bot.
		local _, entry = next(lent)
		if #free == 0 and entry then
			entry.leave()
		end
		local dock = takeClear(companyDocks(player)) or table.remove(free)
		if not dock then
			warn(`No free dock for {player.UserId}`)
			return
		end
		bays[player] = {
			dock = dock,
			pilotPrompt = prompt(dock.rig, "PilotPrompt", "Climb in", player, Enum.KeyCode.E, Enum.KeyCode.ButtonX),
			buildPrompt = prompt(dock.controls, "BuildPrompt", "Build", player, Enum.KeyCode.B, Enum.KeyCode.ButtonY),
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
			KillFeed.send(bay.mech)
			bay.mech:Destroy()
		end
		table.insert(free, bay.dock)
	end)
end

return Docks
