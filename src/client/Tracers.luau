--!strict
-- Draws the shots in the air: a white-hot head that pulls a thin tail of its color from the barrel to where the shot
-- ends, and for the big ones a line of smoke that stays behind. `Shared.ShotFx` has the look of each gun. Every shot
-- shows for at least one picture, however slow the device is.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local Barrel = require(Shared:WaitForChild("Barrel"))
local EffectColor = require(Shared:WaitForChild("EffectColor"))
local FxImages = require(Shared:WaitForChild("FxImages"))
local ShotFx = require(Shared:WaitForChild("ShotFx"))
local Bursts = require(script.Parent:WaitForChild("Bursts"))

local Tracers = {}

-- A shot of a gun that isn't in this player's world.
local PLAIN = "JunkMachineGun"
-- How many shots are in the air at once, at most, and how many of them the player's own mech or all others together can
-- have. So the player always sees their own shots, and the ones that come at them.
local MOST, MOST_OF_ONE_SIDE = 150, 100
-- Nothing is drawn while the game is minimized. After this many seconds without a picture, new shots don't show, so
-- they can't pile up.
local STOPPED = 2
-- Strips that no shot used for this many seconds go away.
local IDLE = 10
-- A shot is never thinner than this share of its distance to the camera, which is about a pixel and a half.
local THINNEST = 0.002
-- The front of the head, and the glow around it, in widths of the shot. The glow is this see-through.
local NOSE, GLOW_WIDE, GLOW_CLEAR = 2.5, 6, 0.25
-- The line of smoke: how wide it starts and ends, in studs, how see-through it starts, and its color.
local SMOKE_FROM, SMOKE_TO, SMOKE_CLEAR, SMOKE = 3, 9, 0.45, Color3.fromRGB(150, 141, 132)

-- The strips run from the end of the tail over the shoulder of the head to its tip.
type Strips = {
	spots: { Attachment },
	core: { Beam },
	glow: Beam,
	smoke: Beam,
}
type Flying = {
	strips: Strips,
	from: Vector3,
	way: Vector3,
	distance: number,
	bolt: ShotFx.Bolt,
	-- Seconds since its first picture.
	age: number?,
	isLight: boolean,
	isOwn: boolean,
}

local flying: { [Flying]: true } = {}
-- The strips that wait for the next shot, and since when. The ones that wait longest are first.
local free: { { strips: Strips, since: number } } = {}
-- How many shots are in the air, of the player's own mech and of all others.
local counts: { [boolean]: number } = { [true] = 0, [false] = 0 }
local drawnAt = os.clock()

local function rgb(color: { number }): Color3
	return Color3.fromRGB(color[1], color[2], color[3])
end

local function strip(from: Attachment, to: Attachment): Beam
	local beam = Instance.new("Beam")
	beam.Attachment0, beam.Attachment1 = from, to
	beam.FaceCamera = true
	beam.Segments = 1
	beam.Enabled = false
	beam.LightInfluence = 0
	beam.Parent = from
	return beam
end

-- A strip that is thickest in its middle and fades to all sides, instead of ending in straight lines.
local function softStrip(from: Attachment, to: Attachment): Beam
	local beam = strip(from, to)
	beam.Texture = FxImages.Glow or ""
	beam.TextureMode = Enum.TextureMode.Stretch
	beam.TextureLength = 1
	beam.TextureSpeed = 0
	return beam
end

local function newStrips(): Strips
	local spots = {}
	-- The barrel, the end of the tail, the shoulder of the head and its tip.
	for _ = 1, 4 do
		local spot = Instance.new("Attachment")
		spot.Name = "Shot"
		spot.Parent = workspace.Terrain
		table.insert(spots, spot)
	end
	local core = { strip(spots[2], spots[3]), strip(spots[3], spots[4]) }
	for _, beam in core do
		beam.LightEmission = 1
		beam.Transparency = NumberSequence.new(0)
		beam.ZOffset = 0.1
	end
	local glow = softStrip(spots[2], spots[4])
	-- The glow keeps its color in front of a bright sky, where a shot of pure light would disappear.
	glow.LightEmission = 0
	glow.Transparency = NumberSequence.new(GLOW_CLEAR)
	local smoke = softStrip(spots[1], spots[4])
	smoke.LightInfluence = 1
	smoke.Color = ColorSequence.new(SMOKE)
	return { spots = spots, core = core, glow = glow, smoke = smoke }
