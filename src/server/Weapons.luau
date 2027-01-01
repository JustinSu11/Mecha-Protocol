--!strict
-- Fires a mech's ranged weapons. The server picks what is hit; a player only says where they aim.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Ability = require(ReplicatedStorage.Shared.Ability)
local Aim = require(ReplicatedStorage.Shared.Aim)
local Airborne = require(ReplicatedStorage.Shared.Airborne)
local Barrel = require(ReplicatedStorage.Shared.Barrel)
local Bubble = require(ReplicatedStorage.Shared.Bubble)
local Charge = require(ReplicatedStorage.Shared.Charge)
local Damage = require(ReplicatedStorage.Shared.Damage)
local Designs = require(ReplicatedStorage.Shared.Designs)
local Bloom = require(ReplicatedStorage.Shared.Bloom)
local Energy = require(ReplicatedStorage.Shared.Energy)
local Flak = require(ReplicatedStorage.Shared.Flak)
local Homing = require(ReplicatedStorage.Shared.Homing)
local Parts = require(ReplicatedStorage.Shared.Parts)
local Passives = require(ReplicatedStorage.Shared.Passives)
local Punch = require(ReplicatedStorage.Shared.Punch)
local PunchReach = require(ReplicatedStorage.Shared.PunchReach)
local Reload = require(ReplicatedStorage.Shared.Reload)
local Shove = require(ReplicatedStorage.Shared.Shove)
local Splash = require(ReplicatedStorage.Shared.Splash)
local WeaponPick = require(ReplicatedStorage.Shared.WeaponPick)
local MechHealth = require(script.Parent.MechHealth)
local Practice = require(script.Parent.Practice)

local Weapons = {}

-- When each mech last fired any weapon.
local firedAt: { [Model]: number } = {}
-- When each mech last had its trigger held. Its pilot lowers their arms a little later.
local triggeredAt: { [Model]: number } = {}
local ARMS_UP_FOR = 2
-- Since when each mech's trigger has been held, for guns that spin up.
local holds: { [Model]: Charge.State } = {}
-- How far each mech's flak has stacked up.
-- How far each mech's flak has stacked up on each mech it hits. Each target has its own stack, as in Robocraft.
local flakStacks: { [Model]: { [Instance]: Flak.Stack } } = {}
-- The guns that are charging right now.
local charges: { [BasePart]: Charge.State } = {}

local spreader = Random.new()
-- When the next arm of each mech may punch.
local nextPunch: { [Model]: number } = {}
local landed: ((shot: Barrel.Shot) -> ())? = nil
-- Hears where a missile from `gun` hit a mech whose shield took only `soaked` of its damage, and the armor the rest.
local spilled: ((gun: BasePart, at: Vector3, soaked: number) -> ())? = nil

-- Turns a shot up to `degrees` off its aim, evenly over the circle it can land in.
local function scatter(ray: Vector3, degrees: number): Vector3
	local off = math.rad(degrees) * math.sqrt(spreader:NextNumber())
	local turned = CFrame.lookAt(Vector3.zero, ray)
		* CFrame.Angles(0, 0, spreader:NextNumber() * 2 * math.pi)
		* CFrame.Angles(off, 0, 0)
	return turned.LookVector * ray.Magnitude
end

-- How far a point is from a box, and 0 inside it.
local function distanceTo(frame: CFrame, size: Vector3, point: Vector3): number
	local inside, half = frame:PointToObjectSpace(point), size / 2
	local nearest = Vector3.new(
		math.clamp(inside.X, -half.X, half.X),
		math.clamp(inside.Y, -half.Y, half.Y),
		math.clamp(inside.Z, -half.Z, half.Z)
	)
	return (inside - nearest).Magnitude
end

-- The rule for this is shared with the crosshair.
Weapons.isAirborne = Airborne.is

-- Where the part of a mech is that is closest to `spot`.
local function partNearest(mech: Model, spot: Vector3): Vector3
	local nearest, distance = spot, math.huge
	for _, block in mech:GetChildren() do
		if block:IsA("BasePart") and block:GetAttribute("Index") then
			local away = (block.Position - spot).Magnitude
			if away < distance then
				nearest, distance = block.Position, away
			end
		end
	end
	return nearest
end

