--!strict
-- What the game sounds like, without any Roblox objects: how far each sound is heard, how many of it play at once, and
-- which one a gun, a hit or a crate makes. `SoundFiles` has our own recordings. The sounds of buttons and windows are
-- in `UiSound`. `src/client/GameSounds.luau` plays all of this.
-- Justin picks the sounds by ear. Every number is Claude's choice.
local Grades = require("./Grades")
local Pace = require("./Pace")
local Parts = require("./Parts")
local Sets = require("./Sets")
local SoundFiles = require("./SoundFiles")

local GameSound = {}

-- One recording. `asset` is the uploaded file, and 0 stays silent.
export type Take = { asset: number, volume: number }
-- Where and how often a sound is heard.
type Reach = {
	-- From how far it is heard, in studs. A gun's sound carries farther than any gun with it shoots (see `CARRIES`), so a
	-- pilot hears whatever can hit them. Without it, the sound has no place in the world and only this player hears it.
	farthest: number?,
	-- Full volume up to this many studs from the camera. Without it, `NEAR`.
	near: number?,
	-- How many of them play at once. One more cuts off one that isn't nearer to the camera, and isn't played if all are
	-- nearer. For a loop, only the closest play.
	most: number,
	-- The least seconds between two of them, so that ten parts that break at once aren't ten times as loud.
	gap: number?,
	loops: boolean?,
	-- For a loop in the background of a whole place, which comes and goes slowly.
	slow: boolean?,
	-- A warning to this player. Everything else is quieter while it plays.
	warns: boolean?,
}
export type Sound = Reach & {
	-- They take turns, so that a fast gun doesn't repeat one recording.
	takes: { Take },
}

-- A pilot's camera is at most 320 studs from their own mech, so their own guns are always at full volume.
GameSound.NEAR = 320

