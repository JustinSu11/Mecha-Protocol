-- `lune run greybox` builds a grey-box remake of the Solo arena as its own place file and runs the four grey-box
-- checks on it: outline, size, empty areas and travel time. It never touches the real map.
--
--   lune run greybox                 the remake ("pinwheel") and, for comparison, the same kit on today's 4 by 4 grid
--   lune run greybox heights <file>  the same checks on a height map dumped from Studio (see docs/maps/greybox-remake.md)
--
-- Everything is measured on a height map with 10-stud cells, so the numbers are estimates to compare layouts with,
-- not a playtest.
local fs = require("@lune/fs")
local process = require("@lune/process")
local roblox = require("@lune/roblox")
local serde = require("@lune/serde")

local Kit = require("./greyboxKit")

local CELL = 10
local RADIUS = 3200 -- the Solo arena spans 6,400 studs between wall faces
local N = RADIUS * 2 / CELL
local SLOT = 800
local PLAZA = 400
local SPEED = 60 -- the starter mech, in studs a second
local EYE = 70
local MECH_HALF = 60 -- a mech is up to 120 studs wide
local HARD = 120 -- cover this tall hides a 100-stud mech
local MAX_STEP = 11 -- per 10 studs: a little steeper than 45 degrees

type Piece = Kit.Piece
type Placed = { name: string, x: number, z: number, turns: number, pieces: { Piece } }

local function rotate(x: number, z: number, angle: number): (number, number)
	local c, s = math.cos(angle), math.sin(angle)
	return x * c + z * s, -x * s + z * c
end

local function place(pieces: { Piece }, x: number, z: number, turns: number): { Piece }
	local angle = turns * math.pi / 2
	local out = {}
	for _, piece in pieces do
		local px, pz = rotate(piece.x, piece.z, angle)
		local copy = table.clone(piece)
		copy.x, copy.z, copy.rot = x + px, z + pz, piece.rot + angle
		table.insert(out, copy)
	end
	return out
end

-- Layouts ---------------------------------------------------------------------------------------------------------

type Layout = { slots: { { x: number, z: number } }, plazas: { { x: number, z: number } } }

local function inside(x: number, z: number, half: number, limit: number): boolean
	local fx, fz = math.abs(x) + half, math.abs(z) + half
	return fx * fx + fz * fz <= limit * limit
end

-- Today's layout: 32 slots on one straight grid.
local function gridLayout(): Layout
	local layout: Layout = { slots = {}, plazas = {} }
	for z = -2800, 2800, SLOT do
		for x = -2800, 2800, SLOT do
			if inside(x, z, SLOT / 2, RADIUS) then
				table.insert(layout.slots, { x = x, z = z })
			end
		end
	end
	return layout
end

-- The remake: 800-stud slots and 400-stud plazas in a pinwheel, so no straight line runs along more than one slot
-- and one plaza before it meets the next slot head-on.
local function pinwheelLayout(): Layout
	local best: Layout? = nil
	local bestScore = -math.huge
	for oz = 0, 880, 40 do
		for ox = 0, 880, 40 do
			local layout: Layout = { slots = {}, plazas = {} }
			for i = -6, 6 do
				for j = -6, 6 do
					local x = ox + i * SLOT - j * PLAZA
					local z = oz + i * PLAZA + j * SLOT
					if inside(x, z, SLOT / 2, RADIUS - 160) then
						table.insert(layout.slots, { x = x, z = z })
					end
					if inside(x + 600, z - 200, PLAZA / 2, RADIUS - 160) then
						table.insert(layout.plazas, { x = x + 600, z = z - 200 })
					end
				end
			end
			-- Most slots first, then the roll that sits closest to the middle.
			local sx, sz = 0, 0
			for _, slot in layout.slots do
				sx, sz = sx + slot.x, sz + slot.z
			end
			local score = #layout.slots * 1e6 + #layout.plazas * 1e4 - math.sqrt(sx * sx + sz * sz) / #layout.slots
			if score > bestScore then
				best, bestScore = layout, score
			end
		end
	end
	return best :: Layout
end

local function distanceToSquares(layout: Layout, x: number, z: number): number
	local nearest = math.huge
	local function square(cx: number, cz: number, half: number)
		local dx, dz = math.max(math.abs(x - cx) - half, 0), math.max(math.abs(z - cz) - half, 0)
		nearest = math.min(nearest, math.sqrt(dx * dx + dz * dz))
	end
	for _, slot in layout.slots do
		square(slot.x, slot.z, SLOT / 2)
	end
	for _, plaza in layout.plazas do
		square(plaza.x, plaza.z, PLAZA / 2)
	end
	return nearest
