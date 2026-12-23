--!strict
-- Plays the sounds of the game: once at a place in the world, once in the player's ears, or as a loop for as long as
-- something goes on. What each one is, is in `Shared.GameSound`. A sound without an uploaded file stays silent. This
-- also plays every gun's shot. The buttons and windows have `UiSounds`.
local ContentProvider = game:GetService("ContentProvider")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local SoundService = game:GetService("SoundService")
local TweenService = game:GetService("TweenService")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local Barrel = require(Shared:WaitForChild("Barrel"))
local GameSound = require(Shared:WaitForChild("GameSound"))

local GameSounds = {}

-- Each sound varies this much in pitch, so that repeats don't sound like a machine.
local VARY = 0.04
-- An "Exponential" tween halves ten times. This makes it lose two thirds in one `fade`, like the mix Justin heard.
local HALVES = 10 * math.log(2)
-- A loop that nobody asked for in this many seconds fades out, so none goes on after its mech is gone.
local KEPT = 0.25
-- Seconds a loop takes to come and go, and one that goes on in the background of a whole place.
local FADE, SLOW_FADE = 0.15, 1.5
-- Seconds a sound takes to die away when it is cut off.
local CUT = 0.1

type Playing = { layer: GameSound.Layer, sound: Sound, fading: Tween? }
-- What plays one take, at a place in the world if it has one. `shot` tells a delayed layer whether its shot is still the
-- last one.
type Voice = { spot: Attachment?, playing: { Playing }, shot: number }
type Loop = { at: Vector3?, share: number, askedAt: number, now: number, voice: Voice? }

local voices: { [string]: { Voice } } = {}
local nextVoice: { [string]: number } = {}
local playedAt: { [string]: number } = {}
local loops: { [string]: { [any]: Loop } } = {}
-- Voices of loops that ended, for the next one.
local idle: { [string]: { Voice } } = {}
-- Mechs and guns that are gone leave these by themselves.
local lastHits = setmetatable({} :: { [Model]: { at: number, damage: number } }, { __mode = "k" })
-- A shot and where it lands count for themselves, so that a launcher's blast has its voice right after the shot.
local firedAt = setmetatable({} :: { [any]: number }, { __mode = "k" })
local landedAt = setmetatable({} :: { [any]: number }, { __mode = "k" })
local random = Random.new()

-- The player's volume in Roblox's own menu covers these. The group is for a slider of our own.
local function group(): SoundGroup
	local found = SoundService:FindFirstChild("Game")
	if found and found:IsA("SoundGroup") then
		return found
	end
	local new = Instance.new("SoundGroup")
	new.Name = "Game"
	new.Parent = SoundService
	return new
end

local function newVoice(name: string, take: { GameSound.Layer }): Voice
	local entry = GameSound.list[name]
	local spot: Attachment? = nil
	if entry.farthest then
		local made = Instance.new("Attachment")
		made.Name = `Sound{name}`
		made.Parent = workspace.Terrain
		spot = made
	end
	local playing: { Playing } = {}
	for _, layer in take do
		if layer.asset == 0 then
			continue
		end
		local sound = Instance.new("Sound")
		sound.Name = name
		sound.SoundId = `rbxassetid://{layer.asset}`
		sound.Looped = entry.loops == true
		if entry.farthest then
			sound.RollOffMode = Enum.RollOffMode.InverseTapered
			sound.RollOffMinDistance = entry.near or GameSound.NEAR
			sound.RollOffMaxDistance = entry.farthest
		end
		sound.SoundGroup = group()
		sound.Parent = spot or SoundService
		table.insert(playing, { layer = layer, sound = sound })
	end
	return { spot = spot, playing = playing, shot = 0 }
end

-- Whether a sound has a file. Until then, what played before it can stay.
function GameSounds.has(name: string): boolean
	local entry = GameSound.list[name]
	local take = entry and entry.takes[1]
	return take ~= nil and take[1] ~= nil and take[1].asset ~= 0
end

