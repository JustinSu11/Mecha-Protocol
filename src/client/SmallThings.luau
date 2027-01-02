--!strict
-- Stands up the small things around the wrecks of the arena, such as houses, buses and cranes, and lets mechs crush them. The
-- server only sends a list for each wreck (models/map/wrecks.luau), because thousands of parts that nothing collides with
-- would only cost everyone time. Looks only. How a thing breaks is in `Shared.SmallThings`.
-- Of the eight layers in AGENTS.md the dust has the body, motion, contact, debris and tail. A house that breaks has no bright
-- core and no light.
local CollectionService = game:GetService("CollectionService")
local GuiService = game:GetService("GuiService")
local HttpService = game:GetService("HttpService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")
local Rules = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("SmallThings"))
local WorldRules = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("WorldLife"))
local GameSounds = require(script.Parent:WaitForChild("GameSounds"))
local Nearby = require(script.Parent:WaitForChild("Nearby"))

local SmallThings = {}

local TAG = "SmallThings"
-- The things of a wreck stand while the camera is this close to it, in studs, and go away this much farther out. Phones
-- show fewer.
local NEAR, PHONE_NEAR, STAYS = 3600, 1800, 400
-- How many things one frame may put up.
local BUILDS = 20
-- How many clouds of dust can hang in the air at once. A new one takes the place of the oldest.
local CLOUDS = 6
-- Seconds between two sounds of something that breaks, so a mech in a town doesn't rattle.
local PAUSE = 0.12
-- A mech's size is read again after this many seconds, because parts get shot off.
local SIZE_KEPT = 2
local DUST = Color3.fromRGB(165, 135, 105)
-- What still smokes, and in which color: steel chimneys, furnaces and the coolers of a power plant. Pale, so nobody takes it for a
-- burning mech.
local SMOKES: { [string]: Color3? } = {
	stack_pipe = Color3.fromRGB(196, 192, 188),
	oven = Color3.fromRGB(176, 168, 162),
	cooler = Color3.fromRGB(238, 242, 246),
}

type Piece = { part: BasePart, size: Vector3, middle: Vector3 }
type Built = {
	thing: Rules.Thing,
	pieces: { Piece },
	tall: number,
	falls: boolean,
	isBroken: boolean,
	smoke: ParticleEmitter?,
}
type Site = { things: { Rules.Thing }, folder: Folder?, built: { Built }, done: number }
type Breaking = { built: Built, mech: Vector3, share: number, time: number }

local sites: { [StringValue]: Site } = {}
-- What stands in each square of the arena.
local grid: { [Vector3]: { Built } } = {}
local breaking: { Breaking } = {}
local sizes: { [Model]: { size: Vector3, middle: CFrame, at: number } } = {}
local clouds: { { spot: Attachment, puffs: ParticleEmitter, bits: ParticleEmitter } } = {}
local cloud, heardAt = 0, 0

local function point(when: number, value: number): NumberSequenceKeypoint
	return NumberSequenceKeypoint.new(when, value)
end

local function pose(built: Built, at: CFrame, scale: Vector3)
	for _, piece in built.pieces do
		piece.part.Size = piece.size * scale
		piece.part.CFrame = at * CFrame.new(piece.middle * scale)
	end
end

-- Smoke that rises from the top of a chimney and leans with the wind. It goes out when a mech breaks the chimney.
local function smokeFrom(built: Built, color: Color3)
	local first = built.pieces[1]
	if not first or built.isBroken or GuiService.ReducedMotionEnabled then
		return
	end
	local spot = Instance.new("Attachment")
	spot.Name = "Smoke"
	spot.Parent = first.part
	local top = built.thing.at + built.thing.at.UpVector * built.tall
	spot.WorldCFrame = CFrame.new(top.Position)
	local smoke = Instance.new("ParticleEmitter")
	smoke.Texture = "rbxasset://textures/particles/smoke_main.dds"
	smoke.Color = ColorSequence.new(color)
	smoke.LightInfluence = 1
	smoke.Size = NumberSequence.new({ point(0, 5), point(0.4, 17), point(1, 38) })
	smoke.Transparency = NumberSequence.new({ point(0, 1), point(0.08, 0.45), point(0.5, 0.75), point(1, 1) })
	smoke.Lifetime = NumberRange.new(5, 7)
	smoke.Rate = if UserInputService.PreferredInput == Enum.PreferredInput.Touch then 1.2 else 2.5
	smoke.Speed = NumberRange.new(13, 18)
	smoke.SpreadAngle = Vector2.new(5, 5)
	smoke.Acceleration = WorldRules.drift(workspace.GlobalWind) * 0.12
	smoke.Rotation = NumberRange.new(0, 360)
	smoke.RotSpeed = NumberRange.new(-14, 14)
	smoke.Parent = spot
	built.smoke = smoke
