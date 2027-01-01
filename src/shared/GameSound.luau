--!strict
-- What the game sounds like, without any Roblox objects: how far each sound is heard, how many of it play at once, and
-- which one a gun, a hit or a crate makes. `SoundFiles` has our own recordings, and `SoundStacks` the sounds that are
-- several recordings at once. `src/client/GameSounds.luau` plays all of this. Menus are silent: Justin on 2026-12-27,
-- about buttons: "Lets not use a sound for this".
-- Justin picks the sounds by ear. Every number is Claude's choice.
local Pace = require("./Pace")
local Parts = require("./Parts")
local SoundFiles = require("./SoundFiles")
local SoundStacks = require("./SoundStacks")

local GameSound = {}

-- One recording. `asset` is the uploaded file, and 0 stays silent. One of a stack also has its `speed`, and how it dies
-- away (see `SoundStacks`).
export type Take = { asset: number, volume: number, speed: number?, hold: number?, fade: number? }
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
	-- For a loop: how many seconds it takes to come and go. Without it, a moment.
	fade: number?,
	-- Music, which has a volume of its own in the settings.
	music: boolean?,
	-- It has notes that ring together with those of other sounds, all in one key. So its pitch never varies by chance.
	tuned: boolean?,
}
export type Sound = Reach & {
	-- They take turns, so that a fast gun doesn't repeat one recording. Those of a stack all play at once.
	takes: { Take },
	isStack: boolean,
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
	-- Their rumble rolls on for more than 2 seconds, so there are enough for a new one not to cut it off.
	Burst = { farthest = 1500, most = 12, gap = 0.05 },
	-- Only for whoever stands close to where it lands.
	MortarFall = { farthest = 450, most = 2, gap = 0.3 },
	MortarBurst = { farthest = 2850, most = 4, gap = 0.05 },
	FlakBurst = { farthest = 3000, most = 12, gap = 0.05 },
	ShieldHit = { farthest = 800, most = 4, gap = 0.08 },
	ShieldBreak = { farthest = 1500, most = 3 },
	ShieldUp = { farthest = 500, most = 2 },
	PartBreak = { farthest = 1200, most = 3, gap = 0.12 },
	Explode = { farthest = 3500, most = 4 },
	Blink = { farthest = 1200, most = 3 },
	Emp = { farthest = 1500, most = 3 },
	-- Heard from closer than a blink, or the sound would give the mech away from as far.
	CloakOn = { farthest = 500, near = 150, most = 3 },
	Jammed = { farthest = 500, most = 4 },
	Repair = { farthest = 400, most = 2 },
	HitMark = { most = 2, gap = 0.08 },
	Spotted = { most = 1 },
	-- Movement. A step is loud next to the mech and not across the arena.
	Step = { farthest = 700, near = 150, most = 8 },
	Land = { farthest = 900, near = 200, most = 4, gap = 0.1 },
	Jump = { farthest = 600, near = 200, most = 4 },
	ThrustStart = { farthest = 900, near = 200, most = 4 },
	-- It rises while `ThrustStart` dies away, so nobody hears where the one ends and the other begins.
	Thrust = { farthest = 900, near = 200, most = 4, loops = true, fade = 0.6 },
	-- Rotors on the spot, and at full speed. In between, both are heard (see `GameSound.hover`).
	Hover = { farthest = 400, near = 150, most = 3, loops = true, fade = 0.4 },
	HoverFast = { farthest = 400, near = 150, most = 3, loops = true, fade = 0.4 },
	Wheels = { farthest = 400, near = 150, most = 3, loops = true },
	Tracks = { farthest = 500, near = 150, most = 3, loops = true },
	Skate = { farthest = 500, near = 150, most = 3, loops = true },
	-- The match
	Countdown = { most = 1 },
	DoorShut = { most = 1 },
	Lift = { most = 1, loops = true },
	Kill = { most = 1 },
	Wrecked = { most = 1 },
	Win = { most = 1, tuned = true },
	Lose = { most = 1, tuned = true },
	Arena = { most = 1, loops = true, fade = 1.5, music = true },
	Creak = { farthest = 1500, most = 1 },
	-- The hangar and the builder
	Hangar = { most = 1, loops = true, fade = 1.5 },
	Travel = { most = 1 },
	Place = { most = 3, gap = 0.03 },
	Remove = { most = 2, gap = 0.03 },
	Turn = { most = 2, gap = 0.03 },
	-- Crates and rewards
	CrateLand = { most = 1 },
	CrateRattle1 = { most = 1 },
	CrateRattle2 = { most = 1 },
	CrateRattle3 = { most = 1 },
	CrateRattle4 = { most = 1 },
	CrateOpen1 = { most = 1, tuned = true },
	CrateOpen2 = { most = 1, tuned = true },
	CrateOpen3 = { most = 1, tuned = true },
	CrateOpen4 = { most = 1, tuned = true },
	Reveal = { most = 3, tuned = true },
	Fuse = { most = 1, tuned = true },
	Reward = { most = 1, gap = 0.5, tuned = true },
	LevelUp = { most = 1, tuned = true },
}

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
	local takes: { Take } = table.clone(SoundStacks[name] or {})
	for _, file in SoundFiles[name] or {} do
		table.insert(takes, { asset = file[1], volume = file[2] })
	end
	GameSound.list[name] = {
		takes = takes,
		isStack = SoundStacks[name] ~= nil,
		farthest = reach.farthest,
		near = reach.near,
		most = reach.most,
		gap = reach.gap,
		loops = reach.loops,
		fade = reach.fade,
		music = reach.music,
		tuned = reach.tuned,
	}
