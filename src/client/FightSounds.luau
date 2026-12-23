--!strict
-- Plays the shots of guns, and the hits on armor that `Hits` reports. What they sound like is in `Shared.FightSound`.
local ContentProvider = game:GetService("ContentProvider")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local SoundService = game:GetService("SoundService")
local TweenService = game:GetService("TweenService")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local Barrel = require(Shared:WaitForChild("Barrel"))
local FightSound = require(Shared:WaitForChild("FightSound"))

local FightSounds = {}

-- Full volume up to this many studs from the camera. A pilot's camera is at most 320 studs from their own mech.
local NEAR = 320
-- Each shot varies this much in pitch, so that repeats don't sound like a machine.
local VARY = 0.04
-- An "Exponential" tween halves ten times. This makes it lose two thirds in one `fade`, like the mix Justin heard.
local HALVES = 10 * math.log(2)

type Playing = { layer: FightSound.Layer, sound: Sound, fading: Tween? }
-- One place in the world that plays one take. `shot` tells a delayed layer whether its shot is still the last one.
type Voice = { spot: Attachment, playing: { Playing }, shot: number }
local voices: { [FightSound.Name]: { Voice } } = {}
local nextVoice: { [FightSound.Name]: number } = {}
-- Mechs that are gone leave this by themselves.
local lastHits = setmetatable({} :: { [Model]: { at: number, damage: number } }, { __mode = "k" })
local random = Random.new()

-- The player's volume in Roblox's own menu covers these. The group is for a slider of our own.
local function group(): SoundGroup
	local found = SoundService:FindFirstChild("Fight")
	if found and found:IsA("SoundGroup") then
		return found
	end
	local new = Instance.new("SoundGroup")
	new.Name = "Fight"
	new.Parent = SoundService
	return new
end

local function newVoice(name: FightSound.Name, take: { FightSound.Layer }, farthest: number): Voice
	local spot = Instance.new("Attachment")
	spot.Name = `Fight{name}`
	spot.Parent = workspace.Terrain
	local playing: { Playing } = {}
	for _, layer in take do
		if layer.asset == 0 then
			continue
		end
		local sound = Instance.new("Sound")
		sound.SoundId = `rbxassetid://{layer.asset}`
		sound.RollOffMode = Enum.RollOffMode.InverseTapered
		sound.RollOffMinDistance = NEAR
		sound.RollOffMaxDistance = farthest
		sound.SoundGroup = group()
		sound.Parent = spot
		table.insert(playing, { layer = layer, sound = sound })
	end
	return { spot = spot, playing = playing, shot = 0 }
end

local function start(each: Playing, share: number, pitch: number)
	local layer, sound = each.layer, each.sound
	sound.Volume = layer.volume * share
	sound.PlaybackSpeed = (layer.speed or 1) * pitch
	-- `Play` starts from here.
	sound.TimePosition = layer.skip or 0
	sound:Play()
	if layer.hold and layer.fade then
		local out = Enum.EasingDirection.Out
		local info = TweenInfo.new(layer.fade * HALVES, Enum.EasingStyle.Exponential, out, 0, false, layer.hold)
		local fading = TweenService:Create(sound, info, { Volume = 0 })
		each.fading = fading
		fading:Play()
	end
end

-- Plays a sound at a place in the world. `share` is how loud it is next to its usual volume.
function FightSounds.play(name: FightSound.Name, at: Vector3, share: number)
	local camera, list = workspace.CurrentCamera, voices[name]
	if not camera or not list or (at - camera.CFrame.Position).Magnitude > FightSound.list[name].farthest then
		return
	end
	local index = (nextVoice[name] or 0) % #list + 1
	nextVoice[name] = index
	local voice = list[index]
	voice.shot += 1
	local shot = voice.shot
	voice.spot.WorldPosition = at
	local pitch = 1 + random:NextNumber(-VARY, VARY)
	for _, each in voice.playing do
		if each.fading then
			each.fading:Cancel()
			each.fading = nil
		end
		each.sound:Stop()
		local delay = each.layer.delay
		if delay then
			task.delay(delay, function()
				if voice.shot == shot then
					start(each, share, pitch)
				end
			end)
		else
			start(each, share, pitch)
		end
	end
end

-- Call when a shot of `damage` lands on the armor of `mech`.
function FightSounds.hit(mech: Model, at: Vector3, damage: number)
	local now, last = os.clock(), lastHits[mech]
	if last and not FightSound.isHeard(damage, now - last.at, last.damage) then
		return
	end
	lastHits[mech] = { at = now, damage = damage }
	FightSounds.play("Hit", at, FightSound.hit(damage))
end

function FightSounds.start()
	local sounds: { Instance } = {}
	for name, entry in FightSound.list do
		local list: { Voice } = {}
		for index = 1, entry.most do
			local voice = newVoice(name, entry.takes[(index - 1) % #entry.takes + 1], entry.farthest)
			for _, each in voice.playing do
				table.insert(sounds, each.sound)
			end
			table.insert(list, voice)
		end
		voices[name] = list
	end
	-- Loads the files before the first shot.
	task.spawn(function()
		ContentProvider:PreloadAsync(sounds)
	end)
	local shown = assert(ReplicatedStorage:WaitForChild("Shots", math.huge))
	if shown:IsA("UnreliableRemoteEvent") then
		shown.OnClientEvent:Connect(function(shots: { Barrel.Shot })
			-- A railgun's shot that goes on through a part it broke is one shot.
			local fired: { [BasePart]: true } = {}
			for _, shot in shots do
				local gun = shot.gun
				local name = gun and FightSound.of(gun.Name)
				if gun and name and not fired[gun] then
					fired[gun] = true
					FightSounds.play(name, gun.Position, 1)
				end
			end
		end)
	end
end

return FightSounds
