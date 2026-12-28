--!strict
-- What a 3D picture needs before it looks right. Roblox downloads a mesh the first time something shows it, and until
-- then a card's picture is black or empty. So a picture stays hidden behind the word LOADING until its meshes are here,
-- and the crates' meshes are fetched soon after joining, before a player opens the shop.
local ContentProvider = game:GetService("ContentProvider")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ScreenColors = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("ScreenColors"))

local TvScale = require(script.Parent:WaitForChild("TvScale"))

local Pictures = {}

-- How long after joining the crates are fetched, so that what a player needs to start comes first.
local AFTER_JOIN = 5
local BUSY_WAIT = 1
local LETTERS = 13
-- What the word takes over from the picture, so that it stands where the picture will be.
local PLACE = { "AnchorPoint", "Position", "Size", "SizeConstraint", "LayoutOrder", "ZIndex", "Visible" }

-- The meshes that are here, by their ID.
local here: { [string]: boolean } = {}
-- The word over each picture that still waits.
local words: { [ViewportFrame]: TextLabel } = {}

local function meshes(root: Instance): { string }
	local ids = {}
	for _, item in root:GetDescendants() do
		if item:IsA("MeshPart") and item.MeshId ~= "" then
			table.insert(ids, item.MeshId)
		end
	end
	return ids
end

local function isHere(root: Instance): boolean
	for _, id in meshes(root) do
		if not here[id] then
			return false
		end
	end
	return true
end

-- Yields until Roblox has tried every mesh under `root`. One that failed counts too, so no card waits for ever.
local function load(root: Instance)
	local ids = meshes(root)
	local worked = pcall(function()
		ContentProvider:PreloadAsync({ root })
	end)
	if worked then
		for _, id in ids do
			here[id] = true
		end
	end
end

-- Shows the picture again and takes the word away.
function Pictures.done(view: ViewportFrame)
	local word = words[view]
	if not word then
		return
	end
	words[view] = nil
	word:Destroy()
	view.ImageTransparency = 0
	view:SetAttribute("Loading", nil)
end

-- Call it after putting `model` into `view`. The view says `Loading` in an attribute while it waits.
function Pictures.show(view: ViewportFrame, model: Model)
	Pictures.done(view)
	if isHere(model) then
		return
	end
	view.ImageTransparency = 1
	view:SetAttribute("Loading", true)
	-- A ViewportFrame can't hold text, so the word is beside it.
	local word = Instance.new("TextLabel")
	word.BackgroundTransparency = 1
	word.FontFace = Font.fromEnum(Enum.Font.Oswald)
	word.Text = "LOADING"
	word.TextColor3 = Color3.fromHex(ScreenColors.list.dim)
	word.TextScaled = true
	local most = Instance.new("UITextSizeConstraint")
	TvScale.limit(most, LETTERS)
	most.Parent = word
	local function follow()
		word.AnchorPoint, word.Position, word.Size = view.AnchorPoint, view.Position, view.Size
		word.SizeConstraint, word.LayoutOrder = view.SizeConstraint, view.LayoutOrder
		word.ZIndex, word.Visible = view.ZIndex, view.Visible
	end
	follow()
	for _, name in PLACE do
		view:GetPropertyChangedSignal(name):Connect(follow)
	end
	word.Parent = view.Parent
	words[view] = word
	view.Destroying:Once(function()
		Pictures.done(view)
	end)
	task.spawn(function()
		load(model)
		-- The picture may show something else by now.
		if model.Parent == view then
			-- Roblox can keep the empty picture it drew before the meshes came. Putting the model in again draws it anew.
			model.Parent = nil
			model.Parent = view
			Pictures.done(view)
		end
	end)
end

local function isFighting(): boolean
	local mechs = workspace:FindFirstChild("Mechs")
	local mech = mechs and mechs:FindFirstChild(tostring(Players.LocalPlayer.UserId))
	return mech ~= nil and mech:GetAttribute("InMatch") == true
end

function Pictures.start()
	if not game:IsLoaded() then
		game.Loaded:Wait()
	end
	task.wait(AFTER_JOIN)
	while isFighting() do
		task.wait(BUSY_WAIT)
	end
	local crates = ReplicatedStorage:FindFirstChild("CrateCases")
	if crates then
		load(crates)
	end
end

return Pictures