end

-- Builds one roll of a layout: a module on every slot, fixed pieces on the plazas and in the belt.
local function roll(layout: Layout, seed: number, landmarks: boolean): { Placed }
	math.randomseed(seed)
	local placed: { Placed } = {}
	local order: { number } = {}
	for index, slot in layout.slots do
		if #order == 0 then
			for id = 1, #Kit.modules do
				table.insert(order, math.random(1, #order + 1), id)
			end
		end
		local module = Kit.modules[table.remove(order) :: number]
		local turns = math.random(0, 3)
		table.insert(placed, {
			name = string.format("Slot%02d_%s", index, module.name),
			x = slot.x,
			z = slot.z,
			turns = turns,
			pieces = place(module.pieces, slot.x, slot.z, turns),
		})
	end
	for index, plaza in layout.plazas do
		local variant = Kit.plazas[(index - 1) % #Kit.plazas + 1]
		table.insert(placed, {
			name = string.format("Plaza%02d_%s", index, variant.name),
			x = plaza.x,
			z = plaza.z,
			turns = index % 4,
			pieces = place(variant.pieces, plaza.x, plaza.z, index % 4),
		})
	end
	-- Four tall, different landmarks near the wall, so a pilot can tell north from south in any roll. Each takes the
	-- free ground nearest to its quarter of the wall.
	local taken: { { x: number, z: number } } = {}
	if landmarks then
		for index, landmark in Kit.landmarks do
			local found = false
			for radius = RADIUS - 330, RADIUS - 900, -30 do
				for swing = 0, 0.7, 0.05 do
					for _, side in { 1, -1 } do
						local angle = (index - 1) * math.pi / 2 + 0.6 + swing * side
						local x, z = math.sin(angle) * radius, math.cos(angle) * radius
						if not found and distanceToSquares(layout, x, z) >= 300 then
							found = true
							table.insert(taken, { x = x, z = z })
							table.insert(placed, {
								name = "Landmark_" .. landmark.name,
								x = x,
								z = z,
								turns = 0,
								pieces = place(landmark.pieces, x, z, 0),
							})
						end
					end
				end
			end
		end
	end
	-- The fixed belt between the slots and the wall. The last 200 studs stay clear for the flank road and the windows.
	local belt: { Piece } = {}
	for z = -3060, 3060, 360 do
		for x = -3060, 3060, 360 do
			local jx, jz = x + math.random(-50, 50), z + math.random(-50, 50)
			local free = jx * jx + jz * jz <= (RADIUS - 320) ^ 2 and distanceToSquares(layout, jx, jz) >= 180
			for _, spot in taken do
				free = free and (spot.x - jx) ^ 2 + (spot.z - jz) ^ 2 > 420 ^ 2
			end
			if free then
				local variant = Kit.belt[math.random(1, #Kit.belt)]
				for _, piece in place(variant, jx, jz, math.random(0, 3)) do
					table.insert(belt, piece)
				end
			end
		end
	end
	table.insert(placed, { name = "Belt", x = 0, z = 0, turns = 0, pieces = belt })
	return placed
end

-- Height map ------------------------------------------------------------------------------------------------------

type Field = { ground: { number }, low: { number }, high: { number } }

local function cellOf(x: number, z: number): number?
	local ix, iz = math.floor((x + RADIUS) / CELL), math.floor((z + RADIUS) / CELL)
	if ix < 0 or iz < 0 or ix >= N or iz >= N then
		return nil
	end
	return iz * N + ix + 1
end

local function raster(placed: { Placed }): Field
	local field: Field = { ground = table.create(N * N, 0), low = {}, high = {} }
	for _, group in placed do
		for _, piece in group.pieces do
			local c, s = math.cos(piece.rot), math.sin(piece.rot)
			local reach = math.sqrt(piece.w * piece.w + piece.d * piece.d) / 2
			for z = piece.z - reach, piece.z + reach, CELL do
				for x = piece.x - reach, piece.x + reach, CELL do
					local index = cellOf(x, z)
					if not index then
						continue
					end
					local cx = (math.floor((x + RADIUS) / CELL) + 0.5) * CELL - RADIUS - piece.x
					local cz = (math.floor((z + RADIUS) / CELL) + 0.5) * CELL - RADIUS - piece.z
					local lx, lz = cx * c - cz * s, cx * s + cz * c
					if math.abs(lx) > piece.w / 2 or math.abs(lz) > piece.d / 2 then
						continue
					end
					if piece.kind == "over" then
						field.low[index] = math.min(field.low[index] or math.huge, piece.y0)
						field.high[index] = math.max(field.high[index] or 0, piece.y0 + piece.h)
					else
						local top = piece.y0 + piece.h
						if piece.kind == "ramp" then
							top = piece.y0 + piece.h * (lz + piece.d / 2) / piece.d
						end
						field.ground[index] = math.max(field.ground[index], top)
					end
				end
			end
		end
	end
	return field
end

-- Checks ----------------------------------------------------------------------------------------------------------

local OFFSETS = {
	{ 1, 0, 1 },
	{ -1, 0, 1 },
	{ 0, 1, 1 },
	{ 0, -1, 1 },
	{ 1, 1, 1.414 },
	{ 1, -1, 1.414 },
	{ -1, 1, 1.414 },
	{ -1, -1, 1.414 },
}

local function inArena(ix: number, iz: number): boolean
	local x, z = (ix + 0.5) * CELL - RADIUS, (iz + 0.5) * CELL - RADIUS
	return x * x + z * z < (RADIUS - 10) ^ 2
end

-- Where the middle of a 120-stud mech can be: not within 60 studs of anything that rises more than a step, and not
-- under something lower than 125 studs.
local function openCells(field: Field): ({ boolean }, { number })
	local ground = field.ground
	local open: { boolean } = table.create(N * N, false)
	local cover: { number } = {} -- cells on top of an edge at least HARD tall
	for iz = 0, N - 1 do
		for ix = 0, N - 1 do
			open[iz * N + ix + 1] = inArena(ix, iz)
		end
	end
	local reach = MECH_HALF / CELL
	for iz = 1, N - 2 do
		for ix = 1, N - 2 do
			local index = iz * N + ix + 1
			local height = ground[index]
			local drop = math.max(
				height - ground[index - 1],
				height - ground[index + 1],
				height - ground[index - N],
				height - ground[index + N]
			)
			-- Walls outside the arena hide nobody in it.
			if drop >= HARD and inArena(ix, iz) then
				table.insert(cover, index)
			end
			if drop > MAX_STEP then
				for dz = -reach, reach do
					for dx = -reach, reach do
						local jx, jz = ix + dx, iz + dz
						if dx * dx + dz * dz <= reach * reach and jx >= 0 and jz >= 0 and jx < N and jz < N then
							local other = jz * N + jx + 1
							if height - ground[other] > 15 then
								open[other] = false
							end
						end
					end
				end
			end
			local low = field.low[index]
			if low and low - height < 125 and field.high[index] > height then
				open[index] = false
			end
		end
	end
	return open, cover
end

-- Seconds from the start cells to everywhere a mech can walk. Climbing costs up to 30% of the speed at 45 degrees.
local function travel(field: Field, open: { boolean }, starts: { number }): { number }
	local ground = field.ground
	local seconds: { number } = table.create(N * N, math.huge)
	local heap: { { number } } = {}
	local function push(cost: number, index: number)
		table.insert(heap, { cost, index })
		local at = #heap
		while at > 1 do
			local parent = at // 2
			if heap[parent][1] <= heap[at][1] then
				break
			end
			heap[parent], heap[at] = heap[at], heap[parent]
			at = parent
		end
	end
	local function pop(): { number }
		local top = heap[1]
		local last = table.remove(heap) :: { number }
		if #heap > 0 then
			heap[1] = last
			local at = 1
			while true do
				local left, right, least = at * 2, at * 2 + 1, at
				if left <= #heap and heap[left][1] < heap[least][1] then
					least = left
				end
				if right <= #heap and heap[right][1] < heap[least][1] then
					least = right
				end
				if least == at then
					break
				end
				heap[least], heap[at] = heap[at], heap[least]
				at = least
			end
		end
		return top
	end
	for _, start in starts do
		seconds[start] = 0
		push(0, start)
	end
	while #heap > 0 do
		local entry = pop()
		local cost, index = entry[1], entry[2]
		if cost > seconds[index] then
			continue
		end
		local ix, iz = (index - 1) % N, (index - 1) // N
		for _, offset in OFFSETS do
			local jx, jz = ix + offset[1], iz + offset[2]
			if jx < 0 or jz < 0 or jx >= N or jz >= N then
				continue
			end
			local other = jz * N + jx + 1
			local rise = (ground[other] - ground[index]) / offset[3]
			if not open[other] or math.abs(rise) > MAX_STEP then
				continue
			end
			local slow = 1 - 0.3 * math.clamp(rise / CELL, 0, 1)
			local total = cost + CELL * offset[3] / (SPEED * slow)
			if total < seconds[other] then
				seconds[other] = total
				push(total, other)
			end
		end
	end
	return seconds
end

-- How far a shot at chest height gets from (x, z) toward (dx, dz) before something is in the way.
local function clearRun(field: Field, x: number, z: number, dx: number, dz: number, y: number, limit: number): number
	local run = 0
	while run < limit do
		local px, pz = x + dx * run, z + dz * run
		if px * px + pz * pz >= (RADIUS - 10) ^ 2 then
			break
		end
		local index = cellOf(px, pz) :: number
		local beside = cellOf(px + dz * 20, pz - dx * 20) or index
		if field.ground[index] > y or field.ground[beside] > y then
			break
		end
		local low = field.low[index]
		if low and low < y and field.high[index] > y then
			break
		end
		run += CELL
	end
	return run
end

local function sees(field: Field, a: number, b: number): boolean
	local ax, az = ((a - 1) % N + 0.5) * CELL - RADIUS, ((a - 1) // N + 0.5) * CELL - RADIUS
	local bx, bz = ((b - 1) % N + 0.5) * CELL - RADIUS, ((b - 1) // N + 0.5) * CELL - RADIUS
	local ay, by = field.ground[a] + EYE, field.ground[b] + EYE
	local length = math.sqrt((bx - ax) ^ 2 + (bz - az) ^ 2)
	local steps = math.ceil(length / CELL)
	for step = 1, steps - 1 do
		local t = step / steps
		local index = cellOf(ax + (bx - ax) * t, az + (bz - az) * t) :: number
		local y = ay + (by - ay) * t
		if field.ground[index] > y then
			return false
		end
		local low = field.low[index]
		if low and low < y and field.high[index] > y then
			return false
		end
	end
	return true
end

type Report = {
	walkable: number,
	sealed: number,
	coverMedian: number,
	coverMax: number,
	coverFar: number,
	coverMaxAt: { number },
	longest: number,
	longLines: number,
	longestAt: { number },
	seen: { number },
	neighbors: { number },
	cross: number,
	climbable: number,
}

local function check(field: Field, pads: { { x: number, z: number } }, seed: number): Report
	math.randomseed(seed)
	local open, cover = openCells(field)

	-- A start in the middle of the open ground, then everything a mech can walk to from there.
	local start = 0
	for radius = 0, 60 do
		for _ = 1, 40 do
			local index = cellOf(math.random(-radius, radius) * CELL, math.random(-radius, radius) * CELL) :: number
			if open[index] and field.ground[index] == 0 then
				start = index
				break
			end
		end
		if start > 0 then
			break
		end
	end
	if start == 0 then
		-- No ground at height 0, as in a yard that rolls everywhere: the lowest open spot near the middle.
		local lowest = math.huge
		for z = -600, 600, CELL do
			for x = -600, 600, CELL do
				local index = cellOf(x, z) :: number
				if open[index] and field.ground[index] < lowest then
					start, lowest = index, field.ground[index]
				end
			end
		end
	end
	assert(start > 0, "No open ground near the middle of the arena")
	local fromStart = travel(field, open, { start })
	local walkable: { number } = {}
	local openCount, highest = 0, 0
	for index = 1, N * N do
		-- Roofs and ledges without a ramp don't count as ground.
		if open[index] and (field.ground[index] < 20 or fromStart[index] < math.huge) then
			openCount += 1
			if fromStart[index] < math.huge then
				table.insert(walkable, index)
				highest = math.max(highest, field.ground[index])
			end
		end
	end

	-- Empty areas: how far the nearest thing tall enough to hide behind is.
	local flat: Field = { ground = table.create(N * N, 0), low = {}, high = {} }
	local everywhere: { boolean } = table.create(N * N, true)
	local toCover = travel(flat, everywhere, cover)
	local distances: { number } = {}
	local far, worst, worstAt = 0, 0, 0
	for _, index in walkable do
		local studs = toCover[index] * SPEED
		table.insert(distances, studs)
		if studs > 300 then
			far += 1
		end
		if studs > worst then
			worst, worstAt = studs, index
		end
	end
	table.sort(distances)

	-- Long shots: the longest clear line at 69 studs up, swept every 20 studs in 24 directions.
	local longest, longestAt = 0, { 0, 0, 0 }
	local lines, longLines = 0, 0
	for step = 0, 23 do
		local angle = step * math.pi / 24 + (if step % 2 == 1 then 0.02 else 0)
		local dx, dz = math.sin(angle), math.cos(angle)
		for offset = -RADIUS + 30, RADIUS - 30, 20 do
			local half = math.sqrt(math.max((RADIUS - 10) ^ 2 - offset * offset, 0))
			local x, z = dz * offset - dx * half, -dx * offset - dz * half
			local at, most = 1, 0
			while at < half * 2 do
				local run = clearRun(field, x + dx * at, z + dz * at, dx, dz, 69, half * 2 - at)
				if run > longest then
					longest, longestAt =
						run, { math.round(x + dx * at), math.round(z + dz * at), math.deg(angle) }
				end
				most = math.max(most, run)
				at += run + CELL
			end
			lines += 1
			if most > 2000 then
				longLines += 1
			end
		end
	end

	-- How often two mechs see each other, by distance: scattergun, machine gun, cannon and railgun range.
	local bands = { { 0, 500 }, { 500, 1200 }, { 1200, 2000 }, { 2000, 3500 } }
	local seen: { number } = {}
	for band, range in bands do
		local hits, tries = 0, 0
		while tries < 1500 do
			local a = walkable[math.random(1, #walkable)]
			local b = walkable[math.random(1, #walkable)]
			local ax, az = (a - 1) % N, (a - 1) // N
			local bx, bz = (b - 1) % N, (b - 1) // N
			local studs = math.sqrt((ax - bx) ^ 2 + (az - bz) ^ 2) * CELL
			if studs >= range[1] and studs < range[2] and a ~= b then
				tries += 1
				if sees(field, a, b) then
					hits += 1
				end
			end
		end
		seen[band] = hits / tries
	end

	-- Travel time between the lift grounds of neighboring slots, and across the arena.
	local neighbors: { number } = {}
	local cross = 0
	for index, pad in pads do
		local from = cellOf(pad.x, pad.z) :: number
		if not open[from] then
			continue
		end
		local seconds = travel(field, open, { from })
		for other = index + 1, #pads do
			local to = cellOf(pads[other].x, pads[other].z) :: number
			local gap = math.sqrt((pad.x - pads[other].x) ^ 2 + (pad.z - pads[other].z) ^ 2)
			if seconds[to] < math.huge then
				cross = math.max(cross, seconds[to])
				if gap <= 1150 then
					table.insert(neighbors, seconds[to])
				end
			end
		end
	end
	table.sort(neighbors)

	return {
		walkable = #walkable * CELL * CELL,
		sealed = (openCount - #walkable) / openCount,
		coverMedian = distances[#distances // 2],
		coverMax = worst,
		coverFar = far / #walkable,
		coverMaxAt = { ((worstAt - 1) % N + 0.5) * CELL - RADIUS, ((worstAt - 1) // N + 0.5) * CELL - RADIUS },
		longest = longest,
		longLines = longLines / lines,
		longestAt = longestAt,
		seen = seen,
		neighbors = neighbors,
		cross = cross,
		climbable = highest,
	}
end

local function printReport(name: string, report: Report)
	local function percent(value: number): string
		return string.format("%.0f%%", value * 100)
	end
	print(`\n== {name}`)
	print(`  Ground a 120-stud mech can stand on: {math.round(report.walkable / 1e6 * 10) / 10} million square studs`)
	print(`  Closed off (no way in for a mech): {percent(report.sealed)} of the open ground`)
	print(`  Highest ground a mech can walk up to: {math.round(report.climbable)} studs`)
	print(
		`  Nearest cover that hides a mech: median {math.round(report.coverMedian)} studs, worst {math.round(
			report.coverMax
		)} at ({report.coverMaxAt[1]}, {report.coverMaxAt[2]}), {percent(report.coverFar)} of the ground over 300`
	)
	print(
		`  Longest clear shot at 69 studs up: {report.longest} studs, from ({report.longestAt[1]}, {report.longestAt[2]}) at {string.format(
			"%.4f",
			report.longestAt[3]
		)} degrees`
	)
	print(`  Swept lines with a clear shot over 2,000 studs (cannon range): {percent(report.longLines)}`)
	print(
		`  Two mechs see each other: {percent(report.seen[1])} under 500 studs, {percent(report.seen[2])} at 500 to 1,200, {percent(
			report.seen[3]
		)} at 1,200 to 2,000, {percent(report.seen[4])} at 2,000 to 3,500`
	)
	if #report.neighbors > 0 then
		local trips = report.neighbors
		print(
			`  Lift ground to the next slot's: {math.round(trips[1])} to {math.round(trips[#trips])} seconds, median {math.round(
				trips[#trips // 2 + 1]
			)}. Furthest trip across the arena: {math.round(report.cross)} seconds`
		)
	end
end

-- The kit on its own ----------------------------------------------------------------------------------------------

-- The outline of a module seen from the side, as its height in 20-stud columns, from both directions.
local function outline(field: Field, x: number, z: number): { number }
	local columns = {}
	for side = 0, 1 do
		for a = -390, 390, 20 do
			local top = 0
			for b = -390, 390, CELL do
				local index = if side == 0 then cellOf(x + a, z + b) else cellOf(x + b, z + a)
				top = math.max(top, field.ground[index :: number], field.high[index :: number] or 0)
			end
			table.insert(columns, top)
		end
	end
	return columns
end

local function checkKit(): boolean
	local ok = true
	print("== The kit: one module at a time")
	print(
		"  Module         Class  Tallest  Hides a mech  Low cover  Steepest ramp  Lift ground  Ways out  Blocks the view through"
	)
	local outlines: { { number } } = {}
	for _, module in Kit.modules do
		local field = raster({ { name = module.name, x = 0, z = 0, turns = 0, pieces = module.pieces } })
		local open = openCells(field)
		local tallest, hard, low, steepest = 0, 0, 0, 0
		for _, piece in module.pieces do
			tallest = math.max(tallest, piece.y0 + piece.h)
			if piece.kind == "ramp" then
				steepest = math.max(steepest, math.deg(math.atan2(piece.h, piece.d)))
			elseif piece.kind == "box" and piece.y0 == 0 then
				if piece.h >= HARD then
					hard += 1
				elseif piece.h <= 60 then
					low += 1
				else
					ok = false
					print(`  FAIL {module.name}: a piece {piece.h} studs tall neither hides a mech nor is low cover`)
				end
			end
			local reach = math.sqrt(piece.w ^ 2 + piece.d ^ 2) / 2
			local c, s = math.abs(math.cos(piece.rot)), math.abs(math.sin(piece.rot))
			local halfX, halfZ = (piece.w * c + piece.d * s) / 2, (piece.w * s + piece.d * c) / 2
			if math.abs(piece.x) + halfX > 331 or math.abs(piece.z) + halfZ > 331 then
				ok = false
				print(`  FAIL {module.name}: a piece at ({piece.x}, {piece.z}) reaches into the outer 70 studs`)
			end
			assert(reach > 0)
		end
		-- The lift ground: 200 studs square, level, nothing on it or over it.
		local pad = true
		for z = module.pad.z - 95, module.pad.z + 95, CELL do
			for x = module.pad.x - 95, module.pad.x + 95, CELL do
				local index = cellOf(x, z) :: number
				if field.ground[index] ~= 0 or field.low[index] then
					pad = false
				end
			end
		end
		-- Ways out: how many of the four sides a mech can reach from the lift ground.
		local seconds = travel(field, open, { cellOf(module.pad.x, module.pad.z) :: number })
		local exits = 0
		for _, side in { { 0, 390 }, { 0, -390 }, { 390, 0 }, { -390, 0 } } do
			if seconds[cellOf(side[1], side[2]) :: number] < math.huge then
				exits += 1
			end
		end
		if not pad or exits < 2 or steepest > 45.5 then
			ok = false
		end
		-- How much of the view straight through its middle 400 studs it blocks at 69 studs up, in both directions.
		local blocked, lines = 0, 0
		for offset = -200, 200, 20 do
			for _, way in { { 1, 0 }, { 0, 1 } } do
				lines += 1
				local x, z = way[2] * offset - way[1] * 400, way[1] * offset - way[2] * 400
				if clearRun(field, x, z, way[1], way[2], 69, 800) < 800 then
					blocked += 1
				end
			end
		end
		print(
			string.format(
				"  %-14s %-6s %-8d %-13d %-10d %-14s %-12s %d of 4    %d%%",
				module.name,
				module.class,
				tallest,
				hard,
				low,
				if steepest > 0 then string.format("%.0f degrees", steepest) else "none",
				if pad then "ok" else "FAIL",
				exits,
				blocked / lines * 100
			)
		)
		table.insert(outlines, outline(field, 0, 0))
	end
	-- Outline: no two modules may look alike from the side. Compare every pair, in the closer of the two views.
	local closest, pair = math.huge, ""
	for a = 1, #outlines do
		for b = a + 1, #outlines do
			local half = #outlines[a] // 2
			local least = math.huge
			for _, shift in { 0, half } do
				for _, flip in { false, true } do
					local sum = 0
					for column = 1, #outlines[a] do
						local other = (column - 1 + shift) % #outlines[a] + 1
						if flip then
							other = (other - 1) // half * half + (half - (other - 1) % half)
						end
						sum += math.abs(outlines[a][column] - outlines[b][other])
					end
					least = math.min(least, sum / #outlines[a])
				end
			end
			if least < closest then
				closest, pair = least, `{Kit.modules[a].name} and {Kit.modules[b].name}`
			end
		end
	end
	print(
		`  Most alike from the side: {pair}, {math.round(closest)} studs apart on average (under 25 would be too alike)`
	)
	return ok and closest >= 25
end

-- Place file ------------------------------------------------------------------------------------------------------

local Instance = roblox.Instance
local Vector3 = (roblox :: any).Vector3
local CFrame = (roblox :: any).CFrame
local Color3 = (roblox :: any).Color3
local Enum = (roblox :: any).Enum

local function part(parent: any, class: string, name: string, size: any, cframe: any, grey: number): any
	local made = Instance.new(class)
	made.Name = name
	made.Anchored = true
	made.Size = size
	made.CFrame = cframe
	made.Color = Color3.fromRGB(grey, grey, grey)
	made.Material = Enum.Material.SmoothPlastic
	made.TopSurface = Enum.SurfaceType.Smooth
	made.BottomSurface = Enum.SurfaceType.Smooth
	made.Parent = parent
	return made
end

local function writePlace(path: string, placed: { Placed }, layout: Layout)
	local game = Instance.new("DataModel")
	local workspace = game:GetService("Workspace")
	local arena = Instance.new("Model")
	arena.Name = "GreyboxRemake"
	arena.Parent = workspace

	local floor = Instance.new("Folder")
	floor.Name = "Floor"
	floor.Parent = arena
	for z = -2400, 2400, 1600 do
		for x = -2400, 2400, 1600 do
			part(floor, "Part", "Floor", Vector3.new(1600, 8, 1600), CFrame.new(x, -4, z), 150)
		end
	end
	local wall = Instance.new("Folder")
	wall.Name = "HangarWall"
	wall.Parent = arena
	for segment = 0, 71 do
		local angle = segment * math.pi / 36
		local cframe = CFrame.new(math.sin(angle) * (RADIUS + 30), 150, math.cos(angle) * (RADIUS + 30))
			* CFrame.Angles(0, angle, 0)
		part(wall, "Part", "Wall", Vector3.new(285, 300, 60), cframe, 90)
	end

	for _, group in placed do
		local model = Instance.new("Model")
		model.Name = group.name
		model.Parent = arena
		for _, piece in group.pieces do
			local middle = piece.y0 + piece.h / 2
			local cframe = CFrame.new(piece.x, middle, piece.z) * CFrame.Angles(0, piece.rot, 0)
			local size = Vector3.new(piece.w, piece.h, piece.d)
			if piece.kind == "ramp" then
				-- A wedge is tall at its back, which is +Z, the way a ramp here rises.
				part(model, "WedgePart", "Ramp", size, cframe, 185)
			elseif piece.kind == "over" then
				part(model, "Part", "Overhead", size, cframe, 110)
			else
				part(
					model,
					"Part",
					if piece.h >= HARD then "HardCover" else "LowCover",
					size,
					cframe,
					if piece.h >= HARD then 120 else 165
				)
			end
		end
	end

	-- The markers the game's code looks for, so the same slots would work with ArenaRotation.
	local slots = Instance.new("Folder")
	slots.Name = "ModuleSlots"
	slots.Parent = arena
	for index, slot in layout.slots do
		local marker = part(
			slots,
			"Part",
			string.format("Slot%02d", index),
			Vector3.new(4, 4, 4),
			CFrame.new(slot.x, 2, slot.z),
			255
		)
		marker.Transparency = 1
		marker.CanCollide = false
	end

	-- Something to judge sizes by: a block as big as a mech (100 tall, 60 wide) on every plaza, and one in the middle.
	local scale = Instance.new("Folder")
	scale.Name = "MechSizedBlocks"
	scale.Parent = arena
	for index, plaza in layout.plazas do
		local block = part(
			scale,
			"Part",
			string.format("Mech%02d", index),
			Vector3.new(60, 100, 40),
			CFrame.new(plaza.x + 150, 50, plaza.z + 150),
			235
		)
		block.CanCollide = false
	end
	local spawn = Instance.new("SpawnLocation")
	spawn.Name = "Start"
	spawn.Anchored = true
	spawn.Size = Vector3.new(20, 1, 20)
	spawn.CFrame = CFrame.new(layout.plazas[1].x, 0.5, layout.plazas[1].z)
	spawn.Parent = workspace

	fs.writeFile(path, roblox.serializePlace(game))
end

-- Main ------------------------------------------------------------------------------------------------------------

local function pads(placed: { Placed }): { { x: number, z: number } }
	local found = {}
	for _, group in placed do
		local name = string.match(group.name, "^Slot%d+_(.+)$")
		if name then
			for _, module in Kit.modules do
				if module.name == name then
					local px, pz = rotate(module.pad.x, module.pad.z, group.turns * math.pi / 2)
					table.insert(found, { x = group.x + px, z = group.z + pz })
				end
			end
		end
	end
	return found
end

local function dump(path: string, field: Field, layout: Layout, placed: { Placed }, report: Report)
	local rows = {}
	for iz = 0, N - 1 do
		local row = table.create(N)
		for ix = 0, N - 1 do
			local index = iz * N + ix + 1
			row[ix + 1] = math.round(math.max(field.ground[index], field.high[index] or 0))
		end
		table.insert(rows, row)
	end
	local names = {}
	for _, group in placed do
		table.insert(names, { name = group.name, x = group.x, z = group.z })
	end
	fs.writeFile(
		path,
		serde.encode(
			"json",
			{ cell = CELL, radius = RADIUS, heights = rows, layout = layout, groups = names, report = report }
		)
	)
end

if not fs.isDir("build") then
	fs.writeDir("build")
end

if process.args[1] == "heights" then
	local data = serde.decode("json", fs.readFile(process.args[2]))
	assert(data.cell == CELL and #data.heights == N, `The height map must have {N} rows of {N} cells of {CELL} studs`)
	local field: Field = { ground = table.create(N * N, 0), low = {}, high = {} }
	for iz, row in data.heights do
		for ix, height in row do
			field.ground[(iz - 1) * N + ix] = height
		end
	end
	printReport(process.args[2], check(field, data.pads or {}, 1))
	return
end

local kitOk = checkKit()

local remake = pinwheelLayout()
local today = gridLayout()
print(`\nPinwheel: {#remake.slots} slots and {#remake.plazas} plazas. Grid: {#today.slots} slots.`)

local rolls = tonumber(process.args[1]) or 3
local totals: { [string]: { Report } } = { Pinwheel = {}, Grid = {} }
for seed = 1, rolls do
	for name, layout in { Pinwheel = remake, Grid = today } do
		local placed = roll(layout, seed, name == "Pinwheel")
		local field = raster(placed)
		local report = check(field, pads(placed), seed)
		table.insert(totals[name], report)
		printReport(`{name}, roll {seed}`, report)
		if seed == 1 then
			dump(`build/greybox-{string.lower(name)}.json`, field, layout, placed, report)
			if name == "Pinwheel" then
				writePlace("build/greybox-remake.rbxl", placed, layout)
			end
		end
	end
end

print(`\n== Worst of {rolls} rolls`)
for name, reports in totals do
	local longest, sealed, far, cross, long = 0, 0, 0, 0, 0
	for _, report in reports do
		long = math.max(long, report.longLines)
		longest = math.max(longest, report.longest)
		sealed = math.max(sealed, report.sealed)
		far = math.max(far, report.coverFar)
		cross = math.max(cross, report.cross)
	end
	print(
		string.format(
			"  %-9s longest clear shot %d studs, lines over 2,000 studs %.0f%%, closed-off ground %.1f%%, ground over 300 studs from cover %.0f%%, furthest trip %d seconds",
			name,
			longest,
			long * 100,
			sealed * 100,
			far * 100,
			cross
		)
	)
end

if not kitOk then
	print("\nFAILED: the kit breaks one of its own rules, see above")
	process.exit(1)
end
