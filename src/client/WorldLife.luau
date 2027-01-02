--!strict
-- Keeps the world moving when nobody does: dust that gusts carry over the arena's ground, cameras that flash in the crowd, and sparks where
-- a service arm works on a parked mech. Looks only, on this player's device, and off for players who asked for less motion. The chimneys smoke in `SmallThings`, because a mech can stamp on them.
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
local PlayerSettings = require(script.Parent:WaitForChild("PlayerSettings"))
local Rules = require(Shared:WaitForChild("WorldLife"))

local WorldLife = {}

-- Looks for a place for dust in each second, and how far from the camera they are. Calm places get none, which is about half.
local LOOKS, PHONE_LOOKS = 26, 13
local DUST_NEAR, DUST_FAR, PHONE_DUST_FAR = 240, 1300, 650
-- How far to both sides of the view dust starts, in radians. It drifts in from there.
local ASIDE = math.rad(60)
-- The ground is looked for this far above and below the camera.
local ABOVE, BELOW = 1200, 4000
-- The dust is the ground's color, this much closer to sunlit sand, because dust in the same color can't be seen and white dust looks like
-- steam. Each puff changes the color of the cloud by this much, so a patch of rock doesn't make all of it flicker.
local SAND = Color3.fromRGB(255, 220, 170)
local PALER, BLEND = 0.65, 0.12
-- Flashes a second in the stands, and how large one is as a share of its distance, and at most in studs. The bright
-- core fills only a sixth of the picture.
local FLASHES, PHONE_FLASHES = 9, 4
local FLASH_SHARE, FLASH_MOST = 0.075, 600
-- So many seats are tried for each flash until one is in view.
local TRIES = 8
-- Arms this close to the camera weld, so many at once, and for how many seconds on and off.
local WELD_NEAR, WELDS, WELD_ON, WELD_OFF = 700, 2, NumberRange.new(0.7, 2), NumberRange.new(1.2, 4)
-- An arc jumps this far from the head to the armor, in studs.
local WELD_REACH = 34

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
	local puffs = emitter(spot, "Puffs", FxImages.Dust)
	-- Four gusts of torn wisps on one sheet, and each puff shows one of them.
	puffs.FlipbookLayout = Enum.ParticleFlipbookLayout.Grid2x2
	puffs.FlipbookMode, puffs.FlipbookFramerate = Enum.ParticleFlipbookMode.Loop, NumberRange.new(0)
	puffs.FlipbookStartRandom = true
	puffs.EmissionDirection = Enum.NormalId.Front
	puffs.LightInfluence = 1
	puffs.Lifetime = NumberRange.new(3.5, 6)
	puffs.Transparency = NumberSequence.new({ point(0, 1), point(0.2, 0.42), point(0.6, 0.62), point(1, 1) })
	puffs.Size = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 80, 20),
		NumberSequenceKeypoint.new(0.4, 175, 50),
		NumberSequenceKeypoint.new(1, 265, 75),
	})
	-- Drawn nearer than it is, or the ground cuts its lower edge off in a straight line.
	puffs.ZOffset = 70
	puffs.SpreadAngle = Vector2.new(5, 1)
	-- The wisps always lie level. Turned along the wind they stand up as spikes for a player who looks down the wind.
	puffs.Orientation = Enum.ParticleOrientation.FacingCameraWorldUp
	puffs.Rotation = NumberRange.new(-3, 3)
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
		if not hit or hit.Material == Enum.Material.Water or not Rules.isOpen(hit.Normal, hit.Position.Y - eye.Y) then
			return
		end
		local ground = workspace.Terrain:GetMaterialColor(hit.Material):Lerp(SAND, PALER)
		local now = if color then color:Lerp(ground, BLEND) else ground
		color = now
		puffs.Color = ColorSequence.new(now)
		local along = drift - hit.Normal * drift:Dot(hit.Normal)
		spot.WorldCFrame = CFrame.lookAlong(hit.Position + hit.Normal * 18, along)
		puffs.Speed = NumberRange.new(drift.Magnitude * 0.8, drift.Magnitude * 1.3)
		puffs:Emit(1)
	end
end

