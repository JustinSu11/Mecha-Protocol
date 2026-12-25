--!nocheck
--!native
--!optimize 2
-- A flat simulation of a duel between a melee mech and a gun mech, with the game's own damage, layout and stats code. It
-- stands in for Studio only to compare builds and rules with each other.
local Aim = require("../../../src/shared/Aim")
local Bloom = require("../../../src/shared/Bloom")
local Boost = require("../../../src/shared/Boost")
local BotBrain = require("../../../src/server/BotBrain")
local Damage = require("../../../src/shared/Damage")
local MechStats = require("../../../src/shared/MechStats")
local Parts = require("../../../src/shared/Parts")
local Pace = require("../../../src/shared/Pace")
local Saw = require("../../../src/shared/Saw")
local Steering = require("../../../src/shared/Steering")

local Vector3 = require("@lune/roblox").Vector3

local Duel = {}
local Random = { new = function(seed)
	math.randomseed(seed)
	return {
		NextNumber = function(_, a, b) return if a then a + (b - a) * math.random() else math.random() end,
		NextInteger = function(_, a, b) return math.random(a, b) end,
	}
end }
local ACCEL = 150 * Pace
local DT = 1 / 30

local function new(build, at, heading)
	local state = Damage.new(build)
	local low = math.huge
	local boxes = {}
	for i, placed in build do
		local spot, size = state.spots[i], Parts.list[placed.id].size
		local function half(axis)
			return math.abs(spot.right[axis]) * size[1] / 2
				+ math.abs(spot.up[axis]) * size[2] / 2
				+ math.abs(spot.back[axis]) * size[3] / 2
		end
		local p = spot.position
		boxes[i] = { p.x, p.y, p.z, half("x"), half("y"), half("z") }
		low = math.min(low, p.y - half("y"))
	end
	local blades, guns, fists, cubes = {}, {}, {}, 0
	for i, placed in build do
		boxes[i][2] -= low
		local part = Parts.list[placed.id]
		if part.cut then
			table.insert(blades, { i = i, at = 0, cuts = false })
		elseif part.gun and part.gun.punch then
			table.insert(fists, { i = i, at = 0 })
		elseif part.gun and not part.gun.mend then
			table.insert(guns, i)
		end
	end
	local me = {
		build = build, state = state, boxes = boxes, blades = blades, guns = guns, fists = fists,
		x = 0, z = at, h = heading, vx = 0, vz = 0, energy = 100, meter = Boost.new(), boosting = false,
		dead = false, onSince = nil, backOut = 0, side = 1, gear = 1, ahead = 0, aside = 0, toward = heading, face = heading,
		lastHit = -10, dealt = 0, hitting = 0, isMelee = #blades + #fists > 0,
	}
	function me.refresh()
		me.stats = MechStats.of(build, state.attached, state.spots)
		me.weight = me.stats.weight
		me.parts = {}
		local r = 0
		for i, box in boxes do
			if state.attached[i] then
				table.insert(me.parts, i)
				r = math.max(r, math.sqrt((math.abs(box[1]) + box[4]) ^ 2 + (math.abs(box[3]) + box[6]) ^ 2))
			end
		end
		me.radius = r
	end
	me.refresh()
	return me
end

-- A spot of `a` in the space of `b`.
local function into(a, b, x, z)
	local c, s = math.cos(a.h), math.sin(a.h)
	local wx, wz = a.x + c * x + s * z - b.x, a.z - s * x + c * z - b.z
	local d, t = math.cos(b.h), math.sin(b.h)
	return d * wx - t * wz, t * wx + d * wz
end

-- Whether box `p` of `a` overlaps box `q` of `b`, with `p` grown by `grow`.
local function crosses(ax, az, c, s, p, q, grow)
	if math.abs(p[2] - q[2]) > p[5] + q[5] + grow then
		return false
	end
	local hx, hz = p[4] + grow, p[6] + grow
	local dx, dz = ax - q[1], az - q[3]
	local ac, as = math.abs(c), math.abs(s)
	if math.abs(dx) > q[4] + hx * ac + hz * as or math.abs(dz) > q[6] + hx * as + hz * ac then
		return false
	end
	-- Along the axes of `p`.
	local ex, ez = dx * c - dz * s, dx * s + dz * c
	return math.abs(ex) <= hx + q[4] * ac + q[6] * as and math.abs(ez) <= hz + q[4] * as + q[6] * ac
