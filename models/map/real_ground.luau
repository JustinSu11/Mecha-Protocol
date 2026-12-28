--!nocheck
-- What arena_ground.luau builds, measured outside of Studio: how high the lowest air is over each cell of the terrain. Cliffs have
-- ledges, gaps and blocks that fell out, which the height map doesn't show. arena_far.py starts this and keeps the far backdrop
-- below what it says:
--
--   lune run models/map/real_ground.luau <folder of arena_export.py> <out file> <column> <columns>
--
-- A column is 125 squares of 32 x 32 cells from north to south, and the arena has 125 of them, 4 seconds each. The file has 32
-- bit numbers for each cell from west to east, and in there from north to south. Outside of the arena they are huge.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local process = require("@lune/process")
local roblox = require("@lune/roblox")
local serde = require("@lune/serde")

local CELL, SQUARE, SIDE, HALF = 4, 32, 4000, 8000
local folder, out, first, count = process.args[1], process.args[2], tonumber(process.args[3]), tonumber(process.args[4])
local AIR = roblox.Enum.Material.Air

local lows = buffer.create(count * SQUARE * SIDE * 4)
for i = 0, count * SQUARE * SIDE - 1 do
	buffer.writef32(lows, i * 4, 1e9)
end

local function decoded(_, text)
	local bytes = buffer.create(buffer.len(text) // 4 * 3)
	local at, held, bits = 0, 0, 0
	for i = 0, buffer.len(text) - 1 do
		local c = buffer.readu8(text, i)
		local digit = if c >= 97
			then c - 71
			elseif c >= 65 then c - 65
			elseif c >= 48 and c <= 57 then c + 4
			elseif c == 43 then 62
			elseif c == 47 then 63
			else nil
		if digit then
			held, bits = held * 64 + digit, bits + 6
			if bits >= 8 then
				bits -= 8
				buffer.writeu8(bytes, at, held // 2 ^ bits)
				held, at = held % 2 ^ bits, at + 1
			end
		end
	end
	return buffer.fromstring(buffer.readstring(bytes, 0, at))
end

local terrain = {
	SetMaterialColor = function() end,
	FillRegion = function() end,
	-- A square on the edge keeps what is outside of the arena: nothing.
	ReadVoxels = function(_, place)
		local size = place.Size / CELL
		local materials, fill = {}, {}
		for x = 1, size.X do
			materials[x], fill[x] = {}, {}
			for y = 1, size.Y do
				materials[x][y], fill[x][y] = table.create(size.Z, AIR), table.create(size.Z, 0)
			end
		end
		return materials, fill
	end,
	WriteVoxels = function(_, place, _, _, fill)
		local from = place.CFrame.Position - place.Size / 2
		local column, row = (from.X + HALF) / CELL - first * SQUARE, (from.Z + HALF) / CELL
		for x, sheet in fill do
			for z = 1, #sheet[1] do
				for y, line in sheet do
					local share = line[z]
					if share < 0.5 then
						local at = ((column + x - 1) * SIDE + row + z - 1) * 4
						if y > 1 then
							buffer.writef32(lows, at, from.Y + (y - 1 + share) * CELL)
						end
						break
					end
				end
			end
		end
	end,
}

local services = {
	EncodingService = {
		Base64Decode = decoded,
		DecompressBuffer = function(_, bytes)
			return buffer.fromstring(serde.decompress("zstd", buffer.tostring(bytes)))
		end,
	},
}
local names = setmetatable({}, {
	__index = function(_, name)
		return name
	end,
})
local env = { script = { Parent = names }, task = { wait = function() end }, workspace = { Terrain = terrain } }
for _, name in { "CFrame", "Color3", "Enum", "Instance", "Region3", "Vector3" } do
	env[name] = roblox[name]
end
env.game = {
	GetService = function(_, name)
		return services[name] or {}
	end,
}
local NAMES =
	{ "script", "task", "workspace", "game", "require", "CFrame", "Color3", "Enum", "Instance", "Region3", "Vector3" }
-- What a script finds as globals in Roblox are locals at its start here: with globals of its own it would take three times as long.
local function start(source)
	local values = {}
	for index, name in NAMES do
		values[index] = env[name]
	end
	local code =
		luau.compile(`local {table.concat(NAMES, ", ")} = ... {source}`, { optimizationLevel = 2, debugLevel = 0 })
	return luau.load(code, { codegenEnabled = true })(table.unpack(values, 1, #NAMES))
end
env.require = function(name)
	return start(fs.readFile(`{folder}/{name}.luau`))
end

-- Only its columns of squares, and without the pictures.
local source = fs.readFile((debug.info(1, "s") :: string):gsub("real_ground$", "arena_ground") .. ".luau")
local function change(from, to)
	local start, stop = source:find(from, 1, true)
	assert(start, `arena_ground.luau has no "{from}"`)
	source = source:sub(1, start - 1) .. to .. source:sub(stop + 1)
end
change("for x = 0, SIDE - SQUARE, SQUARE do", `for x = {first * SQUARE}, {(first + count - 1) * SQUARE}, SQUARE do`)
change("\n\ttextures()\n", "\n")
local yard = {
	GetPivot = function()
		return roblox.CFrame.new()
	end,
	Arena = {
		GetAttribute = function()
			return roblox.Vector3.zero
		end,
	},
}
start(source).write(yard)
fs.writeFile(out, buffer.tostring(lows))