local REACH: { [string]: Reach } = {
	-- Guns
	Railgun = { farthest = 3500, most = 4 },
	Cannon = { farthest = 2000, most = 4 },
	MachineGun = { farthest = 1200, most = 12 },
	Scattergun = { farthest = 500, most = 4 },
	Flak = { farthest = 2500, most = 8 },
	Launcher = { farthest = 1500, most = 8 },
	Mortar = { farthest = 2500, most = 4 },
	Missile = { farthest = 2200, most = 6 },
	MissileLock = { farthest = 500, most = 2, gap = 0.3 },
	Seeker = { farthest = 900, most = 9 },
	Drone = { farthest = 1000, most = 9 },
	RepairBeam = { farthest = 600, most = 2, loops = true },
	Punch = { farthest = 500, most = 4, gap = 0.05 },
	-- Hits and blasts
	Hit = { farthest = 1000, most = 8 },
	HeavyHit = { farthest = 1500, most = 4 },
	CannonHit = { farthest = 2000, most = 4 },
	CannonGround = { farthest = 2000, most = 4 },
	RailgunHit = { farthest = 2000, most = 4 },
	Blade = { farthest = 600, most = 3, gap = 0.1 },
	Ram = { farthest = 1000, most = 3, gap = 0.2 },
	Burst = { farthest = 1500, most = 8, gap = 0.05 },
	-- Only for whoever stands close to where it lands.
	MortarFall = { farthest = 450, most = 2, gap = 0.3 },
	MortarBurst = { farthest = 2850, most = 4, gap = 0.05 },
	FlakBurst = { farthest = 3000, most = 8, gap = 0.05 },
	ShieldHit = { farthest = 800, most = 4, gap = 0.08 },
	ShieldBreak = { farthest = 1500, most = 3 },
	ShieldUp = { farthest = 500, most = 2 },
	PartBreak = { farthest = 1200, most = 3, gap = 0.12 },
	Explode = { farthest = 3500, most = 4 },
	Blink = { farthest = 1200, most = 3 },
	Emp = { farthest = 1500, most = 3 },
	-- Heard from closer than a blink, or the sound would give the mech away from as far.
	CloakOn = { farthest = 500, near = 150, most = 3 },
	CloakOff = { farthest = 500, near = 150, most = 3 },
	Jammed = { farthest = 500, most = 4 },
	Repair = { farthest = 400, most = 2, loops = true },
	LowPower = { most = 1, warns = true },
	HitMark = { most = 2, gap = 0.08 },
	Spotted = { most = 1 },
	HitSelf = { most = 3, gap = 0.16 },
	PartLost = { most = 1, gap = 0.3 },
	EnergyEmpty = { most = 1, gap = 0.5 },
	BoostEmpty = { most = 1 },
	AbilityReady = { most = 1 },
	DomeHit = { farthest = 1500, most = 3, gap = 0.1 },
	-- Movement. A step is loud next to the mech and not across the arena.
	Step = { farthest = 700, near = 150, most = 8 },
	Land = { farthest = 900, near = 200, most = 4, gap = 0.1 },
	Jump = { farthest = 600, near = 200, most = 4 },
	ThrustStart = { farthest = 900, near = 200, most = 4 },
	Thrust = { farthest = 900, near = 200, most = 4, loops = true },
	Hover = { farthest = 400, near = 150, most = 3, loops = true },
	Wheels = { farthest = 400, near = 150, most = 3, loops = true },
	Tracks = { farthest = 500, near = 150, most = 3, loops = true },
	Skate = { farthest = 500, near = 150, most = 3, loops = true },
	-- The match
	Countdown = { most = 1 },
	DoorShut = { most = 1 },
	Lift = { most = 1, loops = true },
	FightStart = { most = 1 },
	Kill = { most = 1 },
	Wrecked = { most = 1 },
	Win = { most = 1 },
	Lose = { most = 1 },
	Arena = { most = 1, loops = true, slow = true },
	Creak = { farthest = 1500, most = 1 },
	-- The hangar and the builder
	Hangar = { most = 1, loops = true, slow = true },
	PlugIn = { farthest = 300, near = 120, most = 3 },
	Unplug = { farthest = 300, near = 120, most = 3 },
	Travel = { most = 1 },
	Place = { most = 3, gap = 0.03 },
	Remove = { most = 2, gap = 0.03 },
	Turn = { most = 2, gap = 0.03 },
	Paint = { most = 1 },
	-- Crates and rewards
	CrateLand = { most = 1 },
	CrateRattle = { most = 1 },
	CrateOpen1 = { most = 1 },
	CrateOpen2 = { most = 1 },
	CrateOpen3 = { most = 1 },
	CrateOpen4 = { most = 1 },
	Reveal = { most = 3 },
	Fuse = { most = 1 },
	Reward = { most = 1, gap = 0.5 },
	LevelUp = { most = 1 },
	-- Alerts and emotes
	Alert = { most = 1, gap = 0.5 },
	AlertRare = { most = 1 },
	Invite = { most = 1, gap = 0.5 },
	Announce = { most = 1 },
	Emote = { most = 1 },
	SquadUp = { farthest = 120, near = 15, most = 2 },
	Dance = { most = 1, loops = true },
	-- Three moments of Forbidden-Grade parts. The first two play on top of the normal sound.
	DragonEmp = { farthest = 1500, most = 2 },
	WolfBlink = { farthest = 1200, most = 2 },
	MirrorBreak = { farthest = 1500, most = 2 },
}

-- The sets of Extinction-Grade and above have a voice of their own: "IceAgeFire" and "IceAgeHit" for Ice Age. The weapons
-- of a set share it, and it plays on top of the normal sound.
GameSound.VOICES_FROM = 10
local VOICE_FIRE: Reach = { farthest = 1500, most = 3 }
local VOICE_HIT: Reach = { farthest = 1000, most = 3 }
-- By the name of the set.
local voices: { [string]: string } = {}
-- The EMP and the blink with a scene of their own have a sound of their own instead, and so does the mirror shield.
local OWN: { [string]: string } = { ForbiddenEmp2 = "DragonEmp", ForbiddenBlink2 = "WolfBlink" }
GameSound.MIRROR = "ForbiddenShield2"
for _, set in Sets.list do
	if set.grade >= GameSound.VOICES_FROM then
		local voice = string.gsub(set.name, "%W", "")
		voices[set.name] = voice
		REACH[`{voice}Fire`], REACH[`{voice}Hit`] = VOICE_FIRE, VOICE_HIT
	end
