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
local MechSize = require(Shared:WaitForChild("MechSize"))

local GameSounds = {}

-- Each sound varies this much in pitch, so that repeats don't sound like a machine.
local VARY = 0.04
-- A loop that nobody asked for in this many seconds fades out, so none goes on after its mech is gone.
local KEPT = 0.25
-- Seconds a loop takes to come and go, and one that goes on in the background of a whole place.
local FADE, SLOW_FADE = 0.15, 1.5
-- Seconds a sound takes to die away when it is cut off.
local CUT = 0.1
-- One sound only counts as farther than another by steps of this many studs, so that a mech that slowly walks away
-- doesn't lose its shots.
local STEP = 100
-- While a warning plays, everything else drops by 6 dB. Seconds it takes to drop and to come back.
local QUIET, DOWN, UP = 10 ^ (-6 / 20), 0.05, 0.4
-- A warning that repeats only quiets the rest the first time: again once it wasn't heard for this many seconds.
local ROW = 5

-- What plays one take, at a place in the world if it has one.
type Voice = { spot: Attachment?, sound: Sound, volume: number, far: number, fading: Tween? }
type Loop = { at: Vector3?, share: number, askedAt: number, now: number, voice: Voice? }

local voices: { [string]: { Voice } } = {}
local lastVoice: { [string]: number } = {}
local playedAt: { [string]: number } = {}
local quietUntil = 0
local loops: { [string]: { [any]: Loop } } = {}
-- Voices of loops that ended, for the next one.
local idle: { [string]: { Voice } } = {}
-- Mechs and guns that are gone leave these by themselves.
local lastHits = setmetatable({} :: { [Instance]: { at: number, damage: number } }, { __mode = "k" })
-- A shot and where it lands count for themselves, so that a launcher's blast has its voice right after the shot.
local firedAt = setmetatable({} :: { [any]: number }, { __mode = "k" })
local landedAt = setmetatable({} :: { [any]: number }, { __mode = "k" })
-- When a shot of each mech's machine guns was last heard, and how many since then weren't.
local rattles = setmetatable({} :: { [Instance]: { at: number, missed: number } }, { __mode = "k" })
local random = Random.new()

local function group(name: string, parent: Instance): SoundGroup
	local found = parent:FindFirstChild(name)
	if found and found:IsA("SoundGroup") then
		return found
	end
	local new = Instance.new("SoundGroup")
	new.Name = name
	new.Volume = 1
	new.Parent = parent
	return new
end

-- The player's volume in Roblox's own menu covers these. The group "Game" is for a slider of our own.
local function allGroup(): SoundGroup
	return group("Game", SoundService)
end

-- Silences every sound of the game, or brings them back. For a film that has its own.
function GameSounds.hush(isOn: boolean)
	allGroup().Volume = if isOn then 0 else 1
end

-- Everything but the warnings is in here, so that it can be quieter under one.
local function restGroup(): SoundGroup
	return group("Rest", allGroup())
end

local function newVoice(name: string, take: GameSound.Take): Voice
	local entry = GameSound.list[name]
	local sound = Instance.new("Sound")
	sound.Name = name
	sound.SoundId = `rbxassetid://{take.asset}`
	sound.Looped = entry.loops == true
	sound.SoundGroup = if entry.warns then allGroup() else restGroup()
	local spot: Attachment? = nil
	if entry.farthest then
		local made = Instance.new("Attachment")
		made.Name = `Sound{name}`
		made.Parent = workspace.Terrain
		spot = made
		sound.RollOffMode = Enum.RollOffMode.InverseTapered
		sound.RollOffMinDistance = entry.near or GameSound.NEAR
		sound.RollOffMaxDistance = entry.farthest
	end
	sound.Parent = spot or SoundService
	return { spot = spot, sound = sound, volume = take.volume, far = 0 }
end

-- Whether a sound has a file. Until then, what played before it can stay.
function GameSounds.has(name: string): boolean
	local entry = GameSound.list[name]
	local take = entry and entry.takes[1]
	return take ~= nil and take.asset ~= 0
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

local function isInReach(name: string, at: Vector3?): boolean
	local farthest, camera = GameSound.list[name].farthest, workspace.CurrentCamera
	if not farthest then
		return true
	end
	return at ~= nil and camera ~= nil and (at - camera.CFrame.Position).Magnitude <= farthest
end

-- How many steps a sound at `at` is beyond where it is at full volume. A sound without a place is never far.
local function farness(name: string, at: Vector3?): number
	local entry, camera = GameSound.list[name], workspace.CurrentCamera
	if not entry.farthest or not at or not camera then
		return 0
	end
	local beyond = (at - camera.CFrame.Position).Magnitude - (entry.near or GameSound.NEAR)
	return math.max(math.floor(beyond / STEP), 0)
end