-- A camera that flashes in the stands that the player looks at.
local function flashes(yard: Model): (camera: Camera) -> ()
	local spot = attachment("CrowdFlash")
	local flash = emitter(spot, "Flash", FxImages.Flare)
	flash.LightEmission, flash.LightInfluence, flash.Brightness = 1, 0, 6
	flash.Lifetime = NumberRange.new(0.14, 0.26)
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
				-- Drawn nearer than it is, or the rows below it would cut off its lower half.
				flash.ZOffset = size / 2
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
	-- A round ball of light. A star reads as a glint on polished metal.
	local core = emitter(spot, "Core", FxImages.Glow)
	core.LightEmission, core.LightInfluence, core.Brightness = 1, 0, 7
	core.Color = ColorSequence.new(Color3.fromRGB(215, 232, 255))
	core.Size = NumberSequence.new({ point(0, 11), point(1, 7) })
	core.Transparency = NumberSequence.new({ point(0, 0), point(1, 0.6) })
	core.Lifetime, core.Rate, core.Speed = NumberRange.new(0.05, 0.1), 24, NumberRange.new(0)
	core.LockedToPart = true
	-- The blue light around it is what a pilot notices from the other end of the bay.
	local halo = emitter(spot, "Halo", FxImages.Glow)
	halo.LightEmission, halo.LightInfluence, halo.Brightness = 1, 0, 4
	halo.Color = ColorSequence.new(Color3.fromRGB(90, 150, 255))
	halo.Size = NumberSequence.new({ point(0, 52), point(1, 38) })
	halo.Transparency = NumberSequence.new({ point(0, 0.35), point(1, 0.8) })
	halo.Lifetime, halo.Rate, halo.Speed = NumberRange.new(0.06, 0.14), 18, NumberRange.new(0)
	halo.LockedToPart = true
	local sparks = emitter(spot, "Sparks", FxImages.Needle)
	sparks.LightEmission, sparks.LightInfluence, sparks.Brightness = 1, 0, 7
	sparks.Color = ColorSequence.new(Color3.fromRGB(255, 176, 70), Color3.fromRGB(255, 84, 16))
	sparks.Size = NumberSequence.new({ point(0, 9), point(1, 4) })
	sparks.Transparency = NumberSequence.new({ point(0, 0), point(0.7, 0.1), point(1, 1) })
	sparks.Orientation = Enum.ParticleOrientation.VelocityParallel
	sparks.Rotation = NumberRange.new(90)
	sparks.EmissionDirection = Enum.NormalId.Back
	sparks.SpreadAngle = Vector2.new(50, 50)
	sparks.Lifetime, sparks.Rate, sparks.Speed = NumberRange.new(0.9, 1.7), 130, NumberRange.new(20, 60)
	sparks.Acceleration = Vector3.new(0, -75, 0)
	local smoke = emitter(spot, "Smoke", SMOKE)
	smoke.Color = ColorSequence.new(Color3.fromRGB(190, 196, 205))
	smoke.LightInfluence = 1
	smoke.Size = NumberSequence.new({ point(0, 6), point(1, 34) })
	smoke.Transparency = NumberSequence.new({ point(0, 1), point(0.15, 0.6), point(1, 1) })
	smoke.Lifetime, smoke.Rate, smoke.Speed = NumberRange.new(2, 3.4), 7, NumberRange.new(8, 14)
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
		emitters = { core, halo, sparks, smoke },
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

function WorldLife.start()
	local yard = assert(workspace:WaitForChild("SoloYard", math.huge)) :: Model
	local blow, flash, weld = dust(yard), flashes(yard), welding()
	local dustDue, flashDue, lookDue = 0, 0, 0
	RunService.Heartbeat:Connect(function(seconds)
		local camera = workspace.CurrentCamera
		if not camera then
			return
		end
		local isSmall, isStill = isPhone(), GuiService.ReducedMotionEnabled
		local hasFewerFlashes = PlayerSettings.hasFewerFlashes()
		lookDue += seconds
		if lookDue >= 0.05 then
			weld(camera, lookDue, isSmall, isStill or hasFewerFlashes)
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
		if hasFewerFlashes then
			return
		end
		flashDue = math.min(flashDue + seconds * (if isSmall then PHONE_FLASHES else FLASHES), 2)
		if flashDue >= 1 then
			flashDue -= 1
			flash(camera)
		end
	end)
end

return WorldLife