end

local function build(thing: Rules.Thing, templates: Instance, parent: Instance): Built?
	local template = templates:FindFirstChild(thing.piece)
	if not template then
		return nil
	end
	local pieces: { Piece } = {}
	local tall = 0
	for _, original in template:GetChildren() do
		if not original:IsA("BasePart") then
			continue
		end
		local part = original:Clone()
		if part:GetAttribute("Painted") then
			local look = (templates :: any).Looks:FindFirstChild(thing.paint)
			if look then
				look:Clone().Parent = part
			elseif thing.paint and thing.paint:sub(1, 1) == "#" then
				-- The ring of a light mast glows in the color of its place.
				part.Material, part.Color = Enum.Material.Neon, Color3.fromHex(thing.paint)
			end
		end
		tall = math.max(tall, original.Position.Y + original.Size.Y / 2)
		table.insert(pieces, { part = part, size = original.Size, middle = original.Position })
	end
	local built: Built = {
		thing = thing,
		pieces = pieces,
		tall = tall * thing.scale.Y,
		falls = template:GetAttribute("Falls") == true,
		isBroken = not Rules.stands(thing),
		smoke = nil,
	}
	pose(built, thing.at, thing.scale)
	for _, piece in pieces do
		piece.part.Parent = parent
	end
	local color = SMOKES[thing.piece]
	if color then
		smokeFrom(built, color)
	end
	return built
end

local function forget(site: Site)
	for _, built in site.built do
		local cell = Rules.cell(built.thing.at.Position)
		local list = grid[cell]
		local index = list and table.find(list, built)
		if index then
			table.remove(list, index)
		end
	end
	if site.folder then
		site.folder:Destroy()
	end
	site.folder, site.built, site.done = nil, {}, 0
end

