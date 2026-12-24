--!strict
-- Shows where every shot ends: sparks for a small one, a blast for a heavy one, a burst with a ring as wide as its
-- damage for a shell, and a black cloud for flak in the air. A shield ripples where a shot goes into it, and parts that
-- hit each other throw sparks. A mech that a shot hits rocks away from it. All of this is heard, too. A gun whose grade
-- has an effect of its own in `ReplicatedStorage.GradeEffects` keeps that one.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local Barrel = require(Shared:WaitForChild("Barrel"))
local Bubble = require(Shared:WaitForChild("Bubble"))
local GameSound = require(Shared:WaitForChild("GameSound"))
local Grades = require(Shared:WaitForChild("Grades"))
local Parts = require(Shared:WaitForChild("Parts"))
local Recoil = require(Shared:WaitForChild("Recoil"))
local Vfx = require(Shared:WaitForChild("Vfx"))
local Bursts = require(script.Parent:WaitForChild("Bursts"))
local GameSounds = require(script.Parent:WaitForChild("GameSounds"))
local Missiles = require(script.Parent:WaitForChild("Missiles"))
local Shells = require(script.Parent:WaitForChild("Shells"))
local Shields = require(script.Parent:WaitForChild("Shields"))
local Walk = require(script.Parent:WaitForChild("Walk"))

local Hits = {}

-- How far around the end of a shot its surface is looked for, in studs.
local NEAR = 5
-- How big the ripple of a small shot is next to that of a heavy one.
local SMALL_RIPPLE = 0.5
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
local function hasOwn(id: string, grade: number): boolean
	local folder = ReplicatedStorage:FindFirstChild("GradeEffects")
	local parts = folder and folder:FindFirstChild("Parts")
	local set = parts and parts:FindFirstChild(id)
	local forGrade = folder and folder:FindFirstChild(Grades.names[grade])
	return (set ~= nil and set:FindFirstChild("Impact") ~= nil)
		or (forGrade ~= nil and forGrade:FindFirstChild("Impact") ~= nil)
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
	stats: Parts.Gun,
	name: string,
	hit: RaycastResult,
	ripples: boolean,
	reaches: boolean
)
	local gun, block = shot.gun, hit.Instance
	if block.Parent and block.Parent.Name == "Dome" then
		GameSounds.play("DomeHit", hit.Position)
		return
	end
	local mech = mechOf(block)
	if not gun or mech == gun.Parent or stats.mend then
		return
	end
	-- The server says that it hit a mech, so what is here now was behind the part.
	if mech or shot.soaked then
		hearOnMech(mech or gun, hit.Position, gun, stats, ripples, reaches and name ~= "Burst")
		return
	end
	local scenery = GameSound.scenery(gun.Name, hit.Material.Name)
	if scenery then
		GameSounds.play(scenery, hit.Position, GameSound.hit(Recoil.shotDamage(stats)))
	end
end

-- Whether a shot went into the shield of the player's own mech, whose bubble they don't see.
local function isInOwnShield(shot: Barrel.Shot, block: BasePart): boolean
	local mech = mechOf(block)
	local left = mech and mech:GetAttribute("Shield")
	local isUp = typeof(left) == "number" and left > 0
	return mech ~= nil and mech.Name == tostring(Players.LocalPlayer.UserId) and (isUp or shot.soaked ~= nil)
end

