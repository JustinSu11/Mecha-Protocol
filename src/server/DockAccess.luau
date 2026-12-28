--!strict
-- Runs the lift of every dock that has one. It takes a player from the floor of the hangar up to the head of the mech in the
-- dock. The server only says where it goes, as attributes on the dock, and each player's device moves it
-- (src/client/DockAccess.luau). It comes down by itself when nobody is on it, and when the mech is about to leave.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local DockPlan = require(ReplicatedStorage.Shared.DockPlan)

local DockAccess = {}

-- Seconds between two looks at who is where.
local EVERY = 0.25
-- How long the platform waits up there with nobody on it, in seconds.
local WAIT = 3
-- What the lift goes to while no mech stands in the dock: the size of the mechs that most players build.
local TYPICAL: DockPlan.Block = { at = Vector3.new(0, 50, 0), half = Vector3.new(40, 50, 40) }
-- From a button to a player anywhere on the platform, or in front of the gate on the ground.
local BUTTON_REACH = 18

type Lift = {
	model: Instance,
	-- The middle of the floor under the mech, and the middle of the lift's tower.
	ground: CFrame,
	tower: CFrame,
	height: number,
	reach: number,
	-- The mech that it went up for.
	mech: Model?,
	isUp: boolean,
	-- When it left the ground or its stop, on the server's clock.
	since: number,
	-- Since when nobody is on it.
	emptyAt: number?,
	-- The buttons on the ground and up on the platform.
	low: ProximityPrompt,
	top: ProximityPrompt,
	post: BasePart,
}

local function rootOf(player: Player): BasePart?
	local character = player.Character
	local humanoid = character and character:FindFirstChildOfClass("Humanoid")
	return if character and humanoid and humanoid.Health > 0 then character.PrimaryPart else nil
end

-- The mech that stands in the dock of `lift`, and whether one drives right there, such as one that leaves. Parked mechs are
-- anchored.
local function look(lift: Lift): (Model?, boolean)
	local parked: Model? = nil
	local isBusy = false
	local mechs = workspace:FindFirstChild("Mechs")
	for _, mech in if mechs then mechs:GetChildren() else {} do
		local root = if mech:IsA("Model") then mech.PrimaryPart else nil
		if not mech:IsA("Model") or not root then
			continue
		end
		local long = mech:GetAttribute("Size")
		local at = lift.ground:PointToObjectSpace(root.Position)
		if DockPlan.isNear(at, if type(long) == "number" then long else 0) then
			if root.Anchored then
				parked = mech
			else
				isBusy = true
			end
		end
	end
	return parked, isBusy
end

-- How far up and how far out the platform has to go for the mech in the dock.
local function stopFor(lift: Lift, mech: Model?): (number, number)
	local blocks: { DockPlan.Block } = {}
	for _, item in if mech then mech:GetChildren() else {} do
		if item:IsA("BasePart") and item:GetAttribute("Index") then
			local frame, size = lift.ground:ToObjectSpace(item.CFrame), item.Size
			local right, up, back = frame.RightVector * size.X, frame.UpVector * size.Y, frame.LookVector * size.Z
			table.insert(blocks, {
				at = frame.Position,
				half = Vector3.new(
					math.abs(right.X) + math.abs(up.X) + math.abs(back.X),
					math.abs(right.Y) + math.abs(up.Y) + math.abs(back.Y),
					math.abs(right.Z) + math.abs(up.Z) + math.abs(back.Z)
				) / 2,
			})
		end
	end
	return DockPlan.liftStop(if #blocks > 0 then blocks else { TYPICAL })
end

local function isMoving(lift: Lift): boolean
	return workspace:GetServerTimeNow() - lift.since < DockPlan.liftTime(lift.height, lift.reach)
end

local function show(lift: Lift)
	local isStill = not isMoving(lift)
	lift.low.Enabled = isStill
	lift.low.ActionText = if lift.isUp then "Call the lift" else "Go up"
	lift.top.Enabled = isStill and lift.isUp
end

local function send(lift: Lift)
	if isMoving(lift) then
		return
	end
	if not lift.isUp then
		local mech, isBusy = look(lift)
		if isBusy then
			return
		end
		lift.mech = mech
		lift.height, lift.reach = stopFor(lift, mech)
		lift.post.CFrame = lift.tower * CFrame.new(0, lift.height + DockPlan.LIFT_FLOOR + 4, -lift.reach)
	end
	lift.isUp = not lift.isUp
	lift.since = workspace:GetServerTimeNow()
	lift.emptyAt = nil
	-- The last one tells the players' devices to look at all of them.
	lift.model:SetAttribute("LiftHeight", lift.height)
	lift.model:SetAttribute("LiftReach", lift.reach)
	lift.model:SetAttribute("LiftUp", lift.isUp)
	lift.model:SetAttribute("LiftSince", lift.since)
	show(lift)
end

local function buttonOn(post: BasePart, text: string): ProximityPrompt
	local prompt = Instance.new("ProximityPrompt")
	prompt.Name = "LiftPrompt"
	prompt.Style = Enum.ProximityPromptStyle.Custom
	prompt.ObjectText, prompt.ActionText = "Lift", text
	prompt.KeyboardKeyCode, prompt.GamepadKeyCode = Enum.KeyCode.E, Enum.KeyCode.ButtonX
	prompt.MaxActivationDistance = BUTTON_REACH
	prompt.RequiresLineOfSight = false
	prompt.Parent = post
	return prompt
end

local function check(lift: Lift)
	show(lift)
	if not lift.isUp or isMoving(lift) then
		return
	end
	local mech, isBusy = look(lift)
	-- A mech that was rebuilt is a new one.
	if isBusy or mech ~= lift.mech then
		send(lift)
		return
	end
	for _, player in Players:GetPlayers() do
		local root = rootOf(player)
		if root and (root.Position - lift.post.CFrame.Position).Magnitude < BUTTON_REACH then
			lift.emptyAt = nil
			return
		end
	end
	local now = os.clock()
	local emptyAt = lift.emptyAt or now
	lift.emptyAt = emptyAt
	if now - emptyAt > WAIT then
		send(lift)
	end
end

function DockAccess.start(yard: Model)
	local ring = yard:FindFirstChild("HangarRing")
	local folder = ring and ring:FindFirstChild("Docks")
	local lifts: { Lift } = {}
	for _, model in if folder then folder:GetChildren() else {} do
		local spot, posts = model:FindFirstChild("MechSpot"), model:FindFirstChild("LiftPosts")
		local low, top = posts and posts:FindFirstChild("Ground"), posts and posts:FindFirstChild("Platform")
		if spot and spot:IsA("BasePart") and low and low:IsA("BasePart") and top and top:IsA("BasePart") then
			local middle = Vector3.new(DockPlan.LIFT_X, 0, DockPlan.LIFT_Z)
			local lift: Lift = {
				model = model,
				ground = spot.CFrame,
				tower = spot.CFrame * CFrame.lookAt(middle, Vector3.zero),
				height = 0,
				reach = 0,
				mech = nil,
				isUp = false,
				since = 0,
				emptyAt = nil,
				low = buttonOn(low, "Go up"),
				top = buttonOn(top, "Go down"),
				post = top,
			}
			lift.low.Triggered:Connect(function()
				send(lift)
			end)
			lift.top.Triggered:Connect(function()
				send(lift)
			end)
			show(lift)
			table.insert(lifts, lift)
		end
	end
	if #lifts == 0 then
		return
	end
	task.spawn(function()
		while true do
			task.wait(EVERY)
			for _, lift in lifts do
				check(lift)
			end
		end
	end)
end

return DockAccess