end

-- Moves a shot to where it is `seconds` later. Returns whether it is over.
local function move(shot: Flying, seconds: number, eye: Vector3): boolean
	local strips, bolt = shot.strips, shot.bolt
	local age = if shot.age then shot.age + seconds else 0
	shot.age = age
	local head, tail = ShotFx.fly(bolt, shot.distance, age)
	local isThere = tail >= shot.distance
	local tip = shot.from + shot.way * head
	local wide = math.max(bolt.wide, (tip - eye).Magnitude * THINNEST)
	strips.spots[2].WorldPosition = shot.from + shot.way * tail
	strips.spots[3].WorldPosition = shot.from + shot.way * math.max(head - wide * NOSE, (head + tail) / 2)
	strips.spots[4].WorldPosition = tip
	local tailStrip, headStrip = strips.core[1], strips.core[2]
	tailStrip.Width0, tailStrip.Width1 = wide * 0.1, wide
	headStrip.Width0, headStrip.Width1 = wide, 0
	tailStrip.Enabled, headStrip.Enabled = not isThere, not isThere
	strips.glow.Width0, strips.glow.Width1 = wide * GLOW_WIDE, wide * GLOW_WIDE
	strips.glow.Enabled = not isThere and not shot.isLight
	local stays = if shot.isLight then nil else bolt.smoke
	if not stays then
		return isThere
	end
	local gone = math.clamp(age / stays, 0, 1)
	local width = SMOKE_FROM + (SMOKE_TO - SMOKE_FROM) * gone
	strips.smoke.Width0, strips.smoke.Width1 = width, width
	strips.smoke.Transparency = NumberSequence.new(SMOKE_CLEAR + (1 - SMOKE_CLEAR) * gone)
	strips.smoke.Enabled = gone < 1
	return isThere and gone >= 1
end

-- Shows these shots, all at once.
function Tracers.show(shots: { Barrel.Shot })
	if os.clock() - drawnAt > STOPPED then
		return
	end
	local own = tostring(Players.LocalPlayer.UserId)
	for _, shot in shots do
		local gun, path = shot.gun, shot.to - shot.from
		local look = if gun then ShotFx.of(gun.Name, gun:GetAttribute(EffectColor.ATTRIBUTE)) else ShotFx.of(PLAIN, nil)
		local bolt = look and look.bolt
		if not look or not bolt or path.Magnitude < 0.05 then
			continue
		end
		local isOwn = gun ~= nil and gun.Parent ~= nil and gun.Parent.Name == own
		if counts[true] + counts[false] >= MOST or counts[isOwn] >= MOST_OF_ONE_SIDE then
			continue
		end
		local last = table.remove(free)
		local strips = if last then last.strips else newStrips()
		for _, beam in strips.core do
			beam.Color = ColorSequence.new(rgb(look.hot))
			beam.Brightness = bolt.bright
		end
		strips.glow.Color = ColorSequence.new(rgb(look.glow))
		strips.spots[1].WorldPosition = shot.from
		local _, isLight = Bursts.seen(shot.from)
		counts[isOwn] += 1
		local one: Flying = {
			strips = strips,
			from = shot.from,
			way = path.Unit,
			distance = path.Magnitude,
			bolt = bolt,
			isLight = isLight,
			isOwn = isOwn,
			age = nil,
		}
		flying[one] = true
	end
end

function Tracers.start()
	RunService.PreRender:Connect(function(seconds)
		drawnAt = os.clock()
		local camera = workspace.CurrentCamera
		local eye = if camera then camera.CFrame.Position else Vector3.zero
		for shot in table.clone(flying) do
			if move(shot, seconds, eye) then
				flying[shot] = nil
				counts[shot.isOwn] -= 1
				table.insert(free, { strips = shot.strips, since = drawnAt })
			end
		end
		-- One in each picture is enough.
		if free[1] and drawnAt - free[1].since > IDLE then
			for _, spot in free[1].strips.spots do
				spot:Destroy()
			end
			table.remove(free, 1)
		end
	end)
end

return Tracers