end

local FIRES: { [string]: string } = {
	Railgun = "Railgun",
	Cannon = "Cannon",
	MachineGun = "MachineGun",
	Scattergun = "Scattergun",
	Flak = "Flak",
	Launcher = "Launcher",
	Mortar = "Mortar",
	Missile = "Missile",
	Seeker = "Seeker",
	Drone = "Drone",
}

-- The sound of a gun's shot, by the ID of the part. An arm is heard when it swings, and a repair beam hums while it is on.
function GameSound.fire(id: string): string?
	return FIRES[Parts.jobs[id] or ""]
end

-- A gun's sound carries this many times as far as the gun can be from the camera of whoever it hits, because the sound
-- has faded to nothing at `farthest`. The camera is up to `NEAR` behind their mech.
local CARRIES = 1.25
for id, part in Parts.list do
	local gun = part.gun
	if gun then
		local reach = REACH[GameSound.fire(id) or if gun.mend then "RepairBeam" else "Punch"]
		reach.farthest = math.max(reach.farthest or 0, CARRIES * (gun.range + GameSound.NEAR))
	end
end
-- Whoever hears a cannon fire also hears it hit.
REACH.CannonHit.farthest, REACH.CannonGround.farthest = REACH.Cannon.farthest, REACH.Cannon.farthest

GameSound.list = {} :: { [string]: Sound }
for name, reach in REACH do
	local takes: { Take } = {}
	for _, file in SoundFiles[name] or {} do
		table.insert(takes, { asset = file[1], volume = file[2] })
	end
	GameSound.list[name] = {
		takes = takes,
		farthest = reach.farthest,
		near = reach.near,
		most = reach.most,
		gap = reach.gap,
		loops = reach.loops,
		slow = reach.slow,
		warns = reach.warns,
	}
end

-- The least time between two hits on one mech, in seconds, so that four machine guns don't become one long rattle.
GameSound.HIT_GAP = 0.08
-- A hit as hard as a Junk-Grade cannon's plays at full volume. The quietest and the loudest hit, next to that one.
local FULL_HIT, QUIETEST, LOUDEST = 224, 0.25, 1.25

-- How loud a hit of `damage` is.
function GameSound.hit(damage: number): number
	return math.clamp(math.sqrt(damage / FULL_HIT), QUIETEST, LOUDEST)
end

-- How loud two mechs are that crash into each other. The hardest crash plays at full volume.
local FULL_CLASH = 200
function GameSound.clash(damage: number): number
	return math.clamp(math.sqrt(damage / FULL_CLASH), 0.2, 1)
end

-- Whether a hit of `damage` is heard on a mech whose last one was `since` seconds ago. A harder one always is.
function GameSound.isHeard(damage: number, since: number, last: number): boolean
	return since >= GameSound.HIT_GAP or damage > last
end

-- What lands on armor with a sound of its own instead of the ring of a bullet. A railgun shoots energy.
local LANDS: { [string]: string } = {
	Cannon = "CannonHit",
	Railgun = "RailgunHit",
	Missile = "HeavyHit",
	Fist = "HeavyHit",
}

-- Shots of one mech that come faster than this, in seconds, blur into an echo. So only one of them is heard, and it is
-- louder for the ones in between. Four machine guns fire 10 times a second, so each of their shots is heard.
GameSound.TOGETHER = 0.06
local LOUDEST_TOGETHER = 1.4

-- How loud a shot is that stands for itself and the `missed` ones before it.
function GameSound.together(missed: number): number
	return math.min(math.sqrt(1 + missed), LOUDEST_TOGETHER)
end

-- The sound of its shot on armor.
function GameSound.armor(id: string): string
	return LANDS[Parts.jobs[id] or ""] or "Hit"
end

