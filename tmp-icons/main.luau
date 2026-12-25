--!strict
-- The plugin that pack.py writes. In the empty place icons-upload.rbxlx, and in no other, it uploads each of the 4 resource
-- pictures once, from the account that is signed in. It prints `IMAGE <name> <asset ID>` for each and `MECHA RESOURCES DONE` at the end.
-- It keeps the IDs in its settings, so a run that stopped goes on where it was. Then it checks that Roblox hands each one out.
local AssetService = game:GetService("AssetService")
local ContentProvider = game:GetService("ContentProvider")
local EncodingService = game:GetService("EncodingService")
local StudioService = game:GetService("StudioService")

local KEPT = "MechaResources4"

local mark = game:GetService("ServerStorage"):FindFirstChild("MechaResourcesUpload")
if game.PlaceId ~= 0 or not mark or game:GetService("RunService"):IsRunning() then
	return
end

local function upload(name: string, icon: { size: number, data: string }): number?
	local pixels = EncodingService:DecompressBuffer(
		EncodingService:Base64Decode(buffer.fromstring(icon.data)),
		Enum.CompressionAlgorithm.Zstd
	)
	local size = Vector2.new(icon.size, icon.size)
	local image = AssetService:CreateEditableImage({ Size = size })
	image:WritePixelsBuffer(Vector2.zero, size, pixels)
	for attempt = 1, 3 do
		local ok, result, id = pcall(function()
			return AssetService:CreateAssetAsync(image, Enum.AssetType.Image, {
				CreatorId = StudioService:GetUserId(),
				CreatorType = Enum.AssetCreatorType.User,
				Name = `Resource {name}`,
				Description = "Mecha Protocol menu picture from docs/screens/icons.",
			})
		end)
		if ok and result == Enum.CreateAssetResult.Success then
			image:Destroy()
			return id
		end
		warn(`IMAGE {name} attempt {attempt}: {result} {id}`)
		task.wait(attempt * 10)
	end
	image:Destroy()
	return nil
end

-- Asks Roblox for each picture, up to 4 minutes, because a new one is checked first.
local function check(ids: { [string]: number })
	for name, id in ids do
		local label = Instance.new("ImageLabel")
		label.Image = `rbxassetid://{id}`
		local status = "none"
		for _ = 1, 16 do
			ContentProvider:PreloadAsync({ label }, function(_, got: Enum.AssetFetchStatus)
				status = got.Name
			end)
			if status == "Success" then
				break
			end
			task.wait(15)
		end
		label:Destroy()
		print(`LOADED {name} {status}`)
	end
	print("MECHA RESOURCES CHECKED")
end

task.defer(function()
	local ids = plugin:GetSetting(KEPT) or {}
	local failed = 0
	for _, module in script.Parent.Icons:GetChildren() do
		local name = module.Name
		if not ids[name] then
			ids[name] = upload(name, require(module))
			plugin:SetSetting(KEPT, ids)
		end
		if ids[name] then
			print(`IMAGE {name} {ids[name]}`)
		else
			failed += 1
		end
	end
	print(`MECHA RESOURCES DONE, {failed} failed`)
	check(ids)
end)