-- Turns a shot onto the enemy mech nearest to the aim, if one is within `degrees` of it, in reach and in sight.
local function seek(mech: Model, from: Vector3, path: Vector3, degrees: number, params: RaycastParams): RaycastResult?
	local best = -1
	local bestHit: RaycastResult? = nil
	for _, other in MechHealth.enemiesOf(mech) do
		-- Turning onto a cloaked mech would give it away.
		if other:GetAttribute("Cloaked") == true then
			continue
		end
		local middle = other:GetBoundingBox().Position
		local to = middle - from
		local straightness = to.Unit:Dot(path.Unit)
		if to.Magnitude <= path.Magnitude and straightness > best and Aim.within(straightness, degrees) then
			-- Something in the way, or a part of another mech, breaks it.
			local hit = workspace:Raycast(from, to.Unit * path.Magnitude, params)
			if not (hit and hit.Instance.Parent == other) then
				-- A mech can have a gap in its middle, such as between its legs. Then the shot goes for the part next to it.
				local way = partNearest(other, middle) - from
				if way.Magnitude <= path.Magnitude and Aim.within(way.Unit:Dot(path.Unit), degrees) then
					hit = workspace:Raycast(from, way.Unit * path.Magnitude, params)
				end
			end
			if hit and hit.Instance.Parent == other then
				best, bestHit = straightness, hit
			end
		end
	end
	return bestHit
end

-- Where a flak shell bursts on its way down `path`: next to the first enemy mech in the air that it comes close to.
local function fuse(mech: Model, from: Vector3, path: Vector3, radius: number): Vector3?
	local way, first = path.Unit, nil
	for _, other in MechHealth.enemiesOf(mech) do
		local frame, size = other:GetBoundingBox()
		-- A shell that stops on the near side of a big mech never gets as far as its middle, and bursts where it stops.
		local along = math.min((frame.Position - from):Dot(way), path.Magnitude)
		local spot = from + way * math.clamp(along, 0, path.Magnitude)
		local at = Flak.fuse(along, distanceTo(frame, size, spot), path.Magnitude, radius)
		if at and (not first or at < first) and Weapons.isAirborne(other) then
			first = at
		end
	end
	return if first then from + way * first else nil
end

-- The part of a mech that is nearest to a burst, the share of the damage it takes, and how far each part is.
type Nearest = { index: number, share: number, distances: { [number]: number } }

-- Damages every other mech within `radius` of where a shot landed once, as in Robocraft: the part nearest to it takes the
-- damage, less toward the edge, and what is left goes on into the parts joined to that one. Returns what it dealt to
-- `struck`, how much of that the shield took, and the mechs it damaged. `boost` gives how many times its damage it deals
-- to each mech, if that differs, and `splinters` hit more parts of each mech that it damages.
local function burst(
	mech: Model,
	at: Vector3,
	radius: number,
	damage: number,
	shove: Shove.Shove,
	carries: number?,
	struck: Instance?,
	boost: ((target: Instance) -> number)?,
	splinters: Designs.Splinters?
): (number, number, { [Instance]: boolean })
	local hurt: { [Instance]: boolean } = {}
	-- The mech may have been destroyed while a lobbed shot was in the air.
	if not mech.Parent then
		return 0, 0, hurt
	end
	local dealt, soaked = 0, 0
	local params = OverlapParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.FilterDescendantsInstances = { mech }
	-- Measured to the nearest point of each part's box, so a big part that was hit directly gets all of it.
	local nearest: { [Model]: Nearest } = {}
	for _, block in workspace:GetPartBoundsInRadius(at, radius, params) do
		local target = block.Parent
		for _, box in if target and target:IsA("Model") then MechHealth.boxes(block) else {} do
			local distance = distanceTo(box.frame, box.size, at)
			local share = Splash.share(distance, radius)
			if share <= 0 then
				continue
			end
			local best: Nearest = nearest[target :: Model] or { index = box.index, share = 0, distances = {} }
			nearest[target :: Model] = best
			if share > best.share then
				best.index, best.share = box.index, share
			end
			best.distances[box.index] = math.min(distance, best.distances[box.index] or math.huge)
		end
	end
	for target, part in nearest do
		local pushes = { force = shove.force * part.share, light = shove.light }
		local amount = damage * part.share * (if boost then boost(target) else 1)
		local lost, held = MechHealth.hitPart(target, part.index, amount, mech, "Shot", pushes, nil, carries)
		if lost > 0 then
			hurt[target] = true
		end
		if splinters then
			for _, index in Splash.splinters(part.distances, part.index, splinters.count, splinters.reach) do
				-- The burst already pushed the mech, so these don't.
				local still = { force = 0, light = true }
				local more, kept =
					MechHealth.hitPart(target, index, amount * splinters.share, mech, "Shot", still, nil, carries)
				lost += more
				held += kept
			end
		end
		if target == struck then
			dealt += lost
			soaked += held
		end
	end
	return dealt, soaked, hurt
