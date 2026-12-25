--!strict
-- Shows where every shot ends, with the effect that `Shared.ShotFx` has for its gun, once the shot gets there. A shell
-- bursts with a ring as wide as its damage. A shield ripples where a shot goes into it, and parts that hit each other
-- throw sparks. A mech that a shot hits rocks away from it. All of this is heard, too. A gun with an effect of its own in
-- `ReplicatedStorage.GradeEffects.Parts` keeps that one.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local Barrel = require(Shared:WaitForChild("Barrel"))
local Bubble = require(Shared:WaitForChild("Bubble"))
local GameSound = require(Shared:WaitForChild("GameSound"))
local Parts = require(Shared:WaitForChild("Parts"))
local Recoil = require(Shared:WaitForChild("Recoil"))
local ShotFx = require(Shared:WaitForChild("ShotFx"))
local Vfx = require(Shared:WaitForChild("Vfx"))
local Bursts = require(script.Parent:WaitForChild("Bursts"))
local GameSounds = require(script.Parent:WaitForChild("GameSounds"))
local Missiles = require(script.Parent:WaitForChild("Missiles"))
local Shells = require(script.Parent:WaitForChild("Shells"))
local Shields = require(script.Parent:WaitForChild("Shields"))
local Walk = require(script.Parent:WaitForChild("Walk"))

local Hits = {}

-- What a shot hit, found when it was fired. By the time it gets there, that part may have moved on or broken off.
-- `place` is where on the part it was.
type Struck = { hit: RaycastResult, mech: Model?, place: Vector3 }

-- How far around the end of a shot its surface is looked for, in studs.
local NEAR = 5
-- A shot that is shorter than this points nowhere.
local SHORTEST = 0.05
-- How big the flash on a shield is for a small shot, and at most for a big blast.
local SMALL_RIPPLE, MOST_RIPPLE = 0.55, 1.5
-- How far from a surface the floor below a blast is looked for, in studs, and how much a surface has to face up to count
-- as ground and not as a wall.
local OFF_SURFACE, GROUND = 2, 0.5

-- The mech that this piece belongs to, if any.
local function mechOf(piece: Instance): Model?
	local mechs = workspace:FindFirstChild("Mechs")
	local at: Instance? = piece
	while at and at.Parent ~= mechs do
		at = at.Parent
	end
	return if at and at:IsA("Model") and mechs then at else nil
end

-- Whether `GradeEffects` shows this gun's hits on a surface.
local function hasOwn(id: string): boolean
	local folder = ReplicatedStorage:FindFirstChild("GradeEffects")
	local parts = folder and folder:FindFirstChild("Parts")
	local set = parts and parts:FindFirstChild(id)
	return set ~= nil and set:FindFirstChild("Impact") ~= nil
end

-- What a shot sounds like on a mech. `mech` is the gun when this device doesn't know which mech it was.
local function hearOnMech(
	mech: Instance,
	at: Vector3,
	gun: BasePart,
	stats: Parts.Gun,
	ripples: boolean,
	reaches: boolean
)
	local damage = Recoil.shotDamage(stats)
	if ripples then
		GameSounds.play("ShieldHit", at, GameSound.hit(damage))
	end
	if reaches then
		GameSounds.hit(mech, at, damage, gun.Name)
	end
end

-- What a shot sounds like on whatever it hit, which is what it shows there. A shell that bursts is already heard, and
-- the ground stays silent under all but a cannon's shell.
local function hear(
	shot: Barrel.Shot,
	gun: BasePart,
	stats: Parts.Gun,
	name: string,
	struck: Struck,
	at: Vector3,
	ripples: boolean,
	reaches: boolean
)
	local hit, mech = struck.hit, struck.mech
	local block = hit.Instance
	-- Justin on 2026-12-25, on a shot into the force field around the arena: "No sound for this".
	if block.Parent and block.Parent.Name == "Dome" then
		return
	end
	if (mech and mech == gun.Parent) or stats.mend then
		return
	end
	-- The server says that it hit a mech, so what is here now was behind the part.
	if mech or shot.soaked then
		hearOnMech(mech or gun, at, gun, stats, ripples, reaches and name ~= "Burst")
		return
	end
	local scenery = GameSound.scenery(gun.Name, hit.Material.Name)
	if scenery then
		GameSounds.play(scenery, at, GameSound.hit(Recoil.shotDamage(stats)))
	end
end

-- Whether a shot went into the shield of the player's own mech, whose bubble they don't see.
local function isInOwnShield(shot: Barrel.Shot, mech: Model?): boolean
	local left = mech and mech:GetAttribute("Shield")
	local isUp = typeof(left) == "number" and left > 0
	return mech ~= nil and mech.Name == tostring(Players.LocalPlayer.UserId) and (isUp or shot.soaked ~= nil)
end

-- The server only sends where the shot ended, so this finds the surface there.
local function find(shot: Barrel.Shot): Struck?
	local way = shot.to - shot.from
	local mech = shot.gun and shot.gun.Parent
	local ignored: { Instance } = if mech then { mech } else {}
	local hit: RaycastResult? = nil
	if shot.lands then
		hit = Shells.under(shot.to, ignored)
	elseif way.Magnitude >= SHORTEST then
		local params = RaycastParams.new()
		params.FilterType = Enum.RaycastFilterType.Exclude
		params.FilterDescendantsInstances = ignored
		hit = workspace:Raycast(shot.to - way.Unit * NEAR, way.Unit * 2 * NEAR, params)
	end
	if not hit then
		return nil
	end
	local block = hit.Instance
	return { hit = hit, mech = mechOf(block), place = block.CFrame:PointToObjectSpace(hit.Position) }
end