-- `isSpill` is for a missile whose damage the server says went past the shield. The device already rippled the bubble
-- when its own missile got there, so this only adds the hit on the armor.
local function draw(shot: Barrel.Shot, isSpill: boolean)
	local gun = shot.gun
	local part = gun and Parts.list[gun.Name]
	local way = shot.to - shot.from
	if not gun or not part or not part.gun or way.Magnitude < 0.05 then
		return
	end
	-- The server only sends where the shot ended, so this finds the surface there.
	local ignored: { Instance } = if gun.Parent then { gun.Parent } else {}
	local hit: RaycastResult? = nil
	if shot.lands then
		hit = Shells.under(shot.to, ignored)
	else
		local params = RaycastParams.new()
		params.FilterType = Enum.RaycastFilterType.Exclude
		params.FilterDescendantsInstances = ignored
		hit = workspace:Raycast(shot.to - way.Unit * NEAR, way.Unit * 2 * NEAR, params)
	end
	local name, scale = Vfx.hit(part.gun, hit == nil, shot.bursts)
	if not name then
		-- The server says that it hit a mech, but on this device the part has moved on or broken off already.
		if shot.soaked and not part.gun.mend then
			hearOnMech(gun, shot.to, gun, part.gun, Bubble.shows(shot.soaked))
		end
		return
	end
	if name == "Burst" or name == "AirBurst" then
		local inAir = shot.bursts == true
		GameSounds.voiced(GameSound.burst(gun.Name, inAir), gun.Name, gun, true, shot.to)
	end
	if not hit or shot.bursts then
		Bursts.play(name, CFrame.lookAlong(shot.to, way), scale)
		return
	end
	local isOnArmor, ripples = true, false
	if not shot.lands and not isSpill then
		local wave, reaches = Shields.struck(shot, hit)
		isOnArmor, ripples = reaches, wave ~= nil
		if wave then
			local size = if name == "Hit" then SMALL_RIPPLE else scale
			Bursts.on("Ripple", wave.at, wave.normal, size, { dome = wave.radius })
		end
	end
	if not isSpill and isInOwnShield(shot, hit.Instance) then
		hear(shot, part.gun, name, hit, Bubble.shows(shot.soaked))
	else
		hear(shot, part.gun, name, hit, ripples, isOnArmor)
	end
	local struck = if isOnArmor and not part.gun.mend then mechOf(hit.Instance) else nil
	if struck and struck ~= gun.Parent then
		-- Each pellet of a scattergun arrives on its own, and all of them together rock as hard as one shot.
		Walk.rock(struck, way, Recoil.shotDamage(part.gun), Recoil.HIT_ROCK / (part.gun.pellets or 1))
	end
	if name == "Burst" then
		-- Its dust spreads over the floor, also when it hits a wall or a mech. That shows how far the damage reaches, so
		-- it stays when the gun has an effect of its own.
		-- On a slope, looking from straight above keeps the ring in the middle of the blast.
		local off = if hit.Normal.Y > GROUND then Vector3.yAxis else hit.Normal
		local floor = Bursts.floor(hit.Position + off * OFF_SURFACE)
		local only: Vfx.Kind? = if hasOwn(gun.Name, part.grade) then "Ring" else nil
		Bursts.on(name, hit.Position, hit.Normal, scale, { floor = floor, only = only })
	elseif isOnArmor and not hasOwn(gun.Name, part.grade) then
		Bursts.on(name, hit.Position, hit.Normal, scale)
	end
end

local function show(shot: Barrel.Shot)
	draw(shot, false)
end

function Hits.start()
	-- A missile shows its hit when it gets there.
	Missiles.listen(show)
	task.spawn(function()
		local clashes = ReplicatedStorage:WaitForChild("Clashes", math.huge)
		if clashes and clashes:IsA("UnreliableRemoteEvent") then
			clashes.OnClientEvent:Connect(function(at: Vector3, damage: number, blade: string?)
				Bursts.on("Grind", at, Vector3.yAxis, Vfx.clash(damage))
				if blade then
					GameSounds.voiced("Blade", blade, blade, true, at)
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
					draw({ gun = gun, from = gun.Position, to = at, soaked = soaked }, true)
				end
			end)
		end
	end)
	local shown = assert(ReplicatedStorage:WaitForChild("Shots", math.huge))
	if shown:IsA("UnreliableRemoteEvent") then
		shown.OnClientEvent:Connect(function(shots: { Barrel.Shot })
			for _, shot in shots do
				local part = shot.gun and Parts.list[shot.gun.Name]
				if part and part.gun and part.gun.fly then
					continue
				elseif shot.lands then
					task.delay(shot.lands, show, shot)
				else
					show(shot)
				end
			end
		end)
	end
end

return Hits