end

local function touches(a, b)
	local dist = math.sqrt((a.x - b.x) ^ 2 + (a.z - b.z) ^ 2)
	if dist > a.radius + b.radius then
		return false
	end
	local rel = a.h - b.h
	local c, s = math.cos(rel), math.sin(rel)
	for _, i in a.parts do
		local p = a.boxes[i]
		if a.sinks and a.build[i].id == "JunkBlade" then
			continue
		end
		local x, z = into(a, b, p[1], p[3])
		if math.sqrt(x * x + z * z) < b.radius + p[4] + p[6] then
			for _, j in b.parts do
				if crosses(x, z, c, s, p, b.boxes[j], 0) then
					return true
				end
			end
		end
	end
	return false
end

-- The first part of `b` that a ray hits, in the space of `b`.
local function ray(b, fx, fy, fz, dx, dy, dz, reach)
	local best, hit = reach, nil
	for _, j in b.parts do
		local q = b.boxes[j]
		local t0, t1 = 0, best
		local x0, x1 = (q[1] - q[4] - fx) / dx, (q[1] + q[4] - fx) / dx
		if x0 > x1 then x0, x1 = x1, x0 end
		local y0, y1 = (q[2] - q[5] - fy) / dy, (q[2] + q[5] - fy) / dy
		if y0 > y1 then y0, y1 = y1, y0 end
		local z0, z1 = (q[3] - q[6] - fz) / dz, (q[3] + q[6] - fz) / dz
		if z0 > z1 then z0, z1 = z1, z0 end
		t0 = math.max(t0, x0, y0, z0)
		t1 = math.min(t1, x1, y1, z1)
		if t0 <= t1 and t0 < best then
			best, hit = t0, j
		end
	end
	return hit, best
end

local function hurt(from, to, index, amount, carries, t)
	local r = Damage.carry(to.state, index, amount, carries)
	from.dealt += r.dealt
	from.lastHit = t
	if #r.lost > 0 then
		to.refresh()
	end
	if r.exploded then
		to.dead = true
	end
end

local function angle(a)
	return (a + math.pi) % (2 * math.pi) - math.pi
end
local eps = 1e-9