-- The voice number `index` of a sound. Each one is made when it is first needed.
local function voiceAt(name: string, index: number): Voice
	local list = voices[name] or {}
	voices[name] = list
	local takes = GameSound.list[name].takes
	local voice = list[index] or newVoice(name, takes[(index - 1) % #takes + 1])
	list[index] = voice
	return voice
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

local function isInReach(name: string, at: Vector3?): boolean
	local farthest, camera = GameSound.list[name].farthest, workspace.CurrentCamera
	if not farthest then
		return true
	end
	return at ~= nil and camera ~= nil and (at - camera.CFrame.Position).Magnitude <= farthest
end

-- Plays a sound once, at a place in the world if it has one. `share` is how loud it is next to its usual volume. Returns
-- whether the sound has a file, also when it is too far away to hear.
function GameSounds.play(name: string, at: Vector3?, share: number?): boolean
	if not GameSounds.has(name) then
		return false
	end
	local entry, now = GameSound.list[name], os.clock()
	if not isInReach(name, at) or (entry.gap and now - (playedAt[name] or -math.huge) < entry.gap) then
		return true
	end
	playedAt[name] = now
	local index = (nextVoice[name] or 0) % math.max(entry.most, #entry.takes) + 1
	nextVoice[name] = index
	local voice = voiceAt(name, index)
	voice.shot += 1
	local shot = voice.shot
	if voice.spot and at then
		voice.spot.WorldPosition = at
	end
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
					start(each, share or 1, pitch)
				end
			end)
		else
			start(each, share or 1, pitch)
		end
	end
	return true
end

-- Cuts a sound off, such as when the player skips what it belongs to.
function GameSounds.stop(name: string)
	for _, voice in voices[name] or {} do
		voice.shot += 1
		for _, each in voice.playing do
			local fading = TweenService:Create(each.sound, TweenInfo.new(CUT), { Volume = 0 })
			if each.fading then
				each.fading:Cancel()
			end
			each.fading = fading
			fading:Play()
		end
	end
end

-- Keeps a loop going. Call it again and again, at least 10 times a second, and it fades out by itself after the last
-- time. `key` tells one source of the sound from the next, such as the mech.
function GameSounds.keep(name: string, key: any, at: Vector3?, share: number?)
	if not GameSounds.has(name) then
		return
	end
	local list = loops[name] or {}
	loops[name] = list
	local loop = list[key]
	if loop then
		loop.at, loop.share, loop.askedAt = at, share or 1, os.clock()
	else
		list[key] = { at = at, share = share or 1, askedAt = os.clock(), now = 0, voice = nil }
	end
end

-- The loops of one name that play now: the closest ones, up to `most`.
local function closest(name: string, list: { [any]: Loop }, now: number): { [Loop]: true }
	local wanted: { Loop } = {}
	for _, loop in list do
		if now - loop.askedAt <= KEPT and loop.share > 0 and isInReach(name, loop.at) then
			table.insert(wanted, loop)
		end
	end
	local most, camera = GameSound.list[name].most, workspace.CurrentCamera
	if #wanted > most and camera then
		local from = camera.CFrame.Position
		table.sort(wanted, function(a: Loop, b: Loop)
			return (a.at and (a.at - from).Magnitude or 0) < (b.at and (b.at - from).Magnitude or 0)
		end)
	end
	local chosen: { [Loop]: true } = {}
	for index = 1, math.min(#wanted, most) do
		chosen[wanted[index]] = true
	end
	return chosen
end

local function runLoops(seconds: number)
	local now = os.clock()
	for name, list in loops do
		local chosen = closest(name, list, now)
		local change = seconds / (if GameSound.list[name].slow then SLOW_FADE else FADE)
		for key, loop in table.clone(list) do
			local goal = if chosen[loop] then loop.share else 0
			loop.now += math.clamp(goal - loop.now, -change, change)
			local voice = loop.voice
			if loop.now > 0 and not voice then
				local free = table.remove(idle[name] or {})
				local made = free or newVoice(name, GameSound.list[name].takes[1])
				loop.voice, voice = made, made
				for _, each in made.playing do
					each.sound.PlaybackSpeed = 1 + random:NextNumber(-VARY, VARY)
					each.sound:Play()
				end
			end
			if voice and loop.now <= 0 then
				for _, each in voice.playing do
					each.sound:Stop()
				end
				idle[name] = idle[name] or {}
				table.insert(idle[name], voice)
				loop.voice = nil
			elseif voice then
				if voice.spot and loop.at then
					voice.spot.WorldPosition = loop.at
				end
				for _, each in voice.playing do
					each.sound.Volume = each.layer.volume * loop.now
				end
			end
			if loop.now <= 0 and now - loop.askedAt > KEPT then
				list[key] = nil
			end
		end
	end
end

-- Plays the sound of a part, with the voice of its set on top. `key` is what makes the sound, such as the gun, so that
-- a fast one has its voice only now and then.
function GameSounds.voiced(name: string, id: string, key: any, isHit: boolean, at: Vector3, share: number?)
	local voice, now, loud = GameSound.voice(id, isHit), os.clock(), share or 1
	local voicedAt = if isHit then landedAt else firedAt
	local spoken = voicedAt[key]
	if not voice or not GameSounds.has(voice) or (spoken and now - spoken < GameSound.VOICE_GAP) then
		GameSounds.play(name, at, loud)
		return
	end
	voicedAt[key] = now
	local down, over = GameSound.shares(name)
	GameSounds.play(name, at, loud * down)
	GameSounds.play(voice, at, loud * over)
end

-- Call when a shot of `damage` from the gun `id` lands on the armor of `mech`.
function GameSounds.hit(mech: Model, at: Vector3, damage: number, id: string)
	local now, last = os.clock(), lastHits[mech]
	if last and not GameSound.isHeard(damage, now - last.at, last.damage) then
		return
	end
	lastHits[mech] = { at = now, damage = damage }
	GameSounds.voiced(GameSound.armor(id), id, mech, true, at, GameSound.hit(damage))
end

local function preload()
	-- The voices of the rare sets come last, because most players never meet them.
	local common: { Instance }, rare: { Instance } = {}, {}
	for name, entry in GameSound.list do
		if not GameSounds.has(name) then
			continue
		end
		for index, take in entry.takes do
			local voice: Voice
			if entry.loops then
				voice = newVoice(name, take)
				idle[name] = idle[name] or {}
				table.insert(idle[name], voice)
			else
				voice = voiceAt(name, index)
			end
			for _, each in voice.playing do
				table.insert(if GameSound.isVoice(name) then rare else common, each.sound)
			end
		end
	end
	ContentProvider:PreloadAsync(common)
	ContentProvider:PreloadAsync(rare)
end

function GameSounds.start()
	-- Loads the files before the first shot.
	task.spawn(preload)
	RunService.Heartbeat:Connect(runLoops)
	local shown = assert(ReplicatedStorage:WaitForChild("Shots", math.huge))
	if shown:IsA("UnreliableRemoteEvent") then
		shown.OnClientEvent:Connect(function(shots: { Barrel.Shot })
			-- All pellets of a scattergun are one shot, and so is a railgun's that goes on through a part it broke.
			local fired: { [BasePart]: true } = {}
			for _, shot in shots do
				local gun = shot.gun
				local name = gun and GameSound.fire(gun.Name)
				if gun and name and not fired[gun] then
					fired[gun] = true
					GameSounds.voiced(name, gun.Name, gun, false, gun.Position)
				end
			end
		end)
	end
end

return GameSounds
