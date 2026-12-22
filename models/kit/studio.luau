-- Puts the models that models/kit/studio.py wrote into the place. Run it in Studio, in a local copy of the place, never in
-- the shared Team Create place, while the jobs folder is served on this computer or synced by Rojo (see fetch below).
-- Studio only uploads from a place of an experience the signed-in account owns. Upload there, collect the MESH lines into
-- models/assets.json, write the jobs again (they then carry only asset IDs) and run this in the local copy of the game.
--
-- It builds, for every job:
-- - ReplicatedStorage.PartModels.<part ID>: an invisible `Root` at the part's middle as the PrimaryPart, and one folder for
--   each paint channel with its mesh, named `Body_<channel>` and welded to the root. src/shared/PartBlock.luau reads this.
-- - ReplicatedStorage.CrateCases.<crate ID>: a `Body` and a `Lid` model, each with such a root, and how the lid opens as
--   attributes. src/client/CrateModels.luau shows these.
-- A model this script already built is skipped, so a run that stopped can start again. Set ONLY to redo some by name.
local BASE = "http://localhost:8790/"
local ONLY: { string }? = nil
-- True uploads the meshes and prints their IDs without adding anything to the place, for a place that must not change,
-- such as a Team Create place. Then build the models from the IDs in a local copy.
local UPLOAD_ONLY = false
-- Meshes uploaded before, as "<model>.<channel>" to asset ID. Uploads in this run are added to it.
local KNOWN: { [string]: number } = {}
-- Called after each job, such as to save KNOWN.
local AFTER_JOB: (() -> ())? = nil

