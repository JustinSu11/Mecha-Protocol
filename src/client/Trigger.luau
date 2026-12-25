--!strict
-- Fires the player's weapons at the crosshair while the button is held, and draws everyone's shots.
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Barrel = require(Shared:WaitForChild("Barrel"))
local Parts = require(Shared:WaitForChild("Parts"))
local Bursts = require(script.Parent:WaitForChild("Bursts"))
local Menders = require(script.Parent:WaitForChild("Menders"))
local Missiles = require(script.Parent:WaitForChild("Missiles"))
local Rails = require(script.Parent:WaitForChild("Rails"))
local Shells = require(script.Parent:WaitForChild("Shells"))
local TouchButtons = require(script.Parent:WaitForChild("TouchButtons"))
local Tracers = require(script.Parent:WaitForChild("Tracers"))

local Trigger = {}

local SEND_EVERY = 0.1
-- The server drops requests that come less than 0.05 seconds apart. This leaves some room for the connection.
local SOONEST = 0.07
local AIM_RANGE = 3000

-- The mech whose trigger is held now.
local holding: Model? = nil

function Trigger.isHeld(mech: Instance): boolean
	return holding == mech
end

-- Where on the screen the player aims: always the middle, as in Robocraft.
function Trigger.aimSpot(): Vector2?
	local camera = workspace.CurrentCamera
	return if camera then camera.ViewportSize / 2 else nil
end

-- What the crosshair points at. On a mech, also the block under it and the place on that block, seen from the block.
function Trigger.aimPoint(mech: Model): (Vector3?, BasePart?, Vector3?)
	local camera, at = workspace.CurrentCamera, Trigger.aimSpot()
	if not camera or not at then
		return nil, nil, nil
	end
	local ray = camera:ViewportPointToRay(at.X, at.Y)
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.FilterDescendantsInstances = { mech }
	-- The camera hangs behind the mech, far behind a giant one, and guns reach from the mech.
	local root = mech.PrimaryPart
	local reach = AIM_RANGE + if root then (root.Position - ray.Origin).Magnitude else 0
	local hit = workspace:Raycast(ray.Origin, ray.Direction * reach, params)
	if not hit then
		return ray.Origin + ray.Direction * reach, nil, nil
	end
	local block = hit.Instance
	if not block:IsA("BasePart") or block:GetAttribute("Index") == nil then
		return hit.Position, nil, nil
	end
	return hit.Position, block, (block.CFrame:PointToObjectSpace(hit.Position))
end

-- Works until the mech is destroyed.
function Trigger.arm(mech: Model)
	local ask = ReplicatedStorage:WaitForChild("Fire")
	if not ask:IsA("RemoteEvent") or not mech.Parent then
		return
	end
	local held = false
	local press = 0
	-- When the last request went out, and the last press that the server heard of.
	local sentAt, heard = 0, 0

	-- Sends one press: at once, however short it is, and then again and again while it is held. The first request aims at
	-- `target`, where the player pressed, even if it has to wait. The server puts the place on a block where that block is
	-- there, because a mech bounces and is a moment behind on this screen.
	local function pull(mine: number, target: Vector3?, block: BasePart?, place: Vector3?)
		while os.clock() - sentAt < SOONEST do
			task.wait(SOONEST - (os.clock() - sentAt))
		end
		while mech.Parent do
			if target then
				ask:FireServer(target, mine, block, place)
				sentAt, heard = os.clock(), mine
			end
			if not held or press ~= mine then
				-- They let go before the first request went out, so the release comes after it.
				ask:FireServer()
				return
			end
			task.wait(SEND_EVERY)
			if not held or press ~= mine then
				return
			end
			target, block, place = Trigger.aimPoint(mech)
		end
	end

	-- A mech built without guns, such as Buzzsaw, has nothing to fire, so a phone gets no button for it.
	TouchButtons.bind("Fire", "Fire", mech:GetAttribute("Kinds") ~= "", function(_, state)
		-- A finger that moves a little still holds the button.
		if state == Enum.UserInputState.Change then
			return Enum.ContextActionResult.Sink
		end
		local wasHeld = held
		held = state == Enum.UserInputState.Begin
		holding = if held then mech else nil
		if held then
			press += 1
			task.spawn(pull, press, Trigger.aimPoint(mech))
		elseif wasHeld and heard == press then
			ask:FireServer()
		end
		return Enum.ContextActionResult.Sink
	end, Enum.UserInputType.MouseButton1, Enum.KeyCode.ButtonR2)

	task.spawn(function()
		while mech.Parent do
			task.wait(SEND_EVERY)
		end
		TouchButtons.unbind("Fire")
		if holding == mech then
			holding = nil
		end
	end)
end

function Trigger.start()
	Shells.start()
	Menders.start()
	Missiles.start()
	Tracers.start()
	task.spawn(Bursts.preload)
	local shown = assert(ReplicatedStorage:WaitForChild("Shots", math.huge))
	if shown:IsA("UnreliableRemoteEvent") then
		shown.OnClientEvent:Connect(function(shots: { Barrel.Shot })
			local straight: { Barrel.Shot } = {}
			-- Where each gun flashes. A scattergun flashes once for all its pellets.
			local flashes: { [BasePart]: CFrame } = {}
			local aims = Barrel.aims(shots)
			for _, shot in shots do
				local part = shot.gun and Parts.list[shot.gun.Name]
				if shot.lands then
					Shells.show(shot, shot.lands)
				elseif shot.gun and part and part.gun and part.gun.mend then
					Menders.show(shot.gun, shot)
				elseif shot.gun and part and part.gun and part.gun.fly then
					Missiles.show(shot.gun, shot, part.gun.range, part.gun.fly)
				elseif shot.gun and not Barrel.isPunch(shot.gun) then
					local aim = aims[shot.gun] or shot.to
					local from = Barrel.tip(shot.gun, aim, shot.from, os.clock())
					local way = aim - from
					if way.Magnitude > 0.05 then
						flashes[shot.gun] = CFrame.lookAlong(from, way)
					end
					if not Rails.fire(shot.gun, from, shot.to) then
						table.insert(straight, { gun = shot.gun, from = from, to = shot.to })
					end
				elseif not shot.gun then
					table.insert(straight, shot)
				end
			end
			Tracers.show(straight)
			for gun, at in flashes do
				Bursts.flash(gun, at)
			end
		end)
	end
end

return Trigger
