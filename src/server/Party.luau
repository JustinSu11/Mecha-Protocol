--!strict
-- The party on the Getaway: who called it, who rides along, and what the owner gives them. One train at a time runs in a
-- server. The rules are under "The Getaway" in docs/DESIGN.md.
local PhysicsService = game:GetService("PhysicsService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local BlackMarket = require(ReplicatedStorage.Shared.BlackMarket)
local Getaway = require(ReplicatedStorage.Shared.Getaway)
local Looks = require(ReplicatedStorage.Shared.Looks)
local Docks = require(script.Parent.Docks)
local HangarStops = require(script.Parent.HangarStops)
local LookLoans = require(script.Parent.LookLoans)
local PlayerData = require(script.Parent.PlayerData)
local Spectators = require(script.Parent.Spectators)
local Train = require(script.Parent.Train)

local Party = {}

-- Riders touch nothing while they dance, or their bodies would push the mechs that the train passes.
local RIDERS, STANDING = "Riders", "Default"

type Rider = { spot: number, character: Model, weld: Weld, since: number, hadGift: boolean }
type Ride = {
	owner: Player,
	name: string,
	look: Looks.Look?,
	train: Train.Train,
	endsAt: number,
	riders: { [Player]: Rider },
}

-- Seconds between two looks at who is still on board.
local TICK = 0.25
-- Seconds that someone needs to get up from a spectator seat.
local STAND_UP = 0.5
-- Seconds a body stands still at its dock before its own device moves it again.
local SETTLE = 0.5
-- The owner's place, behind the desk.
local HOST = 0

-- Clients read who throws the party and until when from here.
local board = Instance.new("Folder")
board.Name = "Getaway"
board.Parent = ReplicatedStorage

local middle: Vector3? = nil
local current: Ride? = nil

local function freeSpot(ride: Ride): number?
	local taken: { [number]: boolean } = {}
	for _, rider in ride.riders do
		taken[rider.spot] = true
	end
	for spot = 1, Getaway.SPOTS do
		if not taken[spot] then
			return spot
		end
	end
	return nil
end

-- Where someone's body goes on the car. The riders look at the desk, and the owner looks at them.
local function standing(spot: number, height: number): CFrame
	if spot == HOST then
		return CFrame.new(Getaway.host() + Vector3.yAxis * height)
	end
	return CFrame.new(Getaway.spot(spot) + Vector3.yAxis * height) * CFrame.Angles(0, math.pi, 0)
end

local function setGroup(character: Model, group: string)
	for _, item in character:GetDescendants() do
		if item:IsA("BasePart") then
			item.CollisionGroup = group
		end
	end
end

local function seat(ride: Ride, player: Player)
	if not HangarStops.canTravel(player) then
		return
	end
	local streamed, problem = pcall(function()
		player:RequestStreamAroundAsync(ride.train.car.Position, 5)
	end)
	if not streamed then
		warn(`Could not load the train early: {problem}`)
	end
	-- A lot can happen while that loads.
	local spot = if player == ride.owner then HOST else freeSpot(ride)
	local character = player.Character
	local body = character and character:FindFirstChild("HumanoidRootPart")
	local humanoid = character and character:FindFirstChildOfClass("Humanoid")
	if current ~= ride or not spot or not HangarStops.canTravel(player) then
		return
	end
	if not character or not body or not body:IsA("BasePart") or not humanoid then
		return
	end
	local save = PlayerData.get(player)
	local car = ride.train.car
	local place = standing(spot, humanoid.HipHeight + body.Size.Y / 2)
	setGroup(character, RIDERS)
	humanoid.PlatformStand = true
	character:PivotTo(car.CFrame * place)
	local weld = Instance.new("Weld")
	weld.Name = "RideWeld"
	weld.Part0, weld.Part1 = car, body
	weld.C0 = place
	weld.Parent = body
	-- A character brings its player's device along as the owner of what it is welded to.
	car:SetNetworkOwner(nil)
	local now = workspace:GetServerTimeNow()
	local hadGift = spot == HOST or not save or not Getaway.hasGift(save.extras, os.time() // BlackMarket.DAY)
	ride.riders[player] = { spot = spot, character = character, weld = weld, since = now, hadGift = hadGift }
	player:SetAttribute("RideGiftAt", if hadGift then nil else now + Getaway.GIFT_AFTER)
	player:SetAttribute("Riding", ride.name)
end

-- Lets go of a rider who already left the train, wherever they are now.
local function letGo(ride: Ride, player: Player)
	local rider = ride.riders[player]
	if not rider then
		return
	end
	ride.riders[player] = nil
	rider.weld:Destroy()
	setGroup(rider.character, STANDING)
	-- The server moved them on board. Their own device moves them again.
	local body = rider.character:FindFirstChild("HumanoidRootPart")
	if body and body:IsA("BasePart") and body:IsDescendantOf(workspace) and body:CanSetNetworkOwnership() then
		body:SetNetworkOwner(player)
	end
	local humanoid = rider.character:FindFirstChildOfClass("Humanoid")
	if humanoid then
		humanoid.PlatformStand = false
	end
	player:SetAttribute("Riding", nil)
	player:SetAttribute("RideGiftAt", nil)
end

-- Takes a rider off the train and to their own dock. Their device needs each step on its own, or it leaves the body where
-- the train was: first it sees the body let go, then it sees it at home, and only then does it move the body itself.
local function sendHome(ride: Ride, player: Player)
	local rider = ride.riders[player]
	if not rider then
		return
	end
	ride.riders[player] = nil
	rider.weld:Destroy()
	local body = rider.character:FindFirstChild("HumanoidRootPart")
	local humanoid = rider.character:FindFirstChildOfClass("Humanoid")
	if body and body:IsA("BasePart") then
		body.Anchored = true
	end
	local home = Docks.rigPosition(player)
	if home then
		local streamed, problem = pcall(function()
			player:RequestStreamAroundAsync(home, 5)
		end)
		if not streamed then
			warn(`Could not load the dock early: {problem}`)
		end
	end
	task.wait(Docks.UNTIE)
	Docks.bringHome(player)
	setGroup(rider.character, STANDING)
	task.wait(SETTLE)
	if humanoid then
		humanoid.PlatformStand = false
	end
	-- Whoever plugged into their mech meanwhile stays held in their rig.
	if body and body:IsA("BasePart") and body:IsDescendantOf(workspace) and Docks.isDocked(player) then
		body.Anchored = false
		body:SetNetworkOwner(player)
	end
	-- Until here nobody can hop back on: a body that stands still would hold the train.
	player:SetAttribute("Riding", nil)
	player:SetAttribute("RideGiftAt", nil)
end

-- The owner's gift: Scrap, and their mech look for one fight if they wear one.
local function give(ride: Ride, player: Player, rider: Rider)
	rider.hadGift = true
	player:SetAttribute("RideGiftAt", nil)
	if PlayerData.takeRideGift(player) == 0 then
		return
	end
	local save = PlayerData.get(player)
	if ride.look and save and not Looks.worn(save.extras) then
		LookLoans.lend(player, ride.look)
		if Docks.isDocked(player) then
			Docks.dock(player)
		end
	end
end

local function finish(ride: Ride)
	if current ~= ride then
		return
	end
	current = nil
	for _, name in { "Owner", "OwnerId", "EndsAt", "Look" } do
		board:SetAttribute(name, nil)
	end
	for player in table.clone(ride.riders) do
		task.spawn(sendHome, ride, player)
	end
	ride.train.stop()
end

local function run(ride: Ride)
	while current == ride and workspace:GetServerTimeNow() < ride.endsAt do
		task.wait(TICK)
		local now = workspace:GetServerTimeNow()
		for player, rider in table.clone(ride.riders) do
			-- They got a new body, went home or plugged into their mech.
			if player.Character ~= rider.character or not rider.weld.Parent then
				letGo(ride, player)
			elseif not rider.hadGift and now - rider.since >= Getaway.GIFT_AFTER then
				-- On its own, so an error in it never keeps the train going forever.
				task.spawn(give, ride, player, rider)
			end
		end
	end
	finish(ride)
end

-- Sends the player's train around the ring, if none runs and they can pay for it.
function Party.call(player: Player)
	local save = PlayerData.get(player)
	if current or not save or not Getaway.means(save.extras, os.time()) then
		return
	end
	-- The shop also opens in practice and in a spectator seat. They get out first, so the owner is on board.
	Docks.unplug(player)
	if player:GetAttribute("Watching") ~= nil then
		Spectators.leave(player)
		task.wait(STAND_UP)
	end
	local home = Docks.homeOf(player)
	local center = middle
	-- A lot can happen meanwhile.
	if current or not center or not home or not HangarStops.canTravel(player) then
		return
	end
	if not Getaway.means(save.extras, os.time()) then
		return
	end
	local look = Looks.worn(save.extras)
	local floor = Vector3.new(center.X, home.Y, center.Z)
	local train = Train.start(save.builds[save.selected], look, player.DisplayName, floor, home)
	-- Only now, so a ride that can't start costs nothing.
	if not PlayerData.payRide(player) then
		train.stop()
		return
	end
	local ride: Ride = {
		owner = player,
		name = player.DisplayName,
		look = look,
		train = train,
		endsAt = workspace:GetServerTimeNow() + Getaway.LASTS,
		riders = {},
	}
	current = ride
	board:SetAttribute("Owner", ride.name)
	board:SetAttribute("OwnerId", player.UserId)
	board:SetAttribute("Look", if look then look.id else nil)
	board:SetAttribute("EndsAt", ride.endsAt)
	task.spawn(run, ride)
	seat(ride, player)
end

function Party.hopOn(player: Player)
	if current then
		seat(current, player)
	end
end

-- Takes a rider back to their own dock.
function Party.hopOff(player: Player)
	if current then
		sendHome(current, player)
	end
end

function Party.start(yard: Model)
	local at = yard:GetAttribute("Middle")
	assert(typeof(at) == "Vector3", "The yard has no middle")
	middle = at
	PhysicsService:RegisterCollisionGroup(RIDERS)
	for _, group in PhysicsService:GetRegisteredCollisionGroups() do
		PhysicsService:CollisionGroupSetCollidable(RIDERS, group.name, false)
	end
	-- The train goes on without its owner.
	Players.PlayerRemoving:Connect(function(player)
		if current then
			current.riders[player] = nil
		end
	end)
end

return Party
