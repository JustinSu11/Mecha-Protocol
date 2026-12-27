--!strict
-- The best part of a crate, as the real 3D part with its own effects. It shoots up out of the open crate as a bright shape
-- that spins, slams into place and turns into itself with its name. Rays turn behind it. `Shared.Celebration` has the timing.
local GuiService = game:GetService("GuiService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local UserInputService = game:GetService("UserInputService")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local Celebration = require(Shared:WaitForChild("Celebration"))
local FxImages = require(Shared:WaitForChild("FxImages"))
local PartBlock = require(Shared:WaitForChild("PartBlock"))
local Bursts = require(script.Parent:WaitForChild("Bursts"))
local PartAuras = require(script.Parent:WaitForChild("PartAuras"))
local PlayerSettings = require(script.Parent:WaitForChild("PlayerSettings"))
local ShowpiecePlayer = require(script.Parent:WaitForChild("ShowpiecePlayer"))

local CratePrize = {}

-- The part gets as big as it can be within this width and height, in studs, so it looks bigger than the crate it came
-- from. A crate is 12 wide.
CratePrize.WIDE, CratePrize.HIGH = 16, 9
-- It comes out this small, and is whole after this many seconds.
local STARTS, GROWS = 0.35, 0.3
-- How far it draws back and slams forward, in studs, and how much bigger and brighter the light behind it is at that moment.
local PUNCH, FLARE = 3.4, 0.2
-- How clear the shape is before that.
local SHAPE_CLEAR = 0.4
-- It leans toward the player, who looks up at it a little, in radians. So its top still shows. It slams into place this far
-- before its broadest side, and slowly turns past it.
-- How far behind it its light is, in studs, seen from the player.
local LEANS, BEFORE, BEHIND = 0.45, 0.25, 5
-- Phones and players who want less motion get this share of the glints.
local LIGHT_SHARE = 0.5
-- The light behind the part, from back to front: a dark patch that takes the hangar back, a pillar of light and a round glow.
-- How much farther back each is, how wide and high, in studs, and how much of it covers what is behind it, while the part
-- flies and once it is there. A soft round picture is stretched over each, and half of its light is within a tenth of the
-- size. This is how Overwatch 2 shows what is in a box, and Clash Royale. Turning rays, with hard edges or soft ones, looked
-- like a flat sunburst to four blind critics.
type Back = { back: number, wide: number, high: number, flying: number, there: number, dark: number, white: number }
local BACKS: { Back } = {
	{ back = 6, wide = 130, high = 100, flying = 0.6, there = 0.75, dark = 0.88, white = 0 },
	{ back = 3, wide = 44, high = 240, flying = 0.3, there = 0.6, dark = 0, white = 0 },
	{ back = 0, wide = 48, high = 48, flying = 0.25, there = 0.6, dark = 0, white = 0.4 },
}
local SPARKLE = "rbxasset://textures/particles/sparkles_main.dds"
local WHITE = Color3.new(1, 1, 1)

export type Prize = { update: (now: number) -> (), destroy: () -> () }

-- `from` is the place inside the crate and `to` the place above it, both looking away from the player. `room` is how wide the
-- screen is there, in studs, and `lightShare` comes from `Celebration.lightShare`.
function CratePrize.build(
	id: string,
	from: CFrame,
	to: CFrame,
	room: number,
	grade: number,
	color: Color3,
	lightShare: number,
	times: Celebration.Times
): Prize
	local look = Celebration.look(grade)
	local isStill = GuiService.ReducedMotionEnabled
	local isLight = isStill or UserInputService.PreferredInput == Enum.PreferredInput.Touch
	local pale = color:Lerp(WHITE, 0.55)

	local model = Instance.new("Model")
	model.Name = "CratePrize"
	local block = PartBlock.create(id, 1, CFrame.identity)
	block.Anchored = true
	block.Parent = model
	model.PrimaryPart = block
	local size = model:GetExtentsSize()
	-- How far to turn it, so that it looks the widest, and how wide it is then. A long gun shows its side that way, and a
	-- plate its face. A gun has its mount on its left, so it shows its right.
	local broadest, wide = math.atan2(size.Z, size.X), Vector2.new(size.X, size.Z).Magnitude
	local fits = math.min(math.min(CratePrize.WIDE, room) / wide, CratePrize.HIGH / size.Y)
	-- Its own effects count toward its size, so they come after measuring.
	local _ = ShowpiecePlayer.dress(block, isLight) or PartAuras.dress(block, isLight)
	model:ScaleTo(fits)

	-- It flies as a shape of light in the grade's color, with a white edge, and its details show through. Plain white looked
	-- like a part without its texture.
	local shape = Instance.new("Highlight")
	shape.FillColor, shape.FillTransparency = color, SHAPE_CLEAR
	shape.OutlineColor, shape.OutlineTransparency = WHITE, 0
	shape.DepthMode = Enum.HighlightDepthMode.Occluded
	shape.Parent = model

	-- The terrain sits at the middle of the world, so a spot's place in it is also its place in the world.
	local spots: { Attachment } = {}
	local function spot(): Attachment
		local made = Instance.new("Attachment")
		made.Name = "CratePrize"
		made.Parent = workspace.Terrain
		table.insert(spots, made)
		return made
	end
	local backs: { { gui: BillboardGui, picture: ImageLabel, spot: Attachment, look: Back } } = {}
	for at, layer in if look.back > 0 then BACKS else {} do
		local place = spot()
		local gui = Instance.new("BillboardGui")
		gui.LightInfluence = 0
		gui.Enabled = false
		local picture = Instance.new("ImageLabel")
		picture.Size = UDim2.fromScale(1, 1)
		picture.BackgroundTransparency = 1
		picture.Image = FxImages.Glow
		picture.ImageColor3 = color:Lerp(Color3.new(), layer.dark):Lerp(WHITE, layer.white)
		picture.Parent = gui
		gui.Parent = place
		backs[at] = { gui = gui, picture = picture, spot = place, look = layer }
	end

	-- Small lights that flash up on the part itself.
	local glints: ParticleEmitter? = nil
	if look.glints > 0 then
		local emitter = Instance.new("ParticleEmitter")
		emitter.Enabled = false
		emitter.Texture = SPARKLE
		emitter.Color = ColorSequence.new(pale)
		emitter.LightEmission = 1
		emitter.LightInfluence = 0
		emitter.Rate = if isLight then look.glints * LIGHT_SHARE else look.glints
		emitter.Lifetime = NumberRange.new(0.25, 0.5)
		emitter.Speed = NumberRange.new(0)
		emitter.Rotation = NumberRange.new(0, 90)
		emitter.Size = NumberSequence.new({
			NumberSequenceKeypoint.new(0, 0),
			NumberSequenceKeypoint.new(0.5, 1.3),
			NumberSequenceKeypoint.new(1, 0),
		})
		emitter.ZOffset = 3
		emitter.Parent = block
		glints = emitter
	end

	local hasShown = false
	local function update(now: number)
		local since = now - times.burst
		if since < 0 then
			return
		end
		if not model.Parent then
			model.Parent = workspace
		end
		local rise = if isStill then 1 else Celebration.rise(since)
		local place = from.Position:Lerp(to.Position, rise)
		if not isStill then
			place += to:VectorToWorldSpace(Vector3.new(0, 0, PUNCH * Celebration.punch(times, now)))
			model:ScaleTo(fits * (STARTS + (1 - STARTS) * math.min(since / GROWS, 1)))
		end
		local turn = -broadest - BEFORE + (if isStill then 0 else Celebration.spin(times, now))
		block.CFrame = CFrame.new(place) * to.Rotation * CFrame.Angles(LEANS, 0, 0) * CFrame.Angles(0, turn, 0)
		-- Its light is behind it for the player.
		local camera = workspace.CurrentCamera
		local eye = if camera then camera.CFrame.Position else (to * CFrame.new(0, 0, 15)).Position
		local facing = CFrame.lookAt(place, eye)

		local left, edge = Celebration.shape(times, now)
		if now >= times.show and edge > 0 then
			-- White for a moment where it slams, as in fighting games when a hit lands. The white edge stays a little longer.
			shape.FillColor, shape.FillTransparency = WHITE, 1 - 0.8 * left * PlayerSettings.flash(1)
			shape.OutlineTransparency = 1 - edge
		elseif edge <= 0 and shape.Parent then
			shape:Destroy()
		end

		local glow = Celebration.glow(times, now)
		local shown = glow * math.clamp(since / 0.25, 0, 1) * look.back
		-- It lights up with the slam, and settles.
		local there = math.clamp((now - times.show) / 0.05, 0, 1)
		local flare = if now >= times.show and not isStill then FLARE * math.exp(-5 * (now - times.show)) else 0
		for _, it in backs do
			local isDark = it.look.dark > 0
			local share = it.look.flying + (it.look.there - it.look.flying) * there
			-- The dark patch stays the same in every crate. The Contraband gets less light only.
			local covers = shown * share * (if isDark then 1 else lightShare * (1 + PlayerSettings.flash(flare)))
			local grown = if isDark then 1 else 1 + flare
			it.gui.Enabled = covers > 0.01
			it.gui.Size = UDim2.fromScale(it.look.wide * grown, it.look.high * grown)
			it.picture.ImageTransparency = 1 - math.min(covers, 1)
			it.spot.Position = (facing * CFrame.new(0, 0, BEHIND + it.look.back)).Position
		end
		if glints then
			glints.Enabled = now >= times.show and glow > 0.2
		end
		if now >= times.show and not hasShown then
			hasShown = true
			local tint = { color.R * 255, color.G * 255, color.B * 255 }
			Bursts.show(Celebration.shine(grade, tint), facing, 1, nil)
		end
	end
	local function destroy()
		model:Destroy()
		for _, made in spots do
			made:Destroy()
		end
	end
	return { update = update, destroy = destroy }
end

return CratePrize