-- Puts up a few more things of the wrecks near the camera, and takes away those of the far ones.
local function furnish(templates: Instance)
	local camera = workspace.CurrentCamera
	if not camera then
		return
	end
	local near = if UserInputService.PreferredInput == Enum.PreferredInput.Touch then PHONE_NEAR else NEAR
	local left = BUILDS
	for value, site in sites do
		local model = value.Parent
		if not model or not model:IsA("Model") then
			continue
		end
		local distance = (model:GetPivot().Position - camera.CFrame.Position).Magnitude
		if site.folder and distance > near + STAYS then
			forget(site)
		elseif distance < near and site.done < #site.things and left > 0 then
			local folder = site.folder
			if not folder then
				folder = Instance.new("Folder")
				assert(folder).Name = `{model.Name}SmallThings`
				assert(folder).Parent = workspace
				site.folder = folder
			end
			local last = math.min(site.done + left, #site.things)
			for index = site.done + 1, last do
				local built = build(site.things[index], templates, folder :: Folder)
				if built then
					table.insert(site.built, built)
					local cell = Rules.cell(built.thing.at.Position)
					grid[cell] = grid[cell] or {}
					table.insert(grid[cell], built)
				end
			end
			left -= last - site.done
			site.done = last
		end
	end
end

local function newCloud()
	local spot = Instance.new("Attachment")
	spot.Name = "CrushDust"
	local puffs = Instance.new("ParticleEmitter")
	puffs.Enabled = false
	puffs.Texture = "rbxasset://textures/particles/smoke_main.dds"
	puffs.Color = ColorSequence.new(DUST)
	puffs.LightInfluence = 1
	puffs.Transparency = NumberSequence.new({ point(0, 0.35), point(0.5, 0.7), point(1, 1) })
	puffs.Lifetime = NumberRange.new(1.2, 2.6)
	-- Out along the ground more than up.
	puffs.SpreadAngle = Vector2.new(80, 80)
	puffs.Drag = 3
	puffs.Acceleration = Vector3.new(0, 4, 0)
	puffs.Rotation = NumberRange.new(0, 360)
	puffs.RotSpeed = NumberRange.new(-25, 25)
	puffs.Parent = spot
	local bits = Instance.new("ParticleEmitter")
	bits.Enabled = false
	bits.Texture = "rbxasset://textures/particles/sparkles_main.dds"
	bits.Color = ColorSequence.new(Color3.fromRGB(70, 60, 52))
	bits.Size = NumberSequence.new({ point(0, 2.6), point(1, 1.4) })
	bits.Lifetime = NumberRange.new(0.6, 1.3)
	bits.Speed = NumberRange.new(50, 120)
	bits.SpreadAngle = Vector2.new(70, 70)
	bits.Acceleration = Vector3.new(0, -160, 0)
	bits.Parent = spot
	spot.Parent = workspace.Terrain
	return { spot = spot, puffs = puffs, bits = bits }
end

local function burst(built: Built)
	local wide = 0
	for _, piece in built.pieces do
		wide = math.max(wide, piece.size.X, piece.size.Z)
	end
	cloud = cloud % CLOUDS + 1
	clouds[cloud] = clouds[cloud] or newCloud()
	local it = clouds[cloud]
	it.spot.WorldPosition = built.thing.at.Position + Vector3.yAxis * 3
	it.puffs.Size = NumberSequence.new({ point(0, wide * 0.25), point(1, wide * 0.9) })
	it.puffs.Speed = NumberRange.new(wide * 0.6, wide * 1.5)
	it.puffs:Emit(math.clamp(math.round(wide / 5), 4, 16))
	if UserInputService.PreferredInput ~= Enum.PreferredInput.Touch then
		it.bits:Emit(math.clamp(math.round(wide / 4), 4, 18))
	end
	if os.clock() - heardAt > PAUSE then
		heardAt = os.clock()
		GameSounds.play("PartBreak", built.thing.at.Position, math.clamp(wide / 60, 0.3, 1))
	end
end

local function sizeOf(mech: Model, root: BasePart): (Vector3, CFrame)
	local known = sizes[mech]
	if not known or os.clock() - known.at > SIZE_KEPT then
		local box, size = mech:GetBoundingBox()
		if not known then
			mech.Destroying:Once(function()
				sizes[mech] = nil
			end)
		end
		known = { size = size, middle = root.CFrame:ToObjectSpace(box), at = os.clock() }
		sizes[mech] = known
	end
	return known.size, root.CFrame * known.middle
end

local function tread(mech: Model, root: BasePart, own: string)
	-- On a lift it doesn't walk. A house that breaks would give a cloaked mech away to other players.
	if root.Anchored or mech:GetAttribute("Cloaked") == true and mech.Name ~= own then
		return
	end
	local size, middle = sizeOf(mech, root)
	local height = mech:GetAttribute("Height")
	local bottom = if typeof(height) == "number" then root.Position.Y - height else middle.Position.Y - size.Y / 2
	for _, cell in Rules.cells(middle, size) do
		for _, built in grid[cell] or {} do
			if not built.isBroken and Rules.isUnder(built.thing, built.tall, middle, size, bottom) then
				built.isBroken = true
				if built.smoke then
					built.smoke.Enabled = false
				end
				local isStill = GuiService.ReducedMotionEnabled
				local time = if isStill then 0 elseif built.falls then Rules.FALL_TIME else Rules.STAMP_TIME
				table.insert(breaking, { built = built, mech = middle.Position, share = 0, time = time })
				if not isStill then
					burst(built)
				end
			end
		end
	end
end

local function animate(seconds: number)
	for index = #breaking, 1, -1 do
		local it = breaking[index]
		it.share = if it.time > 0 then math.min(it.share + seconds / it.time, 1) else 1
		pose(it.built, Rules.broken(it.built.thing, it.built.falls, it.mech, it.share))
		if it.share >= 1 then
			table.remove(breaking, index)
		end
	end
end

function SmallThings.start()
	-- A place without the new arena has none.
	local templates = ReplicatedStorage:WaitForChild("SmallThings", math.huge) :: Instance
	local function add(value: Instance)
		local model = value.Parent
		if
			not value:IsA("StringValue")
			or not model
			or not model:IsA("Model")
			or not value:IsDescendantOf(workspace)
		then
			return
		end
		local things = {}
		local entries: { Rules.Entry } = HttpService:JSONDecode(value.Value)
		for _, entry in entries do
			table.insert(things, Rules.read(entry, model:GetPivot()))
		end
		sites[value] = { things = things, built = {}, done = 0 }
	end
	CollectionService:GetInstanceAddedSignal(TAG):Connect(add)
	CollectionService:GetInstanceRemovedSignal(TAG):Connect(function(value)
		local site = sites[value :: StringValue]
		if site then
			forget(site)
			sites[value :: StringValue] = nil
		end
	end)
	for _, value in CollectionService:GetTagged(TAG) do
		add(value)
	end
	local own = tostring(Players.LocalPlayer.UserId)
	RunService.Heartbeat:Connect(function(seconds)
		furnish(templates)
		animate(seconds)
	end)
	Nearby.animate(function(mech, root)
		tread(mech, root, own)
	end)
end

return SmallThings
