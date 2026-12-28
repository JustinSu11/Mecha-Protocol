--!strict
-- Shows the current between the rails of the railguns around this player, and the beam of their shots. What each gun
-- looks like is in `Shared.RailFx`.
local GuiService = game:GetService("GuiService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local Barrel = require(Shared:WaitForChild("Barrel"))
local Detail = require(Shared:WaitForChild("Detail"))
local MechSize = require(Shared:WaitForChild("MechSize"))
local EffectColor = require(Shared:WaitForChild("EffectColor"))
local FxImages = require(Shared:WaitForChild("FxImages"))
local RailFx = require(Shared:WaitForChild("RailFx"))
local Vfx = require(Shared:WaitForChild("Vfx"))
local Bursts = require(script.Parent:WaitForChild("Bursts"))
local WorkingParts = require(script.Parent:WaitForChild("WorkingParts"))

local Rails = {}

-- Seconds between two looks at which guns are close enough.
local CHECK_EVERY = 0.25
-- An arc is a line of this many straight pieces.
local PIECES = 4
local ARC_WIDE = 0.24
-- How see-through it is. Justin asked on 2026-12-22 to tone the effects on the parts down a little.
local ARC_CLEAR = 0.45
-- The thread around the beam: studs between two of its corners, how far it turns there, and how far out it is.
local THREAD_STEP, THREAD_TURN, THREAD_OUT = 2, 0.9, 2.2
-- The glow of the beam from its middle to its edge: how wide each strip of it is, as a share of `look.wide`, and how
-- see-through it starts. The last one is dark, so that the beam stands out from a bright sky.
local GLOWS = { { 1.8, 0 }, { 3.2, 0.1 }, { 6, 0 } }
local DARK = 3
-- These strips are soft on both sides. They show a slice this thin out of the middle of a round glow.
local SLICE = 0.01
-- The beam fades over about this many studs at both ends, instead of ending in a straight line. A short one has a third
-- left. Roblox reads how see-through a beam is only at the ends of its segments, so a fade takes whole segments.
local FADES, SEGMENTS = 14, 60
local WHITE = Color3.new(1, 1, 1)

type Arc = { spots: { Attachment } }
type Current = { holder: BasePart, arcs: { Arc }, strength: string }
local shown: { [BasePart]: Current } = {}
local random = Random.new()

local function rgb(color: { number }): Color3
	return Color3.fromRGB(color[1], color[2], color[3])
end

local function strip(from: Attachment, to: Attachment, color: Color3, width: number, glows: boolean): Beam
	local made = Instance.new("Beam")
	made.Attachment0, made.Attachment1 = from, to
	made.Width0, made.Width1 = width, width
	made.FaceCamera = true
	made.Segments = 1
	made.Color = ColorSequence.new(color)
	made.LightInfluence = 0
	-- What adds its light to a bright sky turns white there. The rest keeps its color.
	made.LightEmission = if glows then 1 else 0
	made.Transparency = NumberSequence.new(0)
	made.Parent = from
	return made
end

-- A strip that fades to both of its sides, and not to its ends.
local function softStrip(from: Attachment, to: Attachment, color: Color3, width: number): Beam
	local made = strip(from, to, color, width, false)
	made.Texture = FxImages.Glow or ""
	made.TextureMode = Enum.TextureMode.Stretch
	made.TextureLength = SLICE
	made.TextureSpeed = 0
	made:SetTextureOffset(0.5)
	return made
end

-- What a gun looks like in the color that its owner gave its effects.
local function lookOf(gun: BasePart): RailFx.Look?
	return RailFx.of(gun.Name, gun:GetAttribute(EffectColor.ATTRIBUTE))
end

-- The model of a gun turns toward what it aims at, and the current goes with it.
local function holderOf(block: BasePart): BasePart?
	local skin = block:FindFirstChild("Skin")
	return if skin and skin:IsA("Model") then skin.PrimaryPart else nil
end

local function stop(block: BasePart)
	local current = shown[block]
	if current then
		shown[block] = nil
		for _, arc in current.arcs do
			for _, spot in arc.spots do
				spot:Destroy()
			end
		end
	end
end

local function start(block: BasePart, holder: BasePart, strength: string)
	local look = assert(lookOf(block), "Current on something that is no railgun")
	local arcs: { Arc } = {}
	for index = 1, if strength == "Full" then look.arcs else look.arcsLight do
		local spots: { Attachment } = {}
		for _ = 0, PIECES do
			local spot = Instance.new("Attachment")
			spot.Name = "RailArc"
			spot.Parent = holder
			table.insert(spots, spot)
		end
		-- Every other arc is white-hot, so they don't melt into one color.
		local color = rgb(if index % 2 == 0 then look.hot else look.color)
		for piece = 1, PIECES do
			strip(spots[piece], spots[piece + 1], color, ARC_WIDE, true).Transparency = NumberSequence.new(ARC_CLEAR)
		end
		table.insert(arcs, { spots = spots })
	end
	shown[block] = { holder = holder, arcs = arcs, strength = strength }
end

-- Lets an arc jump to another place between the rails. The front of a gun is its negative Z.
local function jump(arc: Arc)
	local first = random:NextNumber(RailFx.GAP_FROM, RailFx.GAP_TO)
	local last = math.clamp(first + random:NextNumber(-RailFx.SKEW, RailFx.SKEW), RailFx.GAP_FROM, RailFx.GAP_TO)
	for index, spot in arc.spots do
		local share = (index - 1) / PIECES
		local isEnd = index == 1 or index == #arc.spots
		local stray = if isEnd then 0 else RailFx.STRAY
		spot.Position = Vector3.new(
			random:NextNumber(-stray, stray),
			RailFx.GAP_HALF * (1 - 2 * share),
			-(first + (last - first) * share) + random:NextNumber(-stray, stray)
		)
	end
end

type Near = { block: BasePart, holder: BasePart, distance: number, strength: string }
local function refresh(mechs: Instance)
	local camera = workspace.CurrentCamera
	if not camera then
		return
	end
	local isPhone = UserInputService.PreferredInput == Enum.PreferredInput.Touch
	local near: { Near } = {}
	for _, mech in mechs:GetChildren() do
		local root = if mech:IsA("Model") then mech.PrimaryPart else nil
		if not root or mech:GetAttribute("Cloaked") == true then
			continue
		end
		local distance = (root.Position - camera.CFrame.Position).Magnitude
		for _, block in WorkingParts.of(mech) do
			local holder = if block:IsA("BasePart") and RailFx.looks[block.Name] then holderOf(block) else nil
			if holder and block:IsA("BasePart") then
				local was = shown[block]
				local strength = Detail.wake(
					MechSize.looksAway(mech, distance),
					isPhone,
					GuiService.ReducedMotionEnabled,
					if was then was.strength else nil
				)
				if strength then
					table.insert(near, { block = block, holder = holder, distance = distance, strength = strength })
				end
			end
		end
	end
	table.sort(near, function(a: Near, b: Near): boolean
		return a.distance < b.distance
	end)
	local wanted: { [BasePart]: Near } = {}
	for index = 1, math.min(#near, if isPhone then RailFx.MOST_GUNS_LIGHT else RailFx.MOST_GUNS) do
		wanted[near[index].block] = near[index]
	end
	for block, current in table.clone(shown) do
		local want = wanted[block]
		if not want or want.holder ~= current.holder or want.strength ~= current.strength then
			stop(block)
		end
	end
	for block, want in wanted do
		if not shown[block] then
			start(block, want.holder, want.strength)
		end
	end
end

local function spotAt(position: Vector3): Attachment
	local spot = Instance.new("Attachment")
	spot.Name = "RailShot"
	-- The terrain sits at the middle of the world, so this is where the spot is in the world too.
	spot.Position = position
	spot.Parent = workspace.Terrain
	return spot
end

-- The beam of one shot, from the muzzle to where it ended. The thread around it only shows up close.
local function beam(look: RailFx.Look, from: Vector3, to: Vector3, isLight: boolean)
	local spots: { Attachment } = {}
	-- Each piece of the beam has a white core and the strips of its glow. The first and the last one fade.
	local pieces: { { core: Beam, glows: { Beam }, isFirst: boolean, isLast: boolean } } = {}
	local threads: { Beam } = {}
	local length = (to - from).Magnitude
	local sections = Barrel.sections(length)
	-- The share of a piece that fades.
	local share = math.ceil(math.min(FADES, length / 3) / (length / sections) * SEGMENTS) / SEGMENTS
	for index = 1, sections + 1 do
		table.insert(spots, spotAt(from:Lerp(to, (index - 1) / sections)))
		if index == 1 then
			continue
		end
		local before, after = spots[index - 1], spots[index]
		local core = strip(before, after, WHITE, look.wide / 3, true)
		core.ZOffset = 0.1
		core.Segments = SEGMENTS
		local glows = {}
		for order, glow in GLOWS do
			local color = if order >= DARK then look.dark else look.color
			local made = softStrip(before, after, rgb(color), look.wide * glow[1])
			made.ZOffset = -0.1 * order
			made.Segments = SEGMENTS
			table.insert(glows, made)
		end
		table.insert(pieces, { core = core, glows = glows, isFirst = index == 2, isLast = index == sections + 1 })
	end
	if look.winds and not isLight then
		local frame = CFrame.lookAt(from, to)
		local before: Attachment? = nil
		for step = 0, math.floor(math.min(RailFx.THREAD, (to - from).Magnitude) / THREAD_STEP) do
			local turn = step * THREAD_TURN
			local spot = spotAt(
				frame * Vector3.new(math.cos(turn) * THREAD_OUT, math.sin(turn) * THREAD_OUT, -step * THREAD_STEP)
			)
			table.insert(spots, spot)
			if before then
				table.insert(threads, strip(before, spot, rgb(look.hot), ARC_WIDE, true))
			end
			before = spot
		end
	end
	local shownAt = os.clock()
	local age = 0
	-- Every beam is drawn at least once, however slow the device is.
	repeat
		RunService.PreRender:Wait()
		age = os.clock() - shownAt
		local coreAge = math.min(age / RailFx.CORE_LASTS, 1)
		local glowAge = math.min(age / RailFx.GLOW_LASTS, 1)
		for _, piece in pieces do
			local function fading(clear: number): NumberSequence
				return NumberSequence.new({
					NumberSequenceKeypoint.new(0, if piece.isFirst then 1 else clear),
					NumberSequenceKeypoint.new(share, clear),
					NumberSequenceKeypoint.new(1 - share, clear),
					NumberSequenceKeypoint.new(1, if piece.isLast then 1 else clear),
				})
			end
			local thin = look.wide / 3 * (1 - 0.7 * coreAge)
			piece.core.Width0, piece.core.Width1 = thin, thin
			piece.core.Transparency = fading(coreAge ^ 2)
			for order, glow in GLOWS do
				local each, width = piece.glows[order], look.wide * glow[1] * (1 - 0.6 * glowAge)
				each.Width0, each.Width1 = width, width
				each.Transparency = fading(glow[2] + (1 - glow[2]) * glowAge ^ 2)
			end
		end
		for _, each in threads do
			each.Transparency = NumberSequence.new(glowAge)
		end
	until glowAge >= 1
	for _, spot in spots do
		spot:Destroy()
	end
end

-- One ring of pushed air around the beam. A ring only shows from its front, so each one is there twice.
local function ring(look: RailFx.Look, at: Vector3, way: Vector3, order: number)
	local layer: Vfx.Layer =
		{ layer = 5, kind = "Ring", at = 0.03 * order, lasts = 0.4, color = look.hot, from = 4, to = 9 + order * 2 }
	for _, facing in { way, -way } do
		Bursts.show({ layers = { layer }, skipped = {} }, CFrame.lookAlong(at, facing), 1)
	end
end

-- Shows the beam of a shot of `gun`. Returns false for any other gun.
function Rails.fire(gun: BasePart, from: Vector3, to: Vector3): boolean
	local look = lookOf(gun)
	local way = to - from
	if not look or way.Magnitude < 0.05 then
		return false
	end
	local camera = workspace.CurrentCamera
	local isPhone = UserInputService.PreferredInput == Enum.PreferredInput.Touch
	local distance = if camera then (from - camera.CFrame.Position).Magnitude else math.huge
	if gun.Parent then
		distance = MechSize.looksAway(gun.Parent, distance)
	end
	local isLight = Detail.wake(distance, isPhone, GuiService.ReducedMotionEnabled, nil) ~= "Full"
	task.spawn(beam, look, from, to, isLight)
	if not isLight then
		for order = 1, look.rings do
			local along = order * RailFx.RING_GAP
			if along < way.Magnitude then
				ring(look, from + way.Unit * along, way.Unit, order)
			end
		end
	end
	return true
end

function Rails.start()
	local mechs = assert(workspace:WaitForChild("Mechs", math.huge))
	local sinceCheck, sinceJump = 0, 0
	RunService.Heartbeat:Connect(function(passed)
		sinceCheck += passed
		sinceJump += passed
		if sinceCheck >= CHECK_EVERY then
			sinceCheck = 0
			refresh(mechs)
		end
		if sinceJump >= RailFx.ARC_EVERY then
			sinceJump = 0
			for block, current in table.clone(shown) do
				local mech = block.Parent
				-- A cloak can't wait for the next look, and neither can a gun that breaks off.
				if not mech or mech.Parent ~= mechs or mech:GetAttribute("Cloaked") == true then
					stop(block)
					continue
				end
				-- A gun in the way of the aim turns see-through (src/client/ClearAim.luau), and its current with it.
				local hidden = current.holder.LocalTransparencyModifier
				for _, arc in current.arcs do
					jump(arc)
					for _, spot in arc.spots do
						local piece = spot:FindFirstChildWhichIsA("Beam")
						if piece then
							piece.LocalTransparencyModifier = hidden
						end
					end
				end
			end
		end
	end)
end

return Rails
