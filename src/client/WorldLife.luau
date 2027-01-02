--!strict
-- Keeps the world moving when nobody does: dust that gusts carry over the arena's ground, cameras that flash in the crowd, sparks where
-- a service arm works on a parked mech, and dust in the sunlight of the hangar. Looks only, on this player's device, and off for
-- players who asked for less motion. The chimneys smoke in `SmallThings`, because a mech can stamp on them.
-- Of the eight layers in AGENTS.md the welding has the core, motion, contact, debris, tail and light. The rest is air and light, which
-- has no core and no debris.
local CollectionService = game:GetService("CollectionService")
local GuiService = game:GetService("GuiService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local Arenas = require(Shared:WaitForChild("Arenas"))
local FxImages = require(Shared:WaitForChild("FxImages"))
local IndoorLight = require(Shared:WaitForChild("IndoorLight"))
local Rules = require(Shared:WaitForChild("WorldLife"))

local WorldLife = {}

-- Looks for a place for dust in each second, and how far from the camera they are. Calm places get none, which is about half.
local LOOKS, PHONE_LOOKS = 26, 13
local DUST_NEAR, DUST_FAR, PHONE_DUST_FAR = 140, 1300, 650
-- How far to both sides of the view dust starts, in radians. It drifts in from there.
local ASIDE = math.rad(60)
-- The ground is looked for this far above and below the camera.
local ABOVE, BELOW = 1200, 4000
-- The dust is the ground's color, this much paler, because dust in the same color can't be seen. Each puff changes the color of the cloud by
-- this much, so a patch of rock doesn't make all of it flicker.
local PALER, BLEND = 0.55, 0.12
-- Thin lines of sand that run ahead of a puff. They show which way the wind blows, even where the puff itself is hardly seen.
local STREAKS = 3
-- Flashes a second in the stands, and how large one is as a share of its distance, and at most in studs.
local FLASHES, PHONE_FLASHES = 7, 3
local FLASH_SHARE, FLASH_MOST = 0.024, 170
-- So many seats are tried for each flash until one is in view.
local TRIES = 8
-- Arms this close to the camera weld, so many at once, and for how many seconds on and off.
local WELD_NEAR, WELDS, WELD_ON, WELD_OFF = 700, 2, NumberRange.new(0.7, 2), NumberRange.new(1.2, 4)
-- An arc jumps this far from the head to the armor, in studs.
local WELD_REACH = 34
-- Specks a second in the sunlight of the hangar.
local MOTES, PHONE_MOTES = 16, 5

local STANDS = { StadiumStand = true }
local SMOKE = "rbxasset://textures/particles/smoke_main.dds"

local random = Random.new()

local function point(when: number, value: number): NumberSequenceKeypoint
	return NumberSequenceKeypoint.new(when, value)
end

local function within(range: NumberRange): number
	return random:NextNumber(range.Min, range.Max)
end

local function isPhone(): boolean
	return UserInputService.PreferredInput == Enum.PreferredInput.Touch
end

local function emitter(parent: Instance, name: string, picture: string): ParticleEmitter
	local made = Instance.new("ParticleEmitter")
	made.Name = name
	made.Enabled = false
	made.Texture = picture
	made.Rotation = NumberRange.new(0, 360)
	made.Parent = parent
	return made
end

local function attachment(name: string): Attachment
	local made = Instance.new("Attachment")
	made.Name = name
	made.Parent = workspace.Terrain
	return made
end

-- One low puff on the ground somewhere in view, where a gust passes right now.
local function dust(yard: Model): (camera: Camera, isSmall: boolean) -> ()
	local spot = attachment("WindDust")
	local puffs = emitter(spot, "Puffs", SMOKE)
	puffs.EmissionDirection = Enum.NormalId.Front
	puffs.LightInfluence = 1
	puffs.Lifetime = NumberRange.new(3.5, 6)
	puffs.Transparency = NumberSequence.new({ point(0, 1), point(0.2, 0.45), point(0.6, 0.66), point(1, 1) })
	puffs.Size = NumberSequence.new({ point(0, 14), point(0.4, 42), point(1, 85) })
	puffs.Squash = NumberSequence.new(-0.5)
	puffs.SpreadAngle = Vector2.new(6, 3)
	puffs.RotSpeed = NumberRange.new(-8, 8)
	puffs.Rotation = NumberRange.new(-15, 15)
	local streaks = emitter(spot, "Streaks", FxImages.Needle)
	streaks.EmissionDirection = Enum.NormalId.Front
	streaks.LightInfluence = 1
	streaks.Lifetime = NumberRange.new(1.2, 2.2)
	streaks.Transparency = NumberSequence.new({ point(0, 1), point(0.25, 0.25), point(0.7, 0.5), point(1, 1) })
	streaks.Size = NumberSequence.new({ point(0, 10), point(1, 22) })
	streaks.Orientation = Enum.ParticleOrientation.VelocityParallel
	streaks.Rotation = NumberRange.new(90)
	streaks.SpreadAngle = Vector2.new(5, 1)
	local params = RaycastParams.new()
	-- Dust is on open ground. Nothing blows off the steel of a wreck.
	params.FilterType = Enum.RaycastFilterType.Include
	params.FilterDescendantsInstances = { workspace.Terrain }
	local color: Color3? = nil
	return function(camera, isSmall)
		local eye, look = camera.CFrame.Position, camera.CFrame.LookVector
		local far = if isSmall then PHONE_DUST_FAR else DUST_FAR
		local turn = math.atan2(look.X, look.Z) + random:NextNumber(-ASIDE, ASIDE)
		local away = DUST_NEAR + (far - DUST_NEAR) * math.sqrt(random:NextNumber())
		local over = eye + Vector3.new(math.sin(turn), 0, math.cos(turn)) * away
		local drift = Rules.drift(workspace.GlobalWind)
		local gust = Rules.gust(over, drift, workspace:GetServerTimeNow() % 10000)
		if random:NextNumber() > gust then
			return
		end
		local apothem = yard:GetAttribute("ArenaApothem")
		local off = (over - Arenas.middle(yard)) * Vector3.new(1, 0, 1)
		if typeof(apothem) ~= "number" or off.Magnitude > apothem then
			return
		end
		local hit = workspace:Raycast(over + Vector3.yAxis * ABOVE, Vector3.yAxis * -(ABOVE + BELOW), params)
		if not hit or hit.Material == Enum.Material.Water then
			return
		end
		local ground = workspace.Terrain:GetMaterialColor(hit.Material):Lerp(Color3.new(1, 1, 1), PALER)
		local now = if color then color:Lerp(ground, BLEND) else ground
		color = now
		puffs.Color, streaks.Color = ColorSequence.new(now), ColorSequence.new(now)
		local along = drift - hit.Normal * drift:Dot(hit.Normal)
		spot.WorldCFrame = CFrame.lookAlong(hit.Position + hit.Normal * 9, along)
		puffs.Speed = NumberRange.new(drift.Magnitude * 0.8, drift.Magnitude * 1.3)
		streaks.Speed = NumberRange.new(drift.Magnitude * 1.8, drift.Magnitude * 2.8)
		puffs:Emit(1)
		streaks:Emit(STREAKS)
	end
end

-- A camera that flashes in the stands that the player looks at.
local function flashes(yard: Model): (camera: Camera) -> ()
	local spot = attachment("CrowdFlash")
	local flash = emitter(spot, "Flash", FxImages.Flare)
	flash.LightEmission, flash.LightInfluence, flash.Brightness = 1, 0, 6
	flash.Lifetime = NumberRange.new(0.12, 0.22)
	flash.Speed = NumberRange.new(0)
	flash.Rotation = NumberRange.new(0)
	flash.Transparency = NumberSequence.new({ point(0, 0.1), point(1, 1) })
	local stands: { Model } = {}
	local arena = assert(yard:WaitForChild("Arena", math.huge))
	local function add(item: Instance)
		if item:IsA("Model") and STANDS[item.Name] then
			table.insert(stands, item)
		end
	end
	arena.DescendantAdded:Connect(add)
	for _, item in arena:GetDescendants() do
		add(item)
	end
	-- A random seat, a little in front of the people, or their own picture would hide the flash.
	local function seat(): Vector3?
		local stand = stands[random:NextInteger(1, #stands)]
		local foot, middle = stand:GetPivot().Position, Arenas.middle(yard)
		local out = (foot - middle) * Vector3.new(1, 0, 1)
		if out.Magnitude < 1 then
			return nil
		end
		out = out.Unit
		local at = Rules.seat(random:NextNumber(), random:NextNumber(), random:NextNumber())
		return foot + out:Cross(Vector3.yAxis) * at.X + Vector3.yAxis * at.Y + out * (at.Z - 8)
	end
	return function(camera)
		for _ = 1, if #stands > 0 then TRIES else 0 do
			local at = seat()
			local seen = at and select(2, camera:WorldToViewportPoint(at))
			if at and seen then
				local size = math.min((at - camera.CFrame.Position).Magnitude * FLASH_SHARE, FLASH_MOST)
				flash.Size = NumberSequence.new({ point(0, size), point(1, size * 0.4) })
				spot.WorldPosition = at
				flash:Emit(1)
				return
			end
		end
	end
end

type Weld = {
	arm: BasePart,
	head: Attachment,
	spot: Attachment,
	arc: Beam,
	emitters: { ParticleEmitter },
	light: PointLight,
	isOn: boolean,
	left: number,
}

local function newWeld(arm: BasePart): Weld
	local head, spot = Instance.new("Attachment"), Instance.new("Attachment")
	head.Name, spot.Name = "WeldHead", "Weld"
	head.Position = arm.Size * Rules.WELD
	head.Parent, spot.Parent = arm, arm
	-- The head stops some studs short of the mech, so an arc jumps over to its armor.
	local arc = Instance.new("Beam")
	arc.Attachment0, arc.Attachment1 = head, spot
	arc.Color = ColorSequence.new(Color3.fromRGB(205, 228, 255))
	arc.Brightness, arc.LightEmission, arc.LightInfluence = 6, 1, 0
	arc.Width0, arc.Width1, arc.FaceCamera, arc.Segments = 0.7, 1.4, true, 6
	arc.Transparency = NumberSequence.new(0.1)
	arc.Enabled = false
	arc.Parent = head
	local core = emitter(spot, "Core", FxImages.Flare)
	core.LightEmission, core.LightInfluence, core.Brightness = 1, 0, 8
	core.Color = ColorSequence.new(Color3.fromRGB(190, 220, 255))
	core.Size = NumberSequence.new({ point(0, 18), point(1, 8) })
	core.Transparency = NumberSequence.new({ point(0, 0), point(1, 1) })
	core.Lifetime, core.Rate, core.Speed = NumberRange.new(0.05, 0.1), 24, NumberRange.new(0)
	core.LockedToPart = true
	local sparks = emitter(spot, "Sparks", FxImages.Needle)
	sparks.LightEmission, sparks.LightInfluence, sparks.Brightness = 1, 0, 7
	sparks.Color = ColorSequence.new(Color3.fromRGB(255, 214, 140), Color3.fromRGB(255, 120, 30))
	sparks.Size = NumberSequence.new({ point(0, 6), point(1, 2) })
	sparks.Transparency = NumberSequence.new({ point(0, 0), point(0.7, 0.1), point(1, 1) })
	sparks.Orientation = Enum.ParticleOrientation.VelocityParallel
	sparks.Rotation = NumberRange.new(90)
	sparks.EmissionDirection = Enum.NormalId.Back
	sparks.SpreadAngle = Vector2.new(50, 50)
	sparks.Lifetime, sparks.Rate, sparks.Speed = NumberRange.new(0.6, 1.3), 90, NumberRange.new(25, 70)
	sparks.Acceleration = Vector3.new(0, -60, 0)
	local smoke = emitter(spot, "Smoke", SMOKE)
	smoke.Color = ColorSequence.new(Color3.fromRGB(190, 196, 205))
	smoke.LightInfluence = 1
	smoke.Size = NumberSequence.new({ point(0, 4), point(1, 22) })
	smoke.Transparency = NumberSequence.new({ point(0, 1), point(0.15, 0.75), point(1, 1) })
	smoke.Lifetime, smoke.Rate, smoke.Speed = NumberRange.new(1.5, 2.6), 5, NumberRange.new(5, 9)
	smoke.EmissionDirection = Enum.NormalId.Top
	smoke.SpreadAngle = Vector2.new(12, 12)
	local light = Instance.new("PointLight")
	light.Color, light.Range, light.Enabled = Color3.fromRGB(180, 210, 255), 60, false
	light.Parent = spot
	return {
		arm = arm,
		head = head,
		spot = spot,
		arc = arc,
		emitters = { core, sparks, smoke },
		light = light,
		isOn = false,
		left = 0,
	}
end

-- Where the arm's head points at the mech's armor, a different spot each time. Its back points out of the armor, where the sparks fly.
-- Nothing if there is only air, such as between two legs.
local function armorAt(weld: Weld): CFrame?
	local mechs = workspace:FindFirstChild("Mechs")
	if not mechs then
		return nil
	end
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Include
	params.FilterDescendantsInstances = { mechs }
	local aim = weld.arm.CFrame * CFrame.Angles(random:NextNumber(-0.35, 0.35), random:NextNumber(-0.35, 0.35), 0)
	local hit = workspace:Raycast(weld.head.WorldPosition, aim.LookVector * WELD_REACH, params)
	return if hit then CFrame.lookAlong(hit.Position + hit.Normal * 0.5, -hit.Normal) else nil
end

-- The arms that reached their mech weld on it for a moment, stop and go on.
local function welding(): (camera: Camera, seconds: number, isSmall: boolean, isStill: boolean) -> ()
	local welds: { [BasePart]: Weld } = {}
	return function(camera, seconds, isSmall, isStill)
		local near: { BasePart } = {}
		for _, arm in if isStill then {} else CollectionService:GetTagged("ServiceArm") do
			if
				arm:IsA("BasePart")
				and arm:GetAttribute("Works") == true
				and (arm.Position - camera.CFrame.Position).Magnitude < WELD_NEAR
			then
				table.insert(near, arm)
			end
		end
		table.sort(near, function(a: BasePart, b: BasePart)
			local eye = camera.CFrame.Position
			return (a.Position - eye).Magnitude < (b.Position - eye).Magnitude
		end)
		for arm, weld in welds do
			local index = table.find(near, arm)
			if not index or index > WELDS then
				weld.head:Destroy()
				weld.spot:Destroy()
				welds[arm] = nil
			end
		end
		for index = 1, math.min(#near, WELDS) do
			local arm = near[index]
			local weld = welds[arm] or newWeld(arm)
			welds[arm] = weld
			weld.left -= seconds
			if weld.left <= 0 then
				local armor = if weld.isOn then nil else armorAt(weld)
				weld.isOn = armor ~= nil
				if armor then
					weld.spot.WorldCFrame = armor
				end
				weld.left = within(if weld.isOn then WELD_ON else WELD_OFF)
				for _, item in weld.emitters do
					item.Enabled = weld.isOn
				end
				weld.arc.Enabled = weld.isOn
				weld.light.Enabled = weld.isOn and not isSmall
			end
			if weld.isOn then
				weld.light.Brightness = random:NextNumber(2, 7)
				weld.arc.CurveSize0, weld.arc.CurveSize1 = random:NextNumber(-4, 4), random:NextNumber(-4, 4)
			end
		end
	end
end

-- Specks that float in the sunlight around the camera while it is in a bay.
local function motes(yard: Model): (camera: Camera, isSmall: boolean, isStill: boolean) -> ()
	local room = Instance.new("Part")
	room.Name = "SunDust"
	room.Size = Vector3.new(70, 30, 70)
	room.Transparency = 1
	room.Anchored = true
	room.CanCollide, room.CanQuery, room.CanTouch, room.CastShadow = false, false, false, false
	local specks = emitter(room, "Specks", FxImages.Glow)
	specks.LightEmission, specks.LightInfluence, specks.Brightness = 0.6, 0.4, 2
	specks.Color = ColorSequence.new(Color3.fromRGB(255, 240, 214))
	specks.Size = NumberSequence.new(0.34)
	specks.Transparency = NumberSequence.new({ point(0, 1), point(0.25, 0.35), point(0.75, 0.45), point(1, 1) })
	specks.Lifetime = NumberRange.new(5, 9)
	specks.Speed = NumberRange.new(0.3, 1.2)
	specks.SpreadAngle = Vector2.new(180, 180)
	specks.Shape = Enum.ParticleEmitterShape.Box
	specks.ShapeInOut = Enum.ParticleEmitterShapeInOut.Outward
	specks.ShapeStyle = Enum.ParticleEmitterShapeStyle.Volume
	room.Parent = workspace
	return function(camera, isSmall, isStill)
		local middle = yard:GetAttribute("HangarMiddle")
		local eye, focus = camera.CFrame.Position, camera.Focus.Position
		local isIn = false
		if typeof(middle) == "Vector3" and not isStill then
			isIn = IndoorLight.isGiantView(eye - middle, focus - middle)
		end
		specks.Enabled = isIn
		if isIn then
			specks.Rate = if isSmall then PHONE_MOTES else MOTES
			room.CFrame = CFrame.new(eye + camera.CFrame.LookVector * 32)
		end
	end
end

function WorldLife.start()
	local yard = assert(workspace:WaitForChild("SoloYard", math.huge)) :: Model
	local blow, flash, weld, float = dust(yard), flashes(yard), welding(), motes(yard)
	local dustDue, flashDue, lookDue = 0, 0, 0
	RunService.Heartbeat:Connect(function(seconds)
		local camera = workspace.CurrentCamera
		if not camera then
			return
		end
		local isSmall, isStill = isPhone(), GuiService.ReducedMotionEnabled
		lookDue += seconds
		if lookDue >= 0.05 then
			weld(camera, lookDue, isSmall, isStill)
			float(camera, isSmall, isStill)
			lookDue = 0
		end
		if isStill then
			return
		end
		-- At most one of each a frame: an emitter has one place at a time, and a late frame doesn't get more to do.
		dustDue = math.min(dustDue + seconds * (if isSmall then PHONE_LOOKS else LOOKS), 2)
		if dustDue >= 1 then
			dustDue -= 1
			blow(camera, isSmall)
		end
		flashDue = math.min(flashDue + seconds * (if isSmall then PHONE_FLASHES else FLASHES), 2)
		if flashDue >= 1 then
			flashDue -= 1
			flash(camera)
		end
	end)
end

return WorldLife
