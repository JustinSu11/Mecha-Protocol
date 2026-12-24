-- Test mechs of the biggest size: 120 studs wide and long. `aside` moves everything that many cells to the right and `along`
-- to the back, as when a player only adds on to one side of the first block. 6 is the most: then the block that it turns
-- around is at its corner.
local function big(aside: number, along: number)
	local build, taken = {}, {}
	local function add(id: string, x: number, y: number, z: number, face: number)
		local key = `{x},{y},{z}`
		if not taken[key] then
			taken[key] = true
			table.insert(build, { id = id, cell = { x = x + aside, y = y, z = z + 1 + along }, face = face })
		end
	end
	-- Two square rings with a cross in each, at the heights of the walkways, joined by posts.
	for _, y in { -1, 3 } do
		for a = -6, 4, 2 do
			for _, b in { -6, 4 } do
				add("JunkFrame", a, y, b, 1)
				add("JunkFrame", b, y, a, 1)
			end
			add("JunkFrame", a, y, 0, 1)
			add("JunkFrame", 0, y, a, 1)
		end
	end
	add("JunkFrame", 0, 1, 0, 1)
	for _, x in { -6, 4 } do
		for _, z in { -6, 4 } do
			add("JunkFrame", x, 1, z, 1)
		end
	end
	for _, x in { -4, 2 } do
		for _, z in { -6, 0, 4 } do
			add("JunkLeg", x, -2, z, 2)
		end
	end
	return build
end
return { big = big }