end

-- How many half steps above its file each part of a crate sounds, in the order they show up. The file is a D, so three
-- parts make a chord of D minor.
GameSound.REVEAL_STEPS = { 0, 3, 7 }
-- How fast a file has to play to sound that many half steps higher.
function GameSound.pitch(steps: number): number
	return 2 ^ (steps / 12)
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

-- The sound a crate opens with, by the grade of the best part inside.
function GameSound.crate(grade: number): string
	return if grade >= 10
		then "CrateOpen4"
		elseif grade >= 7 then "CrateOpen3"
		elseif grade >= 4 then "CrateOpen2"
		else "CrateOpen1"
end

-- The knocks before that: one for a common part, and up to four, harder and sooner each time, for a rare one.
function GameSound.rattle(grade: number): string
	return if grade >= 10
		then "CrateRattle4"
		elseif grade >= 7 then "CrateRattle3"
		elseif grade >= 4 then "CrateRattle2"
		else "CrateRattle1"
end

-- How loud something that rolls or skates is at `speed`, in studs per second. Below 0.05 it is silent.
local FULL_ROLL = 60 * Pace
function GameSound.roll(speed: number): number
	local share = math.clamp(speed / FULL_ROLL, 0, 1)
	return if share < 0.05 then 0 else 0.25 + 0.75 * share
end

-- How loud rotors and wings are at `speed`: the sound of a mech that floats on the spot, and that of one that speeds up.
-- One rises as the other falls, by their power, so that the two together don't dip or swell on the way. On the spot, a
-- mech is quieter than at full speed.
local ON_THE_SPOT = 0.6
function GameSound.hover(speed: number): (number, number)
	local share = math.clamp(speed / FULL_ROLL, 0, 1)
	local turn, loud = share * math.pi / 2, ON_THE_SPOT + (1 - ON_THE_SPOT) * share
	return loud * math.cos(turn), loud * math.sin(turn)
end

-- How loud a mech lands that fell at `speed`, in studs per second. A small hop is 0: its feet are heard as steps.
-- `Stomp` plays the steps up to the same speed.
local SOFT_FALL, HARD_FALL = 60, 100
function GameSound.land(speed: number): number
	return if speed <= SOFT_FALL then 0 else math.min(speed / HARD_FALL, 1.2)
end

return GameSound
