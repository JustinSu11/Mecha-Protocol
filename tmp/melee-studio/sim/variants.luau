--!nocheck
return function(builds, MechLayout)
	local V = { cloaked = {}, order = {} }
	local function copy(b) local n = {} for i, p in b do n[i] = table.clone(p); n[i].cell = table.clone(p.cell) end return n end
	-- Takes parts out by index and mends the parents.
	local function without(b, drop)
		local new, moved = {}, {}
		for i, p in b do
			if not drop[i] then
				local c = table.clone(p)
				c.parent = p.parent and moved[p.parent]
				table.insert(new, c); moved[i] = #new
			end
		end
		return new
	end
	local function at(b, x, y, z)
		for i, p in b do if p.cell.x == x and p.cell.y == y and p.cell.z == z and string.find(p.id, "Cube") then return i end end
		error(`none at {x} {y} {z}`)
	end
	local function add(name, b, cloak)
		V[name] = b; table.insert(V.order, name)
		if cloak then
			local c = copy(b)
			local best
			for i, p in c do if string.find(p.id, "Cube") then
				for _, cell in { { p.cell.x, p.cell.y + 1, p.cell.z } } do
					local try = copy(b); table.insert(try, { id = "JunkCloak", parent = i, cell = { x = cell[1], y = cell[2], z = cell[3] }, face = 1 })
					local ok, problems = pcall(MechLayout.problems, try)
					if ok and #problems == 0 and not best then best = try end
				end
			end end
			assert(best, "no cloak spot " .. name)
			V[name .. "C"] = best; V.cloaked[name .. "C"] = true; table.insert(V.order, name .. "C")
		end
	end
	local function thrusters(b, cells, id)
		local n = copy(b)
		for _, c in cells do table.insert(n, { id = "JunkThruster", parent = at(b, c[1], c[2], c[3]), cell = { x = c[1], y = c[2], z = c[3] + 1 }, face = 6 }) end
		return n
	end
	local buzz = builds.buzzsaw
	local L, R = -1, 0
	add("b2t", thrusters(buzz, { { L, 1, -1 }, { R, 1, -1 } }), true)
	add("b3t", thrusters(buzz, { { L, 1, -1 }, { R, 1, -1 }, { L, 2, -1 } }), true)
	local four = thrusters(buzz, { { L, 1, -1 }, { R, 1, -1 }, { L, 2, -1 }, { R, 2, -1 } })
	add("b4t", four, true)
	-- Without the top row of blades and the two rows of cubes that carry it.
	local top = {}
	for i, p in four do if p.cell.y >= 5 then top[i] = true end end
	add("b4t6", without(four, top), true)

	-- A build from a list of { id, x, y, z, face, turn? }. `tidy` works out what holds what.
	local function list(parts)
		local b = {}
		for i, p in parts do
			b[i] = { id = p[1], cell = { x = p[2], y = p[3], z = p[4] }, face = p[5] or 1, turn = p[6], parent = if i > 1 then 1 else nil, grid = if i == 1 then 10 else nil }
		end
		-- A parent that really touches, or the layout would complain.
		local links = MechLayout.links(b)
		local seen, order, moved = { [1] = true }, { 1 }, {}
		local n = 1
		while order[n] do
			for _, o in links[order[n]] do
				if not seen[o] and (MechLayout.holds(b[order[n]].id)) then seen[o] = true; b[o].parent = order[n]; table.insert(order, o) end
			end
			n += 1
		end
		assert(#order == #b, "loose parts: " .. (#b - #order) .. " " .. (function() local t = "" for i, p in b do if not seen[i] then t ..= p.id .. "@" .. p.cell.x .. "," .. p.cell.y .. "," .. p.cell.z .. " " end end return t end)())
		local out = {}
		for k, i in order do moved[i] = k; local c = table.clone(b[i]); c.parent = c.parent and moved[c.parent]; out[k] = c end
		return out
	end
	V.list = list
	local function car(o)
		local F, C = o.frame or "JunkFrame", o.cube or "CompactJunkCube"
		local p = { { F, -1, 0, 0 }, { F, -1, 0, 2 }, { F, -1, 0, -2 } }
		for _, y in o.prow or { 2, 4 } do table.insert(p, { o.prowFrame or F, -1, y, -2 }) end
		for _, c in o.back or {} do table.insert(p, { F, -1, c[1], c[2] }) end
		for _, z in { 2, -2 } do
			for _, side in { { 1, 4 }, { -2, 3 } } do
				table.insert(p, { C, side[1], 0, z, side[2] })
				table.insert(p, { "JunkWheel", side[1], -1, z, 2 })
				if o.wheels == 8 or (o.wheels == 6 and z == -2) then
					local out = if side[1] == 1 then 2 else -3
					table.insert(p, { C, out, 0, z, side[2] })
					table.insert(p, { "JunkWheel", out, -1, z, 2 })
				end
			end
		end
		for _, y in o.rows do table.insert(p, { "JunkBlade", 0, y, -4, 5 }); table.insert(p, { "JunkBlade", -1, y, -4, 5 }) end
		for _, c in o.thrusters or {} do table.insert(p, { "JunkThruster", c[1], c[2], c[3], 6 }) end
		for _, c in o.extra or {} do table.insert(p, c) end
		return list(p)
	end
	V.car = car
	local T2 = { { -1, 2, 1 }, { 0, 2, 1 } }
	local ok, err = pcall(function()
		add("n1", car({ rows = { 0, 2, 4 }, back = { { 2, 0 } }, thrusters = T2, wheels = 4 }), true)
		add("n2", car({ rows = { 0, 2, 4 }, back = { { 2, 0 } }, thrusters = T2, wheels = 6 }), true)
		add("n3", car({ rows = { 0, 2, 4 }, back = { { 2, 0 } }, thrusters = T2, wheels = 6, frame = "CompactJunkFrame" }), true)
		add("n4", car({ rows = { 1, 4 }, back = { { 2, 0 } }, thrusters = T2, wheels = 8 }), true)
	end)
	if not ok then print(err) end
	-- Bigger ones: a wide wall of frames in front, and the same body with four machine guns and as many frames more as the blades cost.
	local function big(guns, o)
		local CF = "CompactJunkFrame"
		local p = { { CF, -1, 0, 0 }, { CF, -1, 0, 2 }, { CF, -1, 0, -2 }, { CF, -1, 2, -2 }, { CF, -1, 4, -2 }, { CF, 1, 2, -2 }, { CF, -3, 2, -2 }, { CF, -1, 2, 0 } }
		if o.wide then table.insert(p, { CF, 1, 4, -2 }); table.insert(p, { CF, -3, 4, -2 }) end
		for _, z in { 2, -2 } do
			for _, side in { { 1, 4, 2 }, { -2, 3, -3 } } do
				table.insert(p, { "CompactJunkCube", side[1], 0, z, side[2] })
				table.insert(p, { "JunkWheel", side[1], -1, z, 2 })
				table.insert(p, { "CompactJunkCube", side[3], 0, z, side[2] })
				table.insert(p, { "JunkWheel", side[3], -1, z, 2 })
			end
		end
		for _, x in { -1, 0 } do table.insert(p, { "JunkThruster", x, 2, 1, 6 }) end
		if guns then
			for _, f in o.fill do table.insert(p, { CF, f[1], f[2], f[3] }) end
			table.insert(p, { "JunkMachineGun", 3, 2, -2, 4 }); table.insert(p, { "JunkMachineGun", -4, 2, -2, 3, 2 })
			table.insert(p, { "JunkMachineGun", 3, 3, -2, 4 }); table.insert(p, { "JunkMachineGun", -4, 3, -2, 3, 2 })
		else
			for _, c in o.blades do table.insert(p, { "JunkBlade", c[1], c[2], -4, 5 }) end
		end
		return list(p)
	end
	local ok2, err2 = pcall(function()
		local twelve = { { 0, 0 }, { -1, 0 }, { 0, 2 }, { -1, 2 }, { 0, 4 }, { -1, 4 }, { 1, 2 }, { -2, 2 }, { 2, 2 }, { -3, 2 }, { 1, 4 }, { -2, 4 } }
		add("big12", big(false, { wide = true, blades = twelve }), true)
		builds.bigGun = big(true, { wide = true, fill = { { -1, 4, 0 }, { 1, 2, 0 }, { -3, 2, 0 }, { 1, 4, 0 }, { -3, 4, 0 } } })
		add("bigGun", builds.bigGun)
	end)
	if not ok2 then print(err2) end
	return V
end
