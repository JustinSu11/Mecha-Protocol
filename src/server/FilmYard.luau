--!strict
-- A player in the hangar doesn't have the arena on their device (StreamingEnabled). This puts one clean piece of each kind of
-- scrap, and the cranes, where every device has them, for the stage of the crate film (FilmStage on the client).
local CollectionService = game:GetService("CollectionService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerStorage = game:GetService("ServerStorage")

local FilmYard = {}

local CRANES = { "Crane1", "Crane2", "Crane4" }

-- No tags and no scripts, so nothing in the game takes a copy for the real thing.
local function strip(copy: Instance)
	local all = copy:GetDescendants()
	table.insert(all, copy)
	for _, item in all do
		for _, tag in CollectionService:GetTags(item) do
			CollectionService:RemoveTag(item, tag)
		end
		if item:IsA("LuaSourceContainer") then
			item:Destroy()
		end
	end
end

local function addScrap(from: Instance, into: Folder)
	for _, item in from:GetDescendants() do
		local kind = item:GetAttribute("YardPiece")
		if item:IsA("MeshPart") and item.Archivable and typeof(kind) == "string" and not into:FindFirstChild(kind) then
			local copy = item:Clone()
			for _, child in copy:GetChildren() do
				if not child:IsA("SurfaceAppearance") then
					child:Destroy()
				end
			end
			strip(copy)
			copy.Name = kind
			copy.Anchored = true
			copy.Parent = into
		end
	end
end

-- Call once when the server starts. What the map doesn't have is left out.
function FilmYard.start(yard: Model)
	local folder = Instance.new("Folder")
	folder.Name = "FilmYard"
	local scrap = Instance.new("Folder")
	scrap.Name = "Scrap"
	scrap.Parent = folder
	addScrap(yard, scrap)
	-- Kinds that only other layouts of the arena have.
	local kit = ServerStorage:FindFirstChild("ScrapyardKit")
	if kit then
		addScrap(kit, scrap)
	end
	local arena = yard:FindFirstChild("Arena")
	local landmarks = arena and arena:FindFirstChild("Landmarks")
	for _, name in CRANES do
		local crane = landmarks and landmarks:FindFirstChild(name)
		if crane and crane.Archivable then
			local copy = crane:Clone()
			strip(copy)
			copy.Parent = folder
		end
	end
	folder.Parent = ReplicatedStorage
end

return FilmYard
