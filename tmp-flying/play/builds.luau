--!nonstrict
-- Test only. The mechs that the flying test builds, on the game's own grid: x is right, y is up, z is back (the front is
-- -z), one cell is 10 studs. Each part is placed by the lowest cell it takes, so this reads like a drawing.
return function(MechLayout, Grades)
	local TOP, BOTTOM, LEFT, RIGHT = 1, 2, 3, 4

	local function new()
		local build = {}
		local mech = {}
		-- Puts `id` on the side `face`, so that the lowest cell it takes is x, y, z. A gun is turned to face forward.
		function mech.add(id, face, x, y, z)
			local turn = nil
			if string.find(id, "[Gg]un") or string.find(id, "Cannon") then
				for turns = 0, 3 do
					local spot = MechLayout.gridSpot(id, { x = 0, y = 0, z = 0 }, face, turns)
					if spot.back.z > 0.99 then
						turn = if turns > 0 then turns else nil
						break
					end
				end
			end
			local _, taken = MechLayout.gridSpot(id, { x = 0, y = 0, z = 0 }, face, turn)
			local lx, ly, lz = math.huge, math.huge, math.huge
			for _, cell in taken do
				lx, ly, lz = math.min(lx, cell.x), math.min(ly, cell.y), math.min(lz, cell.z)
			end
			table.insert(build, {
				id = id,
				cell = { x = x - lx, y = y - ly, z = z - lz },
				face = face,
				turn = turn,
				parent = if #build > 0 then 1 else nil,
				grid = if #build == 0 then 10 else nil,
			})
		end
		-- A block of frames, each 2 cells each way, from x0 to x1 and so on. The first one is at the middle of the grid.
		function mech.frames(x0, x1, y0, y1, z0, z1)
			local list = {}
			for x = x0, x1 - 2, 2 do
				for y = y0, y1 - 2, 2 do
					for z = z0, z1 - 2, 2 do
						table.insert(list, { x, y, z })
					end
				end
			end
			table.sort(list, function(a, b)
				local function far(c)
					return math.abs(c[1] + 1) + math.abs(c[2]) * 3 + math.abs(c[3] + 1)
				end
				return far(a) < far(b)
			end)
			for _, at in list do
				mech.add("JunkFrame", TOP, at[1], at[2], at[3])
			end
		end
		mech.build = build
		return mech
	end

	local builds = {}
	local function make(name, fill)
		local mech = new()
		fill(mech)
		builds[name] = mech.build
	end

	-- Two legs, two machine guns and two thrusters under the body that push up.
	make("smallThruster", function(m)
		m.frames(-3, 3, 0, 2, -1, 1)
		m.frames(-1, 1, 0, 2, -3, -1)
		m.frames(-1, 1, 0, 2, 1, 3)
		m.add("JunkLeg", BOTTOM, 2, -5, -1)
		m.add("JunkLeg", BOTTOM, -3, -5, -1)
		m.add("JunkThruster", BOTTOM, -1, -2, -2)
		m.add("JunkThruster", BOTTOM, 0, -2, 1)
		m.add("JunkMachineGun", RIGHT, 3, 1, -2)
		m.add("JunkMachineGun", LEFT, -4, 1, -2)
	end)
	-- Two legs, two railguns and two thrusters under the body that push up.
	make("railFlyer", function(m)
		m.frames(-3, 3, 0, 2, -1, 1)
		m.frames(-1, 1, 0, 2, -3, -1)
		m.frames(-1, 1, 0, 2, 1, 3)
		m.add("JunkLeg", BOTTOM, 2, -5, -1)
		m.add("JunkLeg", BOTTOM, -3, -5, -1)
		m.add("JunkThruster", BOTTOM, -1, -2, -2)
		m.add("JunkThruster", BOTTOM, 0, -2, 1)
		m.add("JunkRailgun", RIGHT, 3, 1, -2)
		m.add("JunkRailgun", LEFT, -4, 1, -2)
	end)
	-- 80 wide and 110 high: 18 frames on four legs, two cannons and four thrusters.
	make("bigThruster", function(m)
		m.frames(-3, 3, 0, 6, -2, 2)
		m.add("JunkLeg", BOTTOM, -3, -5, -2)
		m.add("JunkLeg", BOTTOM, 2, -5, -2)
		m.add("JunkLeg", BOTTOM, -3, -5, 0)
		m.add("JunkLeg", BOTTOM, 2, -5, 0)
		m.add("JunkThruster", BOTTOM, -1, -2, -2)
		m.add("JunkThruster", BOTTOM, 0, -2, -2)
		m.add("JunkThruster", BOTTOM, -1, -2, 1)
		m.add("JunkThruster", BOTTOM, 0, -2, 1)
		m.add("JunkCannon", RIGHT, 3, 4, -2)
		m.add("JunkCannon", LEFT, -4, 4, -2)
	end)
	-- Too heavy for its one thruster: two heavy frames.
	make("tooHeavy", function(m)
		m.frames(-1, 1, 0, 2, -1, 1)
		m.add("HeavyJunkFrame", RIGHT, 1, 0, -1)
		m.add("HeavyJunkFrame", LEFT, -3, 0, -1)
		m.add("JunkLeg", BOTTOM, 2, -5, -1)
		m.add("JunkLeg", BOTTOM, -3, -5, -1)
		m.add("JunkThruster", BOTTOM, -1, -2, -1)
		m.add("JunkMachineGun", RIGHT, 3, 1, -1)
	end)
	make("twoRotor", function(m)
		m.frames(-1, 1, 0, 2, -4, 4)
		m.add("JunkRotor", TOP, -3, 2, -6)
		m.add("JunkRotor", TOP, -3, 2, 0)
		m.add("JunkMachineGun", RIGHT, 1, 0, -3)
		m.add("JunkMachineGun", LEFT, -2, 0, -3)
	end)
	-- 200 studs long, as the request asked, which is past the 120 a player may build.
	make("fourRotor", function(m)
		m.frames(-1, 1, 0, 2, -10, 10)
		-- An arm under the foot of each rotor.
		for _, z in { -8, 6 } do
			m.frames(-5, -1, 0, 2, z, z + 2)
			m.frames(1, 5, 0, 2, z, z + 2)
		end
		m.add("JunkRotor", TOP, -6, 2, -10)
		m.add("JunkRotor", TOP, 0, 2, -10)
		m.add("JunkRotor", TOP, -6, 2, 4)
		m.add("JunkRotor", TOP, 0, 2, 4)
		m.add("JunkMachineGun", RIGHT, 1, 0, -3)
		m.add("JunkMachineGun", LEFT, -2, 0, -3)
	end)
	make("smallPlane", function(m)
		m.frames(-1, 1, 0, 2, -2, 2)
		m.add("JunkWing", RIGHT, 1, 0, -2)
		m.add("JunkWing", LEFT, -7, 0, -2)
		m.add("JunkMachineGun", TOP, 0, 2, -2)
		m.add("HeavyJunkCube", BOTTOM, -1, -1, -1)
		m.add("HeavyJunkCube", BOTTOM, 0, -1, -1)
		m.add("HeavyJunkCube", BOTTOM, -1, -1, 0)
		m.add("HeavyJunkCube", BOTTOM, 0, -1, 0)
	end)
	make("bigPlane", function(m)
		m.frames(-1, 1, 0, 2, -6, 6)
		for _, z in { -6, -1, 3 } do
			m.add("JunkWing", RIGHT, 1, 0, z)
			m.add("JunkWing", LEFT, -7, 0, z)
		end
		m.add("JunkMachineGun", TOP, -1, 2, -6)
		m.add("JunkMachineGun", TOP, 0, 2, -6)
		for z = -3, 2 do
			m.add("HeavyJunkCube", BOTTOM, -1, -1, z)
		end
		m.add("HeavyJunkCube", BOTTOM, 0, -1, -1)
		m.add("HeavyJunkCube", BOTTOM, 0, -1, 0)
	end)
	make("mixed", function(m)
		m.frames(-1, 1, 0, 2, -4, 4)
		m.add("JunkRotor", TOP, -3, 2, -3)
		m.add("JunkWing", RIGHT, 1, 0, -1)
		m.add("JunkWing", LEFT, -7, 0, -1)
		m.add("JunkMachineGun", BOTTOM, -1, -1, -4)
		for z = -1, 1 do
			m.add("HeavyJunkCube", BOTTOM, -1, -1, z)
			m.add("HeavyJunkCube", BOTTOM, 0, -1, z)
		end
	end)
	-- Both rotors on the right, both cannons and the heavy cubes on the left.
	make("lopsided", function(m)
		m.frames(-1, 1, 0, 2, -4, 4)
		m.frames(1, 3, 0, 2, -4, -2)
		m.frames(1, 3, 0, 2, 2, 4)
		m.add("JunkRotor", TOP, 0, 2, -6)
		m.add("JunkRotor", TOP, 0, 2, 0)
		m.add("JunkCannon", LEFT, -2, 0, -3)
		m.add("JunkCannon", LEFT, -2, 1, -3)
		for z = 1, 3 do
			m.add("HeavyJunkCube", LEFT, -2, 0, z)
			m.add("HeavyJunkCube", LEFT, -2, 1, z)
		end
	end)
	make("legsRotors", function(m)
		m.frames(-3, 3, 0, 2, -1, 1)
		m.frames(-1, 1, 0, 2, -3, -1)
		m.frames(-1, 1, 0, 2, 1, 3)
		m.add("JunkLeg", BOTTOM, 2, -5, -1)
		m.add("JunkLeg", BOTTOM, -3, -5, -1)
		m.add("JunkRotor", TOP, -3, 2, -6)
		m.add("JunkRotor", TOP, -3, 2, 0)
		m.add("JunkMachineGun", RIGHT, 3, 1, -1)
		m.add("JunkMachineGun", LEFT, -4, 1, -1)
	end)
	-- One mech for each grade with its rotor and both its wings, to look at the models: `gradeJunk` to `gradeForbidden`.
	for _, grade in Grades.names do
		make("grade" .. grade, function(m)
			m.frames(-1, 1, 0, 2, -6, 6)
			m.add(grade .. "Rotor", TOP, -3, 2, 0)
			m.add(grade .. "Wing", RIGHT, 1, 0, -5)
			m.add(grade .. "Wing", LEFT, -7, 0, -5)
		end)
	end
	return builds
end