-- Everything that terrain can be made of. A slope that is a part of rock sounds like the ground, too. All else on the map
-- is scrap, so it sounds like metal.
local GROUND: { [string]: true } = {}
for name in
	string.gmatch(
		"Asphalt Basalt Brick Cobblestone Concrete CrackedLava Glacier Granite Grass Ground Ice LeafyGrass Limestone Marble "
			.. "Mud Pavement Pebble Rock Salt Sand Sandstone Slate Snow",
		"%a+"
	)
do
	GROUND[name] = true
end

-- The sound of its shot on something of this material that isn't a mech, such as a wreck. Only a cannon's shell is heard
-- there. Justin on 2026-12-24: "if it hits metal than B if it hits terrain then A".
function GameSound.scenery(id: string, material: string): string?
	return if Parts.jobs[id] ~= "Cannon" then nil elseif GROUND[material] then "CannonGround" else "CannonHit"
end

-- The sound of its shell going off. `inAir` is for flak next to a mech that flies.
function GameSound.burst(id: string, inAir: boolean): string
	return if inAir then "FlakBurst" elseif Parts.jobs[id] == "Mortar" then "MortarBurst" else "Burst"
end

-- A voice is this much louder than the sound it plays on, in decibels. The four that aren't quieter play on something long
-- or bright, which would cover them.
local OVER: { [string]: number } = { Emp = 1, Missile = 1, Blade = 1, Blink = 0 }
local USUALLY_OVER = -3
-- How loud those sounds are next to the cannon, in decibels, as `SoundFiles` has them.
local LOUD: { [string]: number } = {
	Railgun = -1,
	MachineGun = -13,
	Scattergun = -2,
	Flak = -5,
	Launcher = -4,
	Mortar = -3,
	Missile = -3,
	Seeker = -11,
	Drone = -14,
	Punch = -8,
	Emp = 0,
	Blink = -5,
	Hit = 0,
	HeavyHit = -2,
	CannonHit = -2,
	RailgunHit = -2,
	Blade = -5,
	Burst = -1,
	MortarBurst = 1,
	FlakBurst = -4,
}
-- A fast gun's voice comes at most this often, in seconds.
GameSound.VOICE_GAP = 0.5

-- How loud `sound` and the voice on it play, so that both together are no louder than the sound alone.
function GameSound.shares(sound: string): (number, number)
	local over = 10 ^ ((OVER[sound] or USUALLY_OVER) / 20)
	-- Two sounds that have nothing to do with each other add up by their power.
	local down = 1 / math.sqrt(1 + over ^ 2)
	return down, down * over * 10 ^ ((LOUD[sound] or 0) / 20)
end

-- The voice of a part's set, or nil for a part below Extinction Grade or without a set.
function GameSound.voice(id: string, isHit: boolean): string?
	local set = Sets.of[id]
	local voice = set and voices[set.name]
	return if OWN[id] then OWN[id] elseif voice then `{voice}{if isHit then "Hit" else "Fire"}` else nil
end

-- Whether a sound is one of those voices.
function GameSound.isVoice(name: string): boolean
	return REACH[name] == VOICE_FIRE or REACH[name] == VOICE_HIT
end

-- The sound a crate opens with, by the grade of the best part inside.
function GameSound.crate(grade: number): string
	return if grade >= 10
		then "CrateOpen4"
		elseif grade >= 7 then "CrateOpen3"
		elseif grade >= 4 then "CrateOpen2"
		else "CrateOpen1"
end

-- The news that someone got a part of this grade.
function GameSound.alert(grade: number): string
	return if grade >= #Grades.names - 1 then "AlertRare" else "Alert"
end

-- How loud something that rolls or skates is at `speed`, in studs per second. Below 0.05 it is silent.
local FULL_ROLL = 60 * Pace
function GameSound.roll(speed: number): number
	local share = math.clamp(speed / FULL_ROLL, 0, 1)
	return if share < 0.05 then 0 else 0.25 + 0.75 * share
end

-- How loud a mech lands that fell at `speed`, in studs per second. A small hop is 0: its feet are heard as steps.
-- `Stomp` plays the steps up to the same speed.
local SOFT_FALL, HARD_FALL = 60, 100
function GameSound.land(speed: number): number
	return if speed <= SOFT_FALL then 0 else math.min(speed / HARD_FALL, 1.2)
end

return GameSound