local function aimShot(me, it, rnd, o, dist)
	local miss = math.tan(math.rad(o.miss)) * dist
	me.aim = it.parts[rnd:NextInteger(1, #it.parts)]
	me.off = { rnd:NextNumber(-1, 1) * miss, rnd:NextNumber(-1, 1) * miss, rnd:NextNumber(-1, 1) * miss }
end

-- Closest attached part of `it` to the middle of `me`: its index, how far, and the spot in the world.
local function closest(me, it, weapons)
	local best, far, wx, wz = nil, math.huge, 0, 0
	local mx, mz = into(me, it, 0, 0)
	local my = me.rootY or 30
	for _, j in it.parts do
		local part = Parts.list[it.build[j].id]
		if not weapons or part.gun or part.cut then
			local q = it.boxes[j]
			local x, y, z =
				math.clamp(mx, q[1] - q[4], q[1] + q[4]), math.clamp(my, q[2] - q[5], q[2] + q[5]), math.clamp(mz, q[3] - q[6], q[3] + q[6])
			local d = math.sqrt((x - mx) ^ 2 + (y - my) ^ 2 + (z - mz) ^ 2)
			if d < far then
				best, far = j, d
				local c, s = math.cos(it.h), math.sin(it.h)
				wx, wz = it.x + c * x + s * z, it.z - s * x + c * z
			end
		end
	end
	return best, far, wx, wz
end

local function thinkGun(me, it, o, t, rnd, sees)
	if not sees then
		me.throttle, me.sideways, me.boosting = 0, 0, false
		return
	end
	local dx, dz = it.x - me.x, it.z - me.z
	local d = math.sqrt(dx * dx + dz * dz)
	me.toward = math.atan2(-dx, -dz)
	if rnd:NextNumber() < 0.01 then
		me.side = -me.side
	end
	local range = 1200
	if d > range then
		me.face, me.throttle, me.sideways = me.toward, 1, 0
	elseif me.stats.steer == "strafe" then
		local a, b = BotBrain.walk(d, range, me.side, false)
		me.face, me.throttle, me.sideways = me.toward, a, b
	else
		me.gear = BotBrain.gear(d, range, me.gear)
		local along, across = BotBrain.weave(me.side, me.gear)
		me.face, me.throttle, me.sideways = me.toward - math.atan2(across, along), me.gear, 0
	end
	if o.stands then me.throttle, me.sideways = 0, 0 end
	-- A pilot who runs would hold the boost key, facing away from the enemy or not: the meter works in any direction.
	me.boosting = o.runs and d < 400 and (if me.boosting then me.meter.left > 0 else me.meter.left >= 0.5)
	if o.thrusts == false then me.noThrust = true end
end

local function thinkMelee(me, it, o, t, rnd)
	local d = math.sqrt((it.x - me.x) ^ 2 + (it.z - me.z) ^ 2)
	local gx, gz = it.x, it.z
	local gap = d
	local car = me.stats.steer ~= "strafe"
	local reachFist = #me.fists > 0
	if d <= 400 then
		local j, far, x, z = closest(me, it, reachFist and not o.nearest)
		if j then
			gx, gz = x, z
		end
		local _, near = closest(me, it, false)
		gap = near
		me.weapon = j
		if o.smart and reachFist then
			local nj, _, nx, nz = closest(me, it, false)
			gx, gz = nx, nz
			local w, wd = closest(me, it, true)
			-- A weapon if an arm gets there, or else whatever is closest.
			me.weapon = if w and wd <= 70 then w else nj
		end
	end
	local gx0, gz0 = gx, gz
	do
		-- Where its enemy will be once it gets there.
		local wait = BotBrain.lead(d, me.stats.speed * Boost.SPEED, not car)
		gx, gz = gx + it.vx * wait, gz + it.vz * wait
	end
	local dx, dz = gx - me.x, gz - me.z
	me.toward = math.atan2(-dx, -dz)
	me.face = me.toward
	local speed = me.stats.speed
	local isOn = t - me.lastHit < 2 and gap < 90
	if isOn or gap >= 60 then
		me.freeAt = t
	end
	me.onSince = if isOn then me.onSince or t else nil
	me.throttle, me.sideways = 1, 0
	if t < me.backOut then
		me.throttle, me.sideways, me.gear = -0.7, me.side * 0.7, 1
	elseif me.onSince and t - me.onSince > o.holds then
		me.backOut, me.onSince = t + 1.5, nil
		me.side = if rnd:NextNumber() < 0.5 then -me.side else me.side
	elseif not isOn and gap < 60 and t - (me.freeAt or 0) > 2 and (me.moved or 0) < 1 then
		me.backOut, me.freeAt = t + 1.5, t + 1.5
		me.side = if rnd:NextNumber() < 0.5 then -me.side else me.side
	elseif car and not isOn then
		local off = math.abs(angle(me.toward - me.h))
		local easy = if o.easy == false then 1 else Steering.easy(me.stats.steer)
		me.gear = BotBrain.lineUp(math.sqrt(dx * dx + dz * dz), off, speed * easy / math.max(me.stats.turnRate * Steering.turn(me.stats.steer, easy), 0.01), me.gear)
		local share = if me.gear < 0 or math.cos(off) < math.cos(math.rad(o.ahead or 30)) then easy else 1
		if o.arc and me.gear > 0 then
			-- The fastest it can go and still get round to that spot: a circle through both.
			local dist = math.sqrt(dx * dx + dz * dz)
			share = math.clamp(o.arc * me.stats.turnRate * dist / (2 * math.sin(math.clamp(off, 0.01, math.pi / 2)) * speed), easy, 1)
		end
		me.throttle = me.gear * share
	else
		me.gear = 1
	end
	-- It steers by what its enemy did a moment ago.
	local seen = it
	if o.see then
		me.seen = me.seen or {}
		table.insert(me.seen, { x = it.x, z = it.z, vx = it.vx, vz = it.vz })
		if #me.seen > math.max(math.round(o.see / 0.1), 0) + 1 then table.remove(me.seen, 1) end
		seen = me.seen[1]
		if o.seePos then gx0, gz0 = gx0 + seen.x - it.x, gz0 + seen.z - it.z end
	end
	local meets = o.meet and car and t >= me.backOut and it.vx ^ 2 + it.vz ^ 2 > (speed * BotBrain.CHASES_FROM) ^ 2
	if meets then
		local thrust = -me.stats.push.z
		local top = speed * (if BotBrain.canBoost(me.meter.left, me.boosting, false) then Boost.SPEED else 1) + thrust
		local want = BotBrain.chase(Vector3.new(gx0 - me.x, 0, gz0 - me.z), Vector3.new(seen.vx, 0, seen.vz), it.stats.steer == "strafe", ACCEL * me.stats.hold / me.stats.heft ^ 2, top)
		if o.react then
			me.courses = me.courses or {}
			table.insert(me.courses, 1, want)
			local steps = o.react / 0.1
			local a, b = me.courses[math.min(math.floor(steps) + 1, #me.courses)], me.courses[math.min(math.floor(steps) + 2, #me.courses)]
			want = a:Lerp(b, steps % 1)
			me.courses[math.floor(steps) + 3] = nil
		end
		local heading = math.atan2(-want.X, -want.Z)
		me.turning = if me.heading then BotBrain.turning(heading, me.heading, me.turning, 0.1) else 0
		me.heading = heading
		me.toward = heading + me.turning * (BotBrain.LATE + (o.react or 0))
		me.face = me.toward
		local fast = want.X * -math.sin(me.h) + want.Z * -math.cos(me.h)
		me.gear, me.throttle = 1, math.clamp(fast / speed, 0, 1)
		me.boosting = fast > speed and BotBrain.canBoost(me.meter.left, me.boosting, thrust > 12.5)
		return
	end
	me.heading, me.courses = nil, nil
	local closing = t >= me.backOut and me.gear > 0
	local ux, uz = (it.x - me.x) / d, (it.z - me.z) / d
	local away = it.vx * ux + it.vz * uz
	local left = me.meter.left
	if o.chase then
		-- Boosts as long as its enemy runs, and with thrusters also on an empty meter.
		local push = math.abs(me.stats.push.z)
		local closestTo = if not car then 60 else (o.stop or 150 * Pace)
		local runs = away > speed * 0.3
		local wants = closing and ((if car then d else gap) > closestTo or runs)
		if o.match and car then
			-- It comes in no faster than it can brake to the speed of its enemy.
			local fx, fz = -math.sin(me.h), -math.cos(me.h)
			local own = me.vx * ux + me.vz * uz
			local spare = math.max(d - o.match, 0)
			local most = away + math.sqrt(2 * ACCEL * 0.7 * spare) + (o.push or 60)
			if own > most then
				wants = false
				me.throttle = math.min(me.throttle, math.max(most, 0) / speed)
			end
		end
		me.boosting = wants and (push > 5 or (if me.boosting then left > 0 else left >= 0.5))
		if o.turned and math.cos(angle(me.toward - me.h)) < o.turned then
			-- Its thrusters would push it away from its enemy.
			me.boosting = false
		end
	else
		me.boosting = closing and BotBrain.boosts(true, if car then d else gap, not car, left, me.boosting, 0, false)
	end
end

local function drive(me, seconds)
	local s = me.stats
	local moving = math.abs(me.throttle or 0) + math.abs(me.sideways or 0) > 0.1
	local sprint = Boost.step(me.meter, seconds, me.boosting, moving)
	local vel = math.sqrt(me.vx ^ 2 + me.vz ^ 2)
	local rate = s.turnRate * Steering.turn(s.steer, vel / math.max(s.speed, 1))
	-- What it decides reaches its legs a moment later, and its body follows its heading with some lag, as in Studio.
	local queue = me.queue
	if not queue then
		queue = {}
		me.queue, me.lead = queue, me.h
	end
	table.insert(queue, { me.face, me.throttle, me.sideways, me.toward, me.boosting })
	local now = queue[1]
	if #queue > (me.delay or 0) then
		table.remove(queue, 1)
	end
	local face, throttle, sideways, toward, boosting = now[1], now[2], now[3], now[4], now[5]
	me.lead += math.clamp(angle(face - me.lead), -rate * seconds, rate * seconds)
	me.h += angle(me.lead - me.h) * math.min(seconds / math.max(me.tau or 0, seconds), 1)
	local fx, fz = -math.sin(me.h), -math.cos(me.h)
	local gx, gz
	local top = s.speed * (if sprint then Boost.SPEED else 1)
	if s.steer == "strafe" then
		local tx, tz = -math.sin(toward), -math.cos(toward)
		gx, gz = (tx * throttle - tz * sideways) * top, (tz * throttle + tx * sideways) * top
	else
		-- Until 2026-12-25 this went down with the cosine of how far it still has to turn. `Steering.drive` doesn't do that.
		gx, gz = fx * throttle * top, fz * throttle * top
	end
	if boosting and not me.noThrust then
		local c, n = math.cos(me.h), math.sin(me.h)
		local p = s.push
		gx += c * p.x + n * p.z
		gz += -n * p.x + c * p.z
	end
	local acc = ACCEL * s.hold / s.heft ^ 2 * seconds
	me.vx += math.clamp(gx - me.vx, -acc, acc)
	me.vz += math.clamp(gz - me.vz, -acc, acc)
	me.x += me.vx * seconds
	me.z += me.vz * seconds
	if me.room then
		me.x = math.clamp(me.x, -me.room[1] + 30, me.room[1] - 30)
		me.z = math.clamp(me.z, -me.room[2] + 40, me.room[2] - 40)
	end
end

local function part(a, b)
	if not touches(a, b) then
		return
	end
	local dx, dz = b.x - a.x, b.z - a.z
	local d = math.max(math.sqrt(dx * dx + dz * dz), 0.1)
	local ux, uz = dx / d, dz / d
	local share = b.weight / (a.weight + b.weight)
	local tries = 0
	repeat
		a.x -= ux * share; a.z -= uz * share
		b.x += ux * (1 - share); b.z += uz * (1 - share)
		tries += 1
	until tries > 40 or not touches(a, b)
	-- Neither gets through the other, so they go on at one speed along the line between them.
	local va, vb = a.vx * ux + a.vz * uz, b.vx * ux + b.vz * uz
	if va > vb then
		local both = (va * a.weight + vb * b.weight) / (a.weight + b.weight)
		a.vx += (both - va) * ux; a.vz += (both - va) * uz
		b.vx += (both - vb) * ux; b.vz += (both - vb) * uz
	end
end

local function cut(me, it, t, o)
	local rel = me.h - it.h
	local c, s = math.cos(rel), math.sin(rel)
	for _, edge in me.blades do
		if not me.state.attached[edge.i] then
			edge.cuts = false
			continue
		end
		local due = edge.at
		if t < due or it.dead then
			continue
		end
		edge.at = t + 0.1
		if me.energy < Saw.ENERGY then
			continue
		end
		local p = me.boxes[edge.i]
		local x, z = into(me, it, p[1], p[3])
		local best, far = nil, math.huge
		for _, j in it.parts do
			local q = it.boxes[j]
			if crosses(x, z, c, s, p, q, Saw.REACH) then
				local ax, ay, az =
					math.clamp(x, q[1] - q[4], q[1] + q[4]) - x, math.clamp(p[2], q[2] - q[5], q[2] + q[5]) - p[2], math.clamp(z, q[3] - q[6], q[3] + q[6]) - z
				local f = ax * ax + ay * ay + az * az
				if f < far then
					best, far = j, f
				end
			end
		end
		edge.cuts = best ~= nil
		if best then
			hurt(me, it, best, o.cut or Parts.list.JunkBlade.cut, Saw.CARRIES, t)
			local count = 0
			for _, e in me.blades do
				count += if e.cuts then 1 else 0
			end
			me.countSum = (me.countSum or 0) + count; me.countN = (me.countN or 0) + 1
			edge.at = math.max(due, t - 0.05) + Saw.every(count)
			me.energy -= Saw.ENERGY
		end
	end
end

local function punch(me, it, t, o)
	for k = #me.waiting, 1, -1 do
		local w = me.waiting[k]
		if t >= w.lands then
			table.remove(me.waiting, k)
			local hit = me.state.attached[w.i] and me.reachOf(w.i, it)
			if hit then
				hurt(me, it, hit, o.fist or Parts.list.JunkFist.gun.damage, 4, t)
				me.hits += 1
			end
		end
	end
	if me.lastHit > 0 then
		me.armN = (me.armN or 0) + 1
		me.arms = me.arms or {}
		for k, fist in me.fists do
			local on, r = me.state.attached[fist.i], nil
			if on then r = me.reachOf(fist.i, it) end
			local c = me.arms[k] or { 0, 0 }
			me.arms[k] = { c[1] + (if on then 1 else 0), c[2] + (if r then 1 else 0) }
		end
	end
	if t < me.nextPunch or me.energy < Parts.list.JunkFist.gun.energy then
		return
	end
	for _, fist in me.fists do
		if me.state.attached[fist.i] and t >= fist.at and me.reachOf(fist.i, it) then
			fist.at = t + 1
			me.energy -= Parts.list.JunkFist.gun.energy
			me.lastHit = t
			me.nextPunch = t + 0.25
			table.insert(me.waiting, { i = fist.i, lands = t + (o.windup or 0.3) })
			me.thrown += 1
			return
		end
	end
end

local function shoot(me, it, t, o, rnd)
	if t < me.nextShot then
		return
	end
	local on = {}
	for _, i in me.guns do
		if me.state.attached[i] then
			table.insert(on, i)
		end
	end
	if #on == 0 then
		return
	end
	local d = math.sqrt((it.x - me.x) ^ 2 + (it.z - me.z) ^ 2)
	if not me.aim or not it.state.attached[me.aim] or t >= me.aimAt then
		aimShot(me, it, rnd, o, d)
		me.aimAt = t + 0.7
	end
	if math.abs(angle(math.atan2(-(it.x - me.x), -(it.z - me.z)) - me.h)) > math.rad(80) then
		return
	end
	if me.energy < 1.47 then
		return
	end
	-- As in Studio: the shot leaves the end of the barrel, a gun can't turn through its own mech, and holding the
	-- trigger spreads the shots.
	local q = it.boxes[me.aim]
	local pick = on[rnd:NextInteger(1, #on)]
	local g = me.boxes[pick]
	local gx, gz = into(me, it, g[1], g[3])
	local dx, dy, dz = q[1] + me.off[1] - gx + eps, q[2] + me.off[2] - g[2] + eps, q[3] + me.off[3] - gz + eps
	local n = math.sqrt(dx * dx + dy * dy + dz * dz)
	dx, dy, dz = dx / n, dy / n, dz / n
	-- The same direction in the space of its own mech, where forward is -z.
	local rel = it.h - me.h
	local c, s = math.cos(rel), math.sin(rel)
	local ox, oz = c * dx + s * dz, -s * dx + c * dz
	if o.barrels ~= false then
		if not Aim.within(-oz, o.turn or 90) then
			return
		end
		if not Aim.within(-oz, Aim.AHEAD) then
			for _, i in me.parts do
				if i ~= pick then
					local w = me.boxes[i]
					local from = { x = g[1] - w[1], y = g[2] - w[2], z = g[3] - w[3] }
					local x0, y0, z0 = math.abs(from.x + ox * 14), math.abs(from.y + dy * 14), math.abs(from.z + oz * 14)
					if x0 < w[4] and y0 < w[5] and z0 < w[6] then
						return
					end
				end
			end
		end
	end
	me.energy -= 1.47
	me.nextShot = math.max(me.nextShot, t - DT) + 1 / (10 * (0.34 + 0.22 * (math.min(#on, 4) - 1)))
	local heat, at = me.heat or 0, me.heatAt or -10
	local wide = if o.bloom == false then 0 else Bloom.degrees(Bloom.heat(heat, at, t))
	me.heat, me.heatAt = Bloom.shot(heat, at, t), t
	if wide > 0 then
		local off, roll = math.tan(math.rad(wide) * math.sqrt(rnd:NextNumber())), rnd:NextNumber() * 2 * math.pi
		-- Two directions across the shot.
		local h = math.max(math.sqrt(dx * dx + dz * dz), eps)
		local ux, uz = dz / h, -dx / h
		local vx, vy, vz = -dy * dx / h, h, -dy * dz / h
		local ca, sa = math.cos(roll) * off, math.sin(roll) * off
		dx, dy, dz = dx + ux * ca + vx * sa, dy + vy * sa, dz + uz * ca + vz * sa
	end
	local start = if o.barrels == false then 0 else 14
	local hit = ray(it, gx + dx * start, g[2] + dy * start, gz + dz * start, dx, dy, dz, 2260)
	me.shots += 1
	if hit and (not o.lands or rnd:NextNumber() < o.lands) then
		me.hits += 1
		hurt(me, it, hit, o.bullet or Parts.list.JunkMachineGun.gun.damage, 1e4, t)
	end
end

-- `o`: cloak, holds, miss, reaction, chase, runs, and other damage numbers for `cut`, `fist` and `bullet`.
function Duel.run(melee, guns, o, seed)
	local rnd = Random.new(seed)
	local apart = (o.apart or 1514) / 2
	local a, b = new(melee, apart, 0), new(guns, -apart, math.pi)
	a.side, b.side = if rnd:NextNumber() < 0.5 then 1 else -1, if rnd:NextNumber() < 0.5 then 1 else -1
	a.x = if o.follow then 0 else rnd:NextNumber(-30, 30)
	a.room, b.room = o.room, o.room
	a.sinks = o.sinks
	a.delay, b.delay, a.tau, b.tau = o.late or o.delay or 3, o.delay or 3, o.tau or 0.1, o.tau or 0.1
	a.waiting, a.nextPunch, a.thrown, a.hits = {}, 0, 0, 0
	b.nextShot, b.aimAt, b.shots, b.hits = o.reaction, 0, 0, 0
	function a.reachOf(i, it)
		local p = a.boxes[i]
		local fx, fz = into(a, it, p[1], p[3])
		local fy = p[2] + 28
		local rel = a.h - it.h
		local ahx, ahz = -math.sin(rel), -math.cos(rel)
		local aim = a.weapon and it.state.attached[a.weapon] and it.boxes[a.weapon]
		local best, score = nil, -2
		for _, j in it.parts do
			local q = it.boxes[j]
			local x, y, z = math.clamp(fx, q[1] - q[4], q[1] + q[4]) - fx, math.clamp(fy, q[2] - q[5], q[2] + q[5]) - fy, math.clamp(fz, q[3] - q[6], q[3] + q[6]) - fz
			local n = math.sqrt(x * x + y * y + z * z)
			if n <= (o.reach or 70) and n > 0.01 and (x * ahx + z * ahz) / math.max(math.sqrt(x * x + z * z), 0.01) > math.cos(math.rad(o.arc or 45)) then
				local s = -n
				if aim then
					local ex, ey, ez = aim[1] - fx, aim[2] - fy, aim[3] - fz
					s = (x * ex + y * ey + z * ez) / (n * math.sqrt(ex * ex + ey * ey + ez * ez))
				end
				if s > score then
					local hit = ray(it, fx, fy, fz, x / n + eps, y / n + eps, z / n + eps, (o.reach or 70) + 2)
					if hit then
						best, score = hit, s
					end
				end
			end
		end
		return best
	end
	a.throttle, a.sideways, b.throttle, b.sideways = 0, 0, 0, 0
	local t, nextThink, first, whole = 0, 0, nil, nil
	local cloaked = o.cloak == true
	local contact = 0
	local mark = 0
	while t < 90 and not a.dead and not b.dead do
		t += DT
		if cloaked then
			a.energy -= DT * 100 / 15.5
			if a.energy <= 0 or a.lastHit > 0 then
				cloaked = false
				b.nextShot = t + o.reaction
			end
		else
			a.energy = math.min(100, a.energy + 10 * DT)
		end
		b.energy = math.min(100, b.energy + 10 * DT)
		if t >= nextThink then
			nextThink = t + 0.1
			thinkMelee(a, b, o, t, rnd)
			thinkGun(b, a, o, t, rnd, not cloaked)
		end
		drive(a, DT)
		if o.follow then
			local rows, i = o.follow, 1
			while rows[i + 1] and rows[i + 1][1] < t do i += 1 end
			local p, q = rows[i], rows[i + 1]
			if not q then break end
			local k = math.clamp((t - p[1]) / (q[1] - p[1]), 0, 1)
			local x, z = p[7] + (q[7] - p[7]) * k, p[8] + (q[8] - p[8]) * k
			b.vx, b.vz = (q[7] - p[7]) / (q[1] - p[1]), (q[8] - p[8]) / (q[1] - p[1])
			b.x, b.z = x, z
			b.h = math.atan2(-b.vx, -b.vz)
			if i ~= a.row then
				a.row = i
				local w = p
				if o.errors then
					table.insert(o.errors, { t, math.abs(((math.deg(a.h) - w[4] + 180) % 360) - 180), math.sqrt((a.x - w[2]) ^ 2 + (a.z - w[3]) ^ 2) })
					if t > o.untilT then break end
					continue
				end
				print(string.format("%5.1f sim %6.0f %6.0f turned %4.0f speed %4.0f | studio %6.0f %6.0f turned %4.0f speed %4.0f | it %6.0f %6.0f | apart %4.0f and %4.0f, dealt %5.0f and %5.0f", t, a.x, a.z, math.deg(a.h) % 360, math.sqrt(a.vx ^ 2 + a.vz ^ 2), w[2], w[3], w[4] % 360, w[6], x, z, math.sqrt((a.x - x) ^ 2 + (a.z - z) ^ 2), math.sqrt((w[2] - w[7]) ^ 2 + (w[3] - w[8]) ^ 2), a.dealt, w[10]))
			end
		else
			drive(b, DT)
		end
		part(a, b)
		local before = a.dealt
		cut(a, b, t, o)
		punch(a, b, t, o)
		if a.dealt > before then
			mark = t
			if not first then
				first, whole = t, Damage.powerLeft(a.state)
			end
		end
		contact += if t - mark < 0.2 and first then DT else 0
		if first then
			local on = 0
			for _, i in b.guns do on += if b.state.attached[i] then 1 else 0 end
			if on < #b.guns then b.firstOff = b.firstOff or t - first end
			if on == 0 then b.lastOff = b.lastOff or t - first end
		end
		if not cloaked then
			shoot(b, a, t, o, rnd)
		end
		if o.path and math.floor(t / 0.5) ~= math.floor((t - DT) / 0.5) then
			print(string.format("%5.1f me %6.0f %6.0f turned %4.0f speed %4.0f | it %6.0f %6.0f turned %4.0f speed %4.0f | apart %5.0f dealt %5.0f taken %5.0f boost %s gear %d", t, a.x, a.z, math.deg(a.h) % 360, math.sqrt(a.vx ^ 2 + a.vz ^ 2), b.x, b.z, math.deg(b.h) % 360, math.sqrt(b.vx ^ 2 + b.vz ^ 2), math.sqrt((a.x - b.x) ^ 2 + (a.z - b.z) ^ 2), a.dealt, b.dealt, tostring(a.boosting), a.gear))
		end
		if o.trace and math.floor(t / 0.5) ~= math.floor((t - DT) / 0.5) then
			local d = math.sqrt((a.x - b.x) ^ 2 + (a.z - b.z) ^ 2)
			print(string.format("%5.1f d %5.0f va %4.0f vb %4.0f dealt %5.0f taken %5.0f a %3.0f%% b %3.0f%% energy %3.0f boost %s meter %.1f gear %d", t, d, math.sqrt(a.vx ^ 2 + a.vz ^ 2), math.sqrt(b.vx ^ 2 + b.vz ^ 2), a.dealt, b.dealt, Damage.powerLeft(a.state) * 100, Damage.powerLeft(b.state) * 100, a.energy, tostring(a.boosting), a.meter.left, a.gear))
		end
	end
	return {
		won = b.dead and not a.dead, firstOff = b.firstOff, lastOff = b.lastOff, shots = b.shots, shotsHit = b.hits, lost = a.dead, t = t, first = first, whole = whole, contact = contact, dealt = a.dealt,
		taken = b.dealt, thrown = a.thrown, landed = a.hits, arms = a.arms, armN = a.armN, touching = (a.countSum or 0) / math.max(a.countN or 1, 1), left = if a.dead then 0 else Damage.powerLeft(a.state), other = if b.dead then 0 else Damage.powerLeft(b.state),
	}
end

return Duel
