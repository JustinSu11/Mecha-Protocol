--!nocheck
-- The plugin that wreck_upload.py writes. In the game's place it uploads each mesh of the arena's wrecks and rocks once,
-- from the account that is signed in, and adds nothing to the place. It prints `MESH <name> <asset ID>` for each and
-- `MECHA WRECKS DONE` at the end. It keeps the IDs in its settings, so a run that stopped goes on where it was.
local AssetService = game:GetService("AssetService")
local EncodingService = game:GetService("EncodingService")
local HttpService = game:GetService("HttpService")
local StudioService = game:GetService("StudioService")

local PLACE = 0
-- One key for each round: under an old key, a mesh that changed keeps its old ID.
local KEPT = "MechaWrecks1"
local CORNER = 24

if game.PlaceId ~= PLACE or game:GetService("RunService"):IsRunning() then
	return
end

-- The mesh around its own middle.
local function build(blob, item)
	local mesh = AssetService:CreateEditableMesh()
	local points, normals, uvs = {}, {}, {}
	for index = 1, item.corners do
		local at = item.at + (index - 1) * CORNER
		local function float(k)
			return buffer.readf32(blob, at + k)
		end
		local function small(k)
			return buffer.readi8(blob, at + k)
		end
		points[index] = mesh:AddVertex(Vector3.new(float(0), float(4), float(8)))
		normals[index] = mesh:AddNormal(Vector3.new(small(12), small(13), small(14)).Unit)
		uvs[index] = mesh:AddUV(Vector2.new(float(16), float(20)))
	end
	local start = item.at + item.corners * CORNER
	for index = 0, item.triangles - 1 do
		local function corner(k)
			return buffer.readu16(blob, start + index * 6 + k * 2) + 1
		end
		local a, b, c = corner(0), corner(1), corner(2)
		local face = mesh:AddTriangle(points[a], points[b], points[c])
		mesh:SetFaceNormals(face, { normals[a], normals[b], normals[c] })
		mesh:SetFaceUVs(face, { uvs[a], uvs[b], uvs[c] })
	end
	return mesh
end

local function upload(mesh, name)
	for attempt = 1, 5 do
		local ok, result, id = pcall(function()
			return AssetService:CreateAssetAsync(mesh, Enum.AssetType.Mesh, {
				CreatorId = StudioService:GetUserId(),
				CreatorType = Enum.AssetCreatorType.User,
				Name = `Arena {name}`,
				Description = "Mecha Protocol arena mesh, built by models/map/wrecks.py.",
			})
		end)
		if ok and result == Enum.CreateAssetResult.Success then
			return id
		end
		warn(`MESH {name} attempt {attempt}: {result} {id}`)
		task.wait(attempt * 10)
	end
	return nil
end

task.defer(function()
	local ids = plugin:GetSetting(KEPT) or {}
	local texts = {}
	for index = 1, #script.Parent:GetChildren() - 2 do
		texts[index] = require(script.Parent[tostring(index)])
	end
	local packed = EncodingService:Base64Decode(buffer.fromstring(table.concat(texts)))
	local blob = EncodingService:DecompressBuffer(packed, Enum.CompressionAlgorithm.Zstd)
	local failed = 0
	for _, item in HttpService:JSONDecode(require(script.Parent["0"])) do
		if not ids[item.name] then
			local mesh = build(blob, item)
			ids[item.name] = upload(mesh, item.name)
			plugin:SetSetting(KEPT, ids)
			mesh:Destroy()
		end
		if ids[item.name] then
			print(`MESH {item.name} {ids[item.name]}`)
		else
			failed += 1
		end
	end
	print(`MECHA WRECKS DONE, {failed} failed`)
end)
