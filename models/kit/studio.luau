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
-- - ReplicatedStorage.LookModels.<look ID>: the pieces of a mech look, one mesh each with its pivot where the piece is
--   held, and its pictures. src/client/MechLooks.luau puts them on mechs.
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
			table.insert(boneIds, editable:AddBone({ Name = bone[1], CFrame = at, Virtual = false }))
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
	local colorIds = {}
	for i, color in mesh.k or {} do
		-- Only the meshes of effects say how solid each color is, see models/fx/shield.py.
		table.insert(colorIds, editable:AddColor(Color3.fromHex(color), if mesh.ka then mesh.ka[i] else 1))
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
		if mesh.kf then
			-- One number for each corner.
			local first, own = (i - 1) // 2 + 1, mesh.kf
			editable:SetFaceColors(
				face,
				{ colorIds[own[first] + 1], colorIds[own[first + 1] + 1], colorIds[own[first + 2] + 1] }
			)
		end
	end
	local result, asset = AssetService:CreateAssetAsync(editable, Enum.AssetType.Mesh, {
		CreatorId = StudioService:GetUserId(),
		CreatorType = Enum.AssetCreatorType.User,
		Name = name,
		Description = "Mecha Protocol model mesh, built by models/kit from its script.",
	})
	editable:Destroy()
	assert(result == Enum.CreateAssetResult.Success, `{name}: upload failed: {result} {asset}`)
	return asset
end

-- Uploads one picture of a look, and returns its asset ID.
local function uploadPicture(name: string, picture): number
	local size, color = Vector2.new(picture.size, picture.size), Color3.fromHex(picture.color)
	local pixels, at = buffer.create(picture.size * picture.size * 4), 0
	for i = 1, #picture.runs, 2 do
		for _ = 1, picture.runs[i + 1] do
			buffer.writeu8(pixels, at, math.round(color.R * 255))
			buffer.writeu8(pixels, at + 1, math.round(color.G * 255))
			buffer.writeu8(pixels, at + 2, math.round(color.B * 255))
			buffer.writeu8(pixels, at + 3, picture.runs[i])
			at += 4
		end
	end
	local image = AssetService:CreateEditableImage({ Size = size })
	image:WritePixelsBuffer(Vector2.zero, size, pixels)
	local result, asset = AssetService:CreateAssetAsync(image, Enum.AssetType.Image, {
		CreatorId = StudioService:GetUserId(),
		CreatorType = Enum.AssetCreatorType.User,
		Name = name,
		Description = "Mecha Protocol look picture, made by models/looks from its script.",
	})
	image:Destroy()
	assert(result == Enum.CreateAssetResult.Success, `{name}: upload failed: {result} {asset}`)
	return asset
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
		if mesh.belt then
			-- src/shared/PartBlock.luau gives it a joint around its pivot, and src/client/Walk.luau runs it.
			local back = CFrame.Angles(if mesh.belt.back == 1 then -math.pi else 0, 0, 0)
			part.PivotOffset = CFrame.new(vector(mesh.belt.at)) * back
			part:SetAttribute("Belt", true)
			part:SetAttribute("BeltSlide", mesh.belt.slide)
			part:SetAttribute("BeltTurn", mesh.belt.turn)
			part:SetAttribute("BeltPitch", mesh.belt.pitch)
		end
		if string.match(mesh.c, "%.Fork$") then
			-- src/shared/Fork.luau keeps it still while the wheel rolls.
			part:SetAttribute("Fork", true)
		end
		if string.match(mesh.c, "%.Fan$") then
			-- src/shared/PartBlock.luau gives it a joint of its own, and src/client/Walk.luau spins it.
			part:SetAttribute("Fan", true)
		end
		if string.match(mesh.c, "%.Scene$") then
			-- src/shared/Upright.luau turns it on walls and underneath.
			part:SetAttribute("InScene", true)
		end
		part.Size = part.MeshSize
		part.CFrame = CFrame.new(vector(mesh.p))
		part.Color = Color3.fromHex(mesh.color)
		part.Material = (Enum.Material :: any)[mesh.m]
		-- How far one can see through it, from the CLEAR of its script.
		part.Transparency = mesh.clear or 0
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
		-- models/kit/build.py marks the meshes that a shadow doesn't need.
		part.CastShadow = channel ~= "Detail" and channel ~= "Glow" and not mesh.flat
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

-- The pieces of a look, loose and each named after what it is.
local function buildLook(spec): Model
	local model = Instance.new("Model")
	model.Name = string.gsub(spec.name, "Look$", "")
	model:SetAttribute("FromKit", true)
	for _, mesh in spec.meshes do
		local key = `{spec.name}.{mesh.c}`
		local asset = mesh.asset or KNOWN[key] or upload(key, mesh)
		KNOWN[key] = asset
		print(`MESH {key} {asset}`)
		local part = partFrom(asset)
		part.Name = mesh.c
		part.Size = part.MeshSize
		part.PivotOffset = CFrame.new(-vector(mesh.p))
		part.Color = Color3.fromHex(mesh.color)
		part.Material = (Enum.Material :: any)[mesh.m]
		part.Anchored = true
		part.CanCollide, part.CanTouch, part.CanQuery = false, false, false
		part.Parent = model
	end
	for _, picture in spec.pictures or {} do
		local key = `{spec.name}.{picture.c}`
		local asset = picture.asset or KNOWN[key] or uploadPicture(key, picture)
		KNOWN[key] = asset
		print(`MESH {key} {asset}`)
		if picture.c == "Grid" then
			-- Lies on the sides of the body cubes, as strong as in the preview that Justin approved.
			local grid = Instance.new("Texture")
			grid.Texture, grid.Transparency = `rbxassetid://{asset}`, 0.7
			grid.Name, grid.Parent = picture.c, model
		else
			-- The light that climbs over the walls.
			local band = Instance.new("Beam")
			band.Texture, band.TextureMode, band.TextureLength = `rbxassetid://{asset}`, Enum.TextureMode.Stretch, 1
			band.TextureSpeed, band.Segments, band.FaceCamera = 0, 1, false
			band.Color = ColorSequence.new(Color3.fromRGB(143, 212, 255))
			band.LightEmission, band.LightInfluence = 1, 0
			band.Name, band.Parent = picture.c, model
		end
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
		for _, spec in
			if job.part then { job.part } elseif job.look then { job.look } else { job.crate.body, job.crate.lid }
		do
			for _, mesh in spec.meshes do
				local key = `{spec.name}.{mesh.c}`
				if not mesh.asset and not KNOWN[key] then
					KNOWN[key] = upload(key, mesh)
					print(`MESH {key} {KNOWN[key]}`)
				end
			end
			for _, picture in spec.pictures or {} do
				local key = `{spec.name}.{picture.c}`
				if not picture.asset and not KNOWN[key] then
					KNOWN[key] = uploadPicture(key, picture)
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
	if job.look then
		replace(folder("LookModels"), buildLook(job.look))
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
local function fetch(name: string)
	if synced then
		return require(synced:FindFirstChild(name) :: ModuleScript)
	end
	return HttpService:JSONDecode(HttpService:GetAsync(`{BASE}{name}.json`))
end

local names = ONLY or fetch("index")
local done, failed = 0, {}
for _, name in names do
	local crate = string.match(name, "^(%a+)Crate$") or (if name == "Rustbox" or name == "Lockbox" then name else nil)
	local look = string.match(name, "^(%a+)Look$")
	local holder =
		ReplicatedStorage:FindFirstChild(if crate then "CrateCases" elseif look then "LookModels" else "PartModels")
	local there = holder and holder:FindFirstChild(crate or look or name)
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