local AssetService = game:GetService("AssetService")
local HttpService = game:GetService("HttpService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerStorage = game:GetService("ServerStorage")
local StudioService = game:GetService("StudioService")

local function vector(list: { number }): Vector3
	return Vector3.new(list[1], list[2], list[3])
end

-- Makes a MeshPart from an uploaded mesh. A new upload can take a moment before it loads.
local function partFrom(asset: number): MeshPart
	local last
	for _ = 1, 20 do
		-- A box is all a mesh ever needs: src/shared/PartBlock.luau uses it for body parts, and nothing else gets hit.
		local ok, part = pcall(function()
			local options = { CollisionFidelity = Enum.CollisionFidelity.Box }
			return AssetService:CreateMeshPartAsync(Content.fromAssetId(asset), options)
		end)
		if ok then
			return part
		end
		last = part
		task.wait(3)
	end
	error(`mesh {asset} didn't load: {last}`)
end

local ALPHABET = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/"
local DIGITS: { [number]: number } = {}
for i = 1, 64 do
	DIGITS[string.byte(ALPHABET, i)] = i - 1
end

-- The bytes of a base64 text.
local function decode(text: string): buffer
	local clean = string.gsub(text, "=", "")
	local out = buffer.create(#clean * 3 // 4)
	local at, bits, value = 0, 0, 0
	for i = 1, #clean do
		value = bit32.bor(bit32.lshift(value, 6), DIGITS[string.byte(clean, i)])
		bits += 6
		if bits >= 8 then
			bits -= 8
			buffer.writeu8(out, at, bit32.band(bit32.rshift(value, bits), 255))
			at += 1
		end
	end
	return out
end

local function options(name: string)
	return {
		CreatorId = StudioService:GetUserId(),
		CreatorType = Enum.AssetCreatorType.User,
		Name = name,
		Description = "Mecha Protocol model piece, built by models/kit from its script.",
	}
end

-- Uploads one mesh from its points, and returns its asset ID.
local function upload(name: string, mesh): number
	local editable = AssetService:CreateEditableMesh()
	local points, normals, corners = mesh.v, mesh.n, mesh.f
	local vertexIds, normalIds = {}, {}
	for i = 1, #points, 3 do
		table.insert(vertexIds, editable:AddVertex(Vector3.new(points[i], points[i + 1], points[i + 2])))
	end
	for i = 1, #normals, 3 do
		table.insert(normalIds, editable:AddNormal(Vector3.new(normals[i], normals[i + 1], normals[i + 2])))
	end
	if mesh.bones then
		-- Only showpiece parts have bones, see models/kit/bones.py.
		local boneIds = {}
		for _, bone in mesh.bones do
			local at = CFrame.new(bone[2], bone[3], bone[4])
			table.insert(boneIds, editable:AddBone({ Name = bone[1], CFrame = at }))
		end
		for i, pairsOf in mesh.w do
			local own, weights, total = {}, {}, 0
			for k = 1, #pairsOf, 2 do
				table.insert(own, boneIds[pairsOf[k] + 1])
				total += pairsOf[k + 1]
			end
			for k = 2, #pairsOf, 2 do
				table.insert(weights, pairsOf[k] / total)
			end
			editable:SetVertexBones(vertexIds[i], own)
			editable:SetVertexBoneWeights(vertexIds[i], weights)
		end
	end
	local uvIds, colorIds = {}, {}
	for i = 1, #(mesh.t or {}), 2 do
		table.insert(uvIds, editable:AddUV(Vector2.new(mesh.t[i], mesh.t[i + 1])))
	end
	for _, color in mesh.k or {} do
		table.insert(colorIds, editable:AddColor(Color3.fromHex(color), 1))
	end
	-- Each corner is a point and a normal, three corners to a triangle.
	for i = 1, #corners, 6 do
		local face = editable:AddTriangle(
			vertexIds[corners[i] + 1],
			vertexIds[corners[i + 2] + 1],
			vertexIds[corners[i + 4] + 1]
		)
		editable:SetFaceNormals(
			face,
			{ normalIds[corners[i + 1] + 1], normalIds[corners[i + 3] + 1], normalIds[corners[i + 5] + 1] }
		)
		-- The first of this triangle's three corners, in the lists that have one number for each corner.
		local first = (i - 1) // 2 + 1
		if mesh.tf then
			local own = mesh.tf
			editable:SetFaceUVs(face, { uvIds[own[first] + 1], uvIds[own[first + 1] + 1], uvIds[own[first + 2] + 1] })
		end
		if mesh.kf then
			local own = mesh.kf
			editable:SetFaceColors(
				face,
				{ colorIds[own[first] + 1], colorIds[own[first + 1] + 1], colorIds[own[first + 2] + 1] }
			)
		end
	end
	local result, asset = AssetService:CreateAssetAsync(editable, Enum.AssetType.Mesh, options(name))
	editable:Destroy()
	assert(result == Enum.CreateAssetResult.Success, `{name}: upload failed: {result} {asset}`)
	return asset
end

-- Reads one job, or one tile of a picture. It is set further down.
local fetch: (name: string) -> any

-- Uploads the pictures of a showpiece that have no ID yet.
local function uploadImages(spec)
	for name, picture in spec.images or {} do
		local key = `Image.{name}`
		if picture.asset or KNOWN[key] then
			KNOWN[key] = picture.asset or KNOWN[key]
			continue
		end
		local image = AssetService:CreateEditableImage({ Size = Vector2.new(picture.wide, picture.high) })
		for i = 1, picture.tiles do
			local tile = fetch(`{name}_{i}`)
			image:WritePixelsBuffer(Vector2.new(tile.x, tile.y), Vector2.new(tile.wide, tile.high), decode(tile.data))
			task.wait()
		end
		local result, asset = AssetService:CreateAssetAsync(image, Enum.AssetType.Image, options(name))
		image:Destroy()
		assert(result == Enum.CreateAssetResult.Success, `{name}: upload failed: {result} {asset}`)
		KNOWN[key] = asset
		print(`MESH {key} {asset}`)
	end
end

-- Puts a showpiece's pictures on one of its meshes. Where the color picture is see-through, the player's paint shows.
local function dress(part: MeshPart, look)
	local surface = Instance.new("SurfaceAppearance")
	surface.AlphaMode = Enum.AlphaMode.Overlay
	surface.ColorMapContent = Content.fromAssetId(KNOWN[`Image.{look.color}`])
	if look.normal then
		surface.NormalMapContent = Content.fromAssetId(KNOWN[`Image.{look.normal}`])
	end
	if look.glow then
		surface.EmissiveMaskContent = Content.fromAssetId(KNOWN[`Image.{look.glow}`])
		surface.EmissiveTint = Color3.fromHex(look.tint)
		surface.EmissiveStrength = look.strength
	end
	surface.Parent = part
end

-- Builds one model with its root at the origin and every mesh where the kit put it.
local function build(spec): Model
	local model = Instance.new("Model")
	model.Name = spec.name
	-- Marks a model this script built, so a second run skips it but replaces an older one of the same name.
	model:SetAttribute("FromKit", true)
	local root = Instance.new("Part")
	root.Name = "Root"
	root.Size = Vector3.one
	root.Transparency = 1
	root.CanCollide, root.CanTouch, root.CanQuery = false, false, false
	root.Anchored = true
	root.CFrame = CFrame.new()
	root.Parent = model
	model.PrimaryPart = root
	if spec.muzzle then
		-- Where shots start. src/shared/Barrel.luau looks for it.
		local muzzle = Instance.new("Attachment")
		muzzle.Name = "Muzzle"
		muzzle.Position = vector(spec.muzzle)
		muzzle.Parent = root
	end
	uploadImages(spec)
	for _, mesh in spec.meshes do
		local asset = mesh.asset or KNOWN[`{spec.name}.{mesh.c}`] or upload(`{spec.name}.{mesh.c}`, mesh)
		KNOWN[`{spec.name}.{mesh.c}`] = asset
		print(`MESH {spec.name}.{mesh.c} {asset}`)
		local part = partFrom(asset)
		-- `Primary.Wheels1` is a piece of the Primary channel that turns.
		local channel = string.match(mesh.c, "^%a+") :: string
		part.Name = `Body_{mesh.c}`
		if mesh.roller then
			-- src/shared/PartBlock.luau gives it a joint of its own, and src/client/Walk.luau rolls it.
			part:SetAttribute("Roller", true)
			part:SetAttribute("RollerDiameter", mesh.roller)
		end
		part.Size = part.MeshSize
		part.CFrame = CFrame.new(vector(mesh.p))
		part.Color = Color3.fromHex(mesh.color)
		part.Material = (Enum.Material :: any)[mesh.m]
		if mesh.look then
			dress(part, mesh.look)
		end
		for _, bone in mesh.bones or {} do
			-- The mesh follows the Bone of the same name inside it.
			if not part:FindFirstChild(bone[1]) then
				local made = Instance.new("Bone")
				made.Name = bone[1]
				made.CFrame = CFrame.new(bone[2], bone[3], bone[4])
				made.Parent = part
			end
		end
		part.Anchored = true
		part.CanCollide, part.CanTouch, part.CanQuery = false, false, false
		part.CastShadow = channel ~= "Detail" and channel ~= "Glow"
		local folder = model:FindFirstChild(channel) or Instance.new("Folder")
		folder.Name = channel
		folder.Parent = model
		part.Parent = folder
		local weld = Instance.new("WeldConstraint")
		weld.Part0, weld.Part1 = root, part
		weld.Parent = part
	end
	return model
end

local function folder(name: string): Instance
	local existing = ReplicatedStorage:FindFirstChild(name)
	if existing then
		return existing
	end
	local made = Instance.new("Folder")
	made.Name = name
	made.Parent = ReplicatedStorage
	return made
end

-- Never replaces a model this script didn't build, such as one of Danny's agent's: that one stays, and this one is dropped.
local function replace(parent: Instance, model: Model)
	local old = parent:FindFirstChild(model.Name)
	if old and not old:GetAttribute("FromKit") then
		warn(`KEPT {model.Name}: a model of that name is already there`)
		model:Destroy()
		return
	end
	if old then
		old:Destroy()
	end
	model.Parent = parent
end

local function run(job)
	if UPLOAD_ONLY then
		for _, spec in if job.part then { job.part } else { job.crate.body, job.crate.lid } do
			uploadImages(spec)
			for _, mesh in spec.meshes do
				local key = `{spec.name}.{mesh.c}`
				if not mesh.asset and not KNOWN[key] then
					KNOWN[key] = upload(key, mesh)
					print(`MESH {key} {KNOWN[key]}`)
				end
			end
		end
		return
	end
	if job.part then
		replace(folder("PartModels"), build(job.part))
		return
	end
	local spec = job.crate
	local model = Instance.new("Model")
	model.Name = spec.name
	model:SetAttribute("FromKit", true)
	local body, lid = build(spec.body), build(spec.lid)
	body.Name, lid.Name = "Body", "Lid"
	body.Parent, lid.Parent = model, model
	lid:PivotTo(CFrame.new(vector(spec.hinge)))
	model.PrimaryPart = body.PrimaryPart
	if spec.axis then
		model:SetAttribute("OpenAxis", vector(spec.axis))
		model:SetAttribute("OpenAngle", spec.angle)
	else
		model:SetAttribute("OpenSlide", vector(spec.slide))
	end
	replace(folder("CrateCases"), model)
end

-- The jobs come from ServerStorage.ModelJobs when Rojo synced the jobs folder there (each .json becomes a ModuleScript),
-- and otherwise from the folder served on BASE.
local synced = ServerStorage:FindFirstChild("ModelJobs")
function fetch(name: string): any
	if synced then
		return require(synced:FindFirstChild(name) :: ModuleScript)
	end
	return HttpService:JSONDecode(HttpService:GetAsync(`{BASE}{name}.json`))
end

local names = ONLY or fetch("index")
local done, failed = 0, {}
for _, name in names do
	local crate = string.match(name, "^(%a+)Crate$") or (if name == "Rustbox" or name == "Lockbox" then name else nil)
	local holder = ReplicatedStorage:FindFirstChild(if crate then "CrateCases" else "PartModels")
	local there = holder and holder:FindFirstChild(crate or name)
	if there and there:GetAttribute("FromKit") and not ONLY and not UPLOAD_ONLY then
		continue
	end
	local ok, problem = pcall(function()
		run(fetch(name))
	end)
	if AFTER_JOB then
		AFTER_JOB()
	end
	if ok then
		done += 1
		print(`DONE {name}`)
	else
		table.insert(failed, name)
		warn(`FAILED {name}: {problem}`)
	end
end
print(`Built {done}, failed {#failed}: {table.concat(failed, ", ")}`)