-- `isSpill` is for a missile whose damage the server says went past the shield. The device already rippled the bubble
-- when its own missile got there, so this only adds the hit on the armor.
local function draw(shot: Barrel.Shot, struck: Struck?, isSpill: boolean)
	local gun = shot.gun
	local part, look = gun and Parts.list[gun.Name], gun and Bursts.look(gun)
	local stats = part and part.gun
	local way = shot.to - shot.from
	if not gun or not stats or not look or way.Magnitude < SHORTEST then
		return
	end
	local isOwn = Bursts.isOwn(gun)
	local name, scale = ShotFx.hit(gun.Name, struck == nil, shot.bursts)
	if not name then
		-- The server says that it hit a mech, but on this device that part has moved on or broken off already.
		local onArmor, size = ShotFx.hit(gun.Name, false)
		if onArmor and shot.soaked then
			local ripples, reaches = Bubble.shows(shot.soaked)
			hearOnMech(gun, shot.to, gun, stats, ripples and not isSpill, reaches)
			if reaches then
				Bursts.show(look.hits[onArmor], Bursts.facing(shot.to, -way.Unit), size, { always = isOwn })
			end
		end
		return
	end
	local effect = look.hits[name]
	if name == "Burst" or name == "AirBurst" then
		local inAir = shot.bursts == true
		GameSounds.play(GameSound.burst(gun.Name, inAir), shot.to)
	end
	if not struck or shot.bursts then
		Bursts.show(effect, CFrame.lookAlong(shot.to, way), scale, { always = isOwn })
		return
	end
	local hit, mech, block = struck.hit, struck.mech, struck.hit.Instance
	local at = block.CFrame * struck.place
	local isOnArmor, ripples = true, false
	if shot.soaked and not mech and not isSpill and name ~= "Burst" then
		-- It hit a mech, so what is here now was behind the part. A blast can hurt a mech next to where it lands.
		ripples, isOnArmor = Bubble.shows(shot.soaked)
	elseif not shot.lands and not isSpill then
		local wave, reaches = Shields.struck(shot, hit)
		isOnArmor, ripples = reaches, wave ~= nil
		if wave then
			local size = if name == "Hit" then SMALL_RIPPLE else math.min(scale, MOST_RIPPLE)
			Bursts.play("Ripple", Bursts.facing(wave.at, wave.normal), size, { on = block, always = isOwn })
			Shields.light(block.Parent, wave, name == "Hit", isOwn)
		end
	end
	if not isSpill and isInOwnShield(shot, mech) then
		hear(shot, gun, stats, name, struck, at, Bubble.shows(shot.soaked))
	else
		hear(shot, gun, stats, name, struck, at, ripples, isOnArmor)
	end
	if isOnArmor and mech and mech ~= gun.Parent then
		-- Each pellet of a scattergun arrives on its own, and all of them together rock as hard as one shot.
		Walk.rock(mech, way, Recoil.shotDamage(stats), Recoil.HIT_ROCK / (stats.pellets or 1))
	end
	local facing = Bursts.facing(at, hit.Normal)
	if name == "Burst" then
		-- Its dust spreads over the floor, also when it hits a wall or a mech. That shows how far the damage reaches, so
		-- it stays when the gun has an effect of its own.
		-- On a slope, looking from straight above keeps the ring in the middle of the blast.
		local off = if hit.Normal.Y > GROUND then Vector3.yAxis else hit.Normal
		local floor = Bursts.floor(at + off * OFF_SURFACE)
		local only: Vfx.Kind? = if hasOwn(gun.Name) then "Ring" else nil
		Bursts.show(effect, facing, scale, { floor = floor, only = only, always = isOwn })
	elseif isOnArmor and not hasOwn(gun.Name) then
		Bursts.show(effect, facing, scale, { on = block, always = isOwn })
	end
end

local function show(shot: Barrel.Shot)
	draw(shot, find(shot), false)
end

function Hits.start()
	-- A missile shows its hit when it gets there.
	Missiles.listen(show)
	task.spawn(function()
		local clashes = ReplicatedStorage:WaitForChild("Clashes", math.huge)
		if clashes and clashes:IsA("UnreliableRemoteEvent") then
			clashes.OnClientEvent:Connect(function(at: Vector3, damage: number, blade: string?)
				Bursts.show(ShotFx.hits.Grind, Bursts.facing(at, Vector3.yAxis), ShotFx.clash(damage))
				if blade then
					GameSounds.play("Blade", at)
				else
					GameSounds.play("Ram", at, GameSound.clash(damage))
				end
			end)
		end
	end)
	task.spawn(function()
		local spills = ReplicatedStorage:WaitForChild("Spills", math.huge)
		if spills and spills:IsA("UnreliableRemoteEvent") then
			spills.OnClientEvent:Connect(function(gun: BasePart?, at: Vector3, soaked: number)
				if gun then
					local shot: Barrel.Shot = { gun = gun, from = gun.Position, to = at, soaked = soaked }
					draw(shot, find(shot), true)
				end
			end)
		end
	end)
	local shown = assert(ReplicatedStorage:WaitForChild("Shots", math.huge))
	if shown:IsA("UnreliableRemoteEvent") then
		shown.OnClientEvent:Connect(function(shots: { Barrel.Shot })
			for _, shot in shots do
				local part = shot.gun and Parts.list[shot.gun.Name]
				if not shot.gun or (part and part.gun and part.gun.fly) then
					continue
				elseif shot.lands then
					task.delay(shot.lands, show, shot)
				else
					local flight = ShotFx.flight(shot.gun.Name, (shot.to - shot.from).Magnitude)
					task.delay(flight, draw, shot, find(shot), false)
				end
			end
		end)
	end
end

return Hits