end

-- A lobbed shot comes down on `spot` from above, so it lands on whatever is over it: a roof, or a flying mech.
local function land(mech: Model, spot: Vector3, gun: Parts.Gun, damage: number, shove: Shove.Shove)
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.FilterDescendantsInstances = { mech }
	local drop = Vector3.yAxis * Splash.DROP
	local result = workspace:Raycast(spot + drop, -2 * drop, params)
	burst(mech, if result then result.Position else spot, gun.splash or 0, damage, shove, gun.carries)
end

-- Flies a missile until it hits something or is out of fuel. What it hits counts for the mech that fired it.
-- Devices fly the missile on their own and can't know what the shield took, so they hear it when it was only a part.
local function chase(
	mech: Model,
	gun: BasePart,
	flight: Homing.Flight,
	damage: number,
	params: RaycastParams,
	shove: Shove.Shove,
	carries: number?
)
	while true do
		local isOver, hit = Homing.step(flight, RunService.Heartbeat:Wait(), params)
		if isOver then
			-- The mech may have been destroyed in the meantime.
			if hit and mech.Parent then
				local share =
					Bubble.spills(MechHealth.hit(hit.Instance, hit.Position, damage, mech, "Shot", shove, carries))
				local hear = spilled
				if share and hear then
					hear(gun, hit.Position, share)
				end
			end
			return
		end
	end
end

local function readyAt(block: BasePart): number
	local at = block:GetAttribute("ReadyAt")
	return if typeof(at) == "number" then at else 0
end

local function stopCharge(block: BasePart)
	if charges[block] then
		charges[block] = nil
		block:SetAttribute("Charging", nil)
	end
end

-- Ends a charge when the player lets go, the fight ends or the gun breaks off.
local function watchCharge(mech: Model, block: BasePart)
	while true do
		task.wait(0.1)
		local state = charges[block]
		if not state then
			return
		end
		local isArmed = block.Parent == mech and mech:GetAttribute("Armed") == true
		if not isArmed or not Charge.isHeld(state, os.clock()) then
			stopCharge(block)
			return
		end
	end
end

-- Returns whether a gun is fully charged and fires now. Every device shows the charge through the attribute. With `keeps`,
-- as for the lock of a missile launcher, it stays charged for as long as the trigger is held.
local function charge(mech: Model, block: BasePart, length: number, now: number, press: number, keeps: boolean): boolean
	local before = charges[block]
	local state, fires = Charge.hold(before, now, length, press)
	if fires and not keeps then
		stopCharge(block)
		return true
	end
	charges[block] = state
	if fires then
		block:SetAttribute("Charging", nil)
		return true
	end
	if not before then
		block:SetAttribute("Charging", true)
		task.spawn(watchCharge, mech, block)
	end
	return false
end

local function indexOf(block: BasePart): number
	local index = block:GetAttribute("Index")
	return if typeof(index) == "number" then index else 0
end