-- The number of the voice for a new sound that is `far` away, in turn from the one after the last: the first free one,
-- or else the first that is farther than the new sound, or else the first that is just as far. Nil if all are nearer.
local function pickVoice(name: string, far: number): number?
	local entry, list = GameSound.list[name], voices[name] or {}
	local count, last = math.max(entry.most, #entry.takes), lastVoice[name] or 0
	local farther: number?, same: number? = nil, nil
	for offset = 0, count - 1 do
		local index = (last + offset) % count + 1
		local voice = list[index]
		if not voice or not voice.sound.Playing then
			return index
		end
		if voice.far > far then
			farther = farther or index
		elseif voice.far == far then
			same = same or index
		end
	end
	return farther or same
end

-- The camera of a giant mech hangs far behind it, past where its own steps and engines are heard. So what comes from
-- the mech that the camera follows is heard from as near as it looks, and everything else as if the camera hung as far
-- back as behind a usual mech. Else a gun could hit a giant mech from where its pilot doesn't hear it.
local function heardFrom(at: Vector3?): Vector3?
	local camera = workspace.CurrentCamera
	local root = camera and camera.CameraSubject
	local mech = root and root.Parent
	if not at or not camera or not root or not mech or not root:IsA("BasePart") then
		return at
	end
	local size = mech:GetAttribute("Size")
	if type(size) ~= "number" then
		return at
	end
	local from, looks = camera.CFrame.Position, MechSize.looksAway(mech, 1)
	if (at - root.Position).Magnitude <= size then
		return from:Lerp(at, looks)
	end
	local away = (at - from).Magnitude
	return from:Lerp(at, math.max(1 - MechSize.pulledBack(camera) / math.max(away, 1), looks))
end

-- Plays a sound once, at a place in the world if it has one. `share` is how loud it is next to its usual volume. Returns
-- whether the sound has a file, also when it is too far away to hear.
function GameSounds.play(name: string, at: Vector3?, share: number?): boolean
	if not GameSounds.has(name) then
		return false
	end
	at = heardFrom(at)
	local entry, now = GameSound.list[name], os.clock()
	if not isInReach(name, at) or (entry.gap and now - (playedAt[name] or -math.huge) < entry.gap) then
		return true
	end
	local far = farness(name, at)
	local index = pickVoice(name, far)
	if not index then
		return true
	end
	local since = now - (playedAt[name] or -math.huge)
	playedAt[name], lastVoice[name] = now, index
	local voice = voiceAt(name, index)
	voice.far = far
	if voice.spot and at then
		voice.spot.WorldPosition = at
	end
	if voice.fading then
		voice.fading:Cancel()
		voice.fading = nil
	end
	local sound = voice.sound
	sound:Stop()
	sound.Volume = voice.volume * (share or 1)
	sound.PlaybackSpeed = 1 + random:NextNumber(-VARY, VARY)
	sound:Play()
	if entry.warns and since >= ROW then
		quietUntil = math.max(quietUntil, now + sound.TimeLength)
	end
	return true
end

-- Cuts a sound off, such as when the player skips what it belongs to.
function GameSounds.stop(name: string)
	for _, voice in voices[name] or {} do
		if voice.fading then
			voice.fading:Cancel()
		end
		local fading = TweenService:Create(voice.sound, TweenInfo.new(CUT), { Volume = 0 })
		voice.fading = fading
		fading:Play()
	end
end

-- Keeps a loop going. Call it again and again, at least 10 times a second, and it fades out by itself after the last
-- time. `key` tells one source of the sound from the next, such as the mech.
function GameSounds.keep(name: string, key: any, at: Vector3?, share: number?)
	if not GameSounds.has(name) then
		return
	end
	at = heardFrom(at)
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
				made.sound.PlaybackSpeed = 1 + random:NextNumber(-VARY, VARY)
				made.sound:Play()
			end
			if voice and loop.now <= 0 then
				voice.sound:Stop()
				idle[name] = idle[name] or {}
				table.insert(idle[name], voice)
				loop.voice = nil
			elseif voice then
				if voice.spot and loop.at then
					voice.spot.WorldPosition = loop.at
				end
				voice.sound.Volume = voice.volume * loop.now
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

-- Call when a shot of `damage` from the gun `id` lands on the armor of `mech`. If nobody knows which mech, pass the gun.
function GameSounds.hit(mech: Instance, at: Vector3, damage: number, id: string)
	local now, last = os.clock(), lastHits[mech]
	if last and not GameSound.isHeard(damage, now - last.at, last.damage) then
		return
	end
	lastHits[mech] = { at = now, damage = damage }
	local name = GameSound.armor(id)
	GameSounds.voiced(if GameSounds.has(name) then name else "Hit", id, mech, true, at, GameSound.hit(damage))
end

-- A shot of a machine gun. All those of one mech are heard as one gun that fires fast.
local function rattle(gun: BasePart)
	local mech, now = gun.Parent or gun, os.clock()
	local last = rattles[mech]
	if last and now - last.at < GameSound.TOGETHER then
		last.missed += 1
		return
	end
	rattles[mech] = { at = now, missed = 0 }
	-- What was missed at the end of an earlier burst doesn't count.
	local missed = if last and now - last.at < 2 * GameSound.TOGETHER then last.missed else 0
	GameSounds.voiced("MachineGun", gun.Name, gun, false, gun.Position, GameSound.together(missed))
end

-- Makes the rest quieter while a warning plays, and brings it back after.
local function duck(seconds: number)
	local rest, down = restGroup(), os.clock() < quietUntil
	local goal = if down then QUIET else 1
	local change = (1 - QUIET) * seconds / (if down then DOWN else UP)
	rest.Volume += math.clamp(goal - rest.Volume, -change, change)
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
			table.insert(if GameSound.isVoice(name) then rare else common, voice.sound)
		end
	end
	ContentProvider:PreloadAsync(common)
	ContentProvider:PreloadAsync(rare)
end

function GameSounds.start()
	-- Loads the files before the first shot.
	task.spawn(preload)
	RunService.Heartbeat:Connect(function(seconds: number)
		runLoops(seconds)
		duck(seconds)
	end)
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
					if name == "MachineGun" then
						rattle(gun)
					else
						GameSounds.voiced(name, gun.Name, gun, false, gun.Position)
					end
				end
			end
		end)
	end
end

return GameSounds