-- When the trigger goes down, the ready guns of each kind line up and fire one after another, as in Robocraft, instead
-- of all at once. A held trigger keeps them apart, because each keeps its own reload. An arm only punches when something
-- is near it, so arms wait for each other in `Weapons.fire` instead.
local function takeTurns(mech: Model, now: number, overclocked: boolean)
	local kinds: { [string]: { { block: BasePart, gun: Parts.Gun } } } = {}
	for _, block in mech:GetChildren() do
		local part = Parts.list[block.Name]
		local gun = part and part.gun
		local job = Parts.jobs[block.Name]
		if gun and job and not gun.punch and block:IsA("BasePart") then
			kinds[job] = kinds[job] or {}
			table.insert(kinds[job], { block = block, gun = gun })
		end
	end
	for _, guns in kinds do
		table.sort(guns, function(a, b)
			return indexOf(a.block) < indexOf(b.block)
		end)
		local turn = 0
		for _, entry in guns do
			if readyAt(entry.block) <= now then
				turn += 1
				local length = Reload.time(
					entry.gun.cooldown,
					Reload.charge(entry.gun),
					1 / Reload.crowd(#guns, entry.gun),
					overclocked
				)
				entry.block:SetAttribute("ReadyAt", now + Reload.turn(turn, #guns, length))
			end
		end
	end
end

-- A railgun shot goes on through each part it breaks, with the damage it has left, up to `times` more parts. `left` is
-- that damage, and `reach` how many studs of its range are left. What the last one leaves goes on into the parts joined to
-- it. Returns where it stopped, if it hit something more.
local function pierce(
	mech: Model,
	hit: RaycastResult,
	along: Vector3,
	reach: number,
	left: number,
	times: number,
	carries: number?
): Vector3?
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	local skip: { Instance } = { mech, hit.Instance }
	local at, stop = hit.Position, nil
	for more = 1, times do
		if left <= 0 or reach <= 0 then
			break
		end
		params.FilterDescendantsInstances = skip
		local nextHit = workspace:Raycast(at, along * reach, params)
		if not nextHit then
			break
		end
		stop = nextHit.Position
		if not nextHit.Instance:GetAttribute("Index") then
			break
		end
		-- The first part it hit already shoved the mech with the whole shot.
		local dealt, soaked = MechHealth.hit(
			nextHit.Instance,
			nextHit.Position,
			left,
			mech,
			"Shot",
			{ force = 0, light = false },
			if more == times then carries else nil
		)
		left = Damage.pierces(left, dealt, soaked)
		reach -= nextHit.Distance
		at = nextHit.Position
		table.insert(skip, nextHit.Instance)
	end
	return stop
end

-- Ends every charge of a mech at once, and lets its guns spin down, when its pilot lets go of the trigger.
function Weapons.release(mech: Model)
	holds[mech] = nil
	for _, block in mech:GetChildren() do
		if block:IsA("BasePart") then
			stopCharge(block)
		end
	end
end

-- What a mech is aiming at, if it held the trigger in the last few seconds.
function Weapons.aimOf(mech: Model): Vector3?
	local at, target = triggeredAt[mech], mech:GetAttribute("AimAt")
	return if at and os.clock() - at < ARMS_UP_FOR and typeof(target) == "Vector3" then target else nil
end

-- Whether an EMP has switched a mech's weapons off for a moment.
local function isJammed(mech: Model): boolean
	local jammed = mech:GetAttribute("JammedUntil")
	return not Ability.isOver(if typeof(jammed) == "number" then jammed else nil, workspace:GetServerTimeNow())
end

-- A punch lands at the end of its wind-up, on what `PunchReach` finds by then. It can miss a mech that got away, and an
-- arm that broke off meanwhile hits nothing.
local function strike(mech: Model, block: BasePart, gun: Parts.Gun, damage: number, shove: Shove.Shove)
	local target = mech:GetAttribute("AimAt")
	if block.Parent ~= mech or mech:GetAttribute("Armed") ~= true or isJammed(mech) or typeof(target) ~= "Vector3" then
		return
	end
	local from, spot = Barrel.base(block), PunchReach.find(mech, block, target)
	local ray = spot and Practice.limit(mech, from, (spot - from).Unit * gun.range)
	if not ray then
		return
	end
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.FilterDescendantsInstances = { mech }
	local hit = workspace:Raycast(from, ray, params)
	if not hit or not hit.Instance:GetAttribute("Index") then
		return
	end
	local dealt, soaked = MechHealth.hit(hit.Instance, hit.Position, damage, mech, "Punch", shove, gun.carries)
	if landed then
		landed({ gun = block, from = from, to = hit.Position, soaked = if dealt > 0 then soaked / dealt else nil })
	end
end

-- Fires every loaded weapon that can aim at `target`, and starts a punch at a mech in reach. Returns the shots. Punches land
-- a moment later, see `Weapons.onPunch`.
-- A mech can only fire while the server has set its Armed attribute. `press` changes with every press of the trigger.
function Weapons.fire(mech: Model, target: Vector3, press: number): { Barrel.Shot }
	local shots: { Barrel.Shot } = {}
	if mech:GetAttribute("Armed") ~= true then
		return shots
	end
	if isJammed(mech) then
		return shots
	end
	local now = os.clock()
	-- Other players' devices turn this mech's guns toward it.
	mech:SetAttribute("AimAt", target)
	if not triggeredAt[mech] then
		mech.Destroying:Once(function()
			firedAt[mech], triggeredAt[mech], holds[mech] = nil, nil, nil
			flakStacks[mech], nextPunch[mech] = nil, nil
		end)
	end
	triggeredAt[mech] = now
	local held = Charge.hold(holds[mech], now, 0, press)
	holds[mech] = held
	local spin = Reload.spin(now - held.since)
	local overclocked = MechHealth.hasPassive(mech, "Overclock")
	if held.since == now then
		takeTurns(mech, now, overclocked)
	end
	-- How many guns of each kind the mech still has.
	local counts: { [string]: number } = {}
	for _, block in mech:GetChildren() do
		local part = Parts.list[block.Name]
		local job = Parts.jobs[block.Name]
		if part and part.gun and job and block:IsA("BasePart") then
			counts[job] = (counts[job] or 0) + 1
		end
	end
	-- As in Robocraft, a mortar only fires from the ground, and a railgun is inaccurate in the air.
	local grounded = not Weapons.isAirborne(mech)
	local punch = if MechHealth.hasPassive(mech, "Follow-through") then Passives.FOLLOW_THROUGH_SHARE else 1
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.FilterDescendantsInstances = { mech }
	local last = firedAt[mech]
	-- Only one shot gets it, however many guns with the passive fire at once.
	local firstShot = Passives.overpressure(last and now - last)
	-- Every shot draws on the mech's weapon energy. A gun that can't pay for its shot stays loaded.
	local clock = workspace:GetServerTimeNow()
	local energy = Energy.of(mech, clock)
	local spent = false
	-- Only the picked kind of weapon fires, as in Robocraft.
	local firing = WeaponPick.firing(WeaponPick.carried(mech), mech:GetAttribute("Weapon"))
	-- It stays on this kind, also when a repair brings back one that comes before it.
	if firing then
		mech:SetAttribute("Weapon", firing)
	end
	-- How far machine-gun shots spread now, from how long they have been firing.
	local spray = Bloom.of(mech, clock)
	for _, block in mech:GetChildren() do
		local part = Parts.list[block.Name]
		local gun = part and part.gun
		if not gun or not block:IsA("BasePart") or Parts.jobs[block.Name] ~= firing then
			continue
		end
		-- A missile launcher keeps its lock while it reloads.
		if gun.fly and charges[block] then
			charges[block] = Charge.hold(charges[block], now, 0, press)
		end
		if now < readyAt(block) then
			continue
		end
		-- The arms of a mech take turns.
		if gun.punch and now < (nextPunch[mech] or 0) then
			continue
		end
		-- An arm goes for a mech in reach, which can be off the crosshair.
		local aim = if gun.punch then PunchReach.find(mech, block, target) else target
		if not aim then
			continue
		end
		local muzzle = Barrel.muzzle(mech, block, aim)
		-- A punch starts at the shoulder, so it also lands on a mech that is closer than the fist.
		local from = if gun.punch then Barrel.base(block) else muzzle
		local ray = from and Practice.limit(mech, from, (aim - Barrel.base(block)).Unit * gun.range)
		if not muzzle or not from or not ray then
			stopCharge(block)
			continue
		end
		-- Mortars and flak only fire from the ground, as in Robocraft.
		if (gun.lob or gun.flak) and not grounded then
			continue
		end
		local cost = Energy.cost(gun)
		if energy < cost then
			if not gun.fly then
				stopCharge(block)
			end
			continue
		end
		if gun.charge and not charge(mech, block, gun.charge, now, press, gun.fly ~= nil) then
			continue
		end
		local sprays = Parts.jobs[block.Name] == Bloom.JOB
		if sprays and spray > 0 then
			ray = scatter(ray, spray)
		end
		if Parts.jobs[block.Name] == Airborne.JOB and not grounded then
			ray = scatter(ray, Airborne.DEGREES)
		end
		local result = workspace:Raycast(from, ray, params)
		if gun.punch and not (result and result.Instance:GetAttribute("Index")) then
			continue
		end
		energy -= cost
		spent = true
		if sprays then
			Bloom.fired(mech, clock)
		end
		local passive = Passives.of(block.Name)
		local rate = if passive and passive.name == "Spin-up" then spin else 1
		local count = counts[Parts.jobs[block.Name]] or 1
		local crowd = Reload.crowd(count, gun)
		local length = Reload.time(gun.cooldown, Reload.charge(gun), rate / crowd, overclocked)
		block:SetAttribute("ReadyAt", Reload.next(readyAt(block), now, length))
		if gun.punch then
			nextPunch[mech] = Reload.next(nextPunch[mech] or 0, now, Reload.turn(2, count, length))
			local punches = mech:GetAttribute("Punches")
			mech:SetAttribute("Punches", (if typeof(punches) == "number" then punches else 0) + 1)
		end
		local damage = gun.damage * (if gun.punch then punch else 1)
		if passive and passive.name == "Overpressure" then
			damage *= firstShot
			firstShot = 1
		end
		local shove = Shove.of(block.Name)
		if gun.punch then
			-- It winds up first, and hits whatever is in front of it by then.
			block:SetAttribute("PunchLands", clock + Punch.WIND)
			task.delay(Punch.WIND, strike, mech, block, gun, damage, shove)
			continue
		end
		for _ = 1, gun.pellets or 1 do
			local path = if gun.spread then scatter(ray, gun.spread) else ray
			local hit = if gun.pellets then workspace:Raycast(from, path, params) else result
			-- A shot that is already on a mech stays on the part the player aimed at.
			if gun.seek and not (hit and hit.Instance:GetAttribute("Index")) then
				hit = seek(mech, from, path, gun.seek, params) or hit
			end
			local to = if hit then hit.Position else muzzle + path
			local mends: BasePart?, chases: BasePart? = nil, nil
			-- Looked up now, because the hit can break the part off or destroy the mech.
			local struck = hit and hit.Instance.Parent
			local dealt, soaked = 0, 0
			local bursts = false
			if gun.mend then
				if hit and MechHealth.mend(hit.Instance, damage, mech) then
					mends = hit.Instance
				end
			elseif gun.fly then
				local other = hit and hit.Instance.Parent
				-- A cloaked mech can't be locked: the missile only flies on to where it was aimed.
				if
					hit
					and other
					and other:IsA("Model")
					and other:GetAttribute("Cloaked") ~= true
					and table.find(MechHealth.enemiesOf(mech), other)
				then
					chases = hit.Instance
				end
				local flight = Homing.launch(muzzle, to, path.Magnitude, gun.fly, chases)
				task.spawn(chase, mech, block, flight, damage, params, shove, gun.carries)
			elseif gun.lob and gun.splash then
				-- It flies over whatever is in the way, to the aimed spot or as far as it reaches.
				to = from + path.Unit * math.min(path.Magnitude, (target - from).Magnitude)
				task.delay(gun.lob, land, mech, to, gun, damage, shove)
			elseif gun.splash then
				local function direct(other: Instance): number
					return if other == struck then gun.direct or 1 else 1
				end
				dealt, soaked = burst(mech, to, gun.splash, damage, shove, gun.carries, struck, direct, gun.splinters)
			elseif gun.flak then
				local burstAt = fuse(mech, from, to - from, gun.flak * Flak.TRIGGER)
				if burstAt then
					to, bursts = burstAt, true
					local stacks = flakStacks[mech] or {}
					flakStacks[mech] = stacks
					local function boost(other: Instance): number
						return Flak.boost(Flak.steps(stacks[other], now))
					end
					local _, _, hurt = burst(mech, to, gun.flak, damage, shove, gun.carries, nil, boost)
					Flak.record(stacks, hurt, now)
				elseif hit then
					dealt, soaked = MechHealth.hit(hit.Instance, hit.Position, damage, mech, "Shot", shove, gun.carries)
				end
			elseif hit then
				local carries = if gun.pierce then nil else gun.carries
				dealt, soaked = MechHealth.hit(hit.Instance, hit.Position, damage, mech, "Shot", shove, carries)
				local left = if gun.pierce then Damage.pierces(damage, dealt, soaked) else 0
				if gun.pierce and left > 0 then
					local reach = path.Magnitude - hit.Distance
					to = pierce(mech, hit, path.Unit, reach, left, gun.pierce, gun.carries) or to
				end
			end
			table.insert(shots, {
				gun = block,
				from = muzzle,
				to = to,
				lands = gun.lob,
				mends = mends,
				chases = chases,
				soaked = if dealt > 0 then soaked / dealt else nil,
				bursts = if bursts then true else nil,
			})
		end
	end
	if spent then
		firedAt[mech] = now
		mech:SetAttribute("EnergyLeft", energy)
		mech:SetAttribute("EnergySpentAt", clock)
	end
	return shots
end

-- `run` hears of every punch that landed.
function Weapons.onPunch(run: (shot: Barrel.Shot) -> ())
	landed = run
end

-- `run` hears where a missile hit a mech whose shield took only a part of its damage.
function Weapons.onSpill(run: (gun: BasePart, at: Vector3, soaked: number) -> ())
	spilled = run
end

return Weapons
