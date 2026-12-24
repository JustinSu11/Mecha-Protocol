--!strict
-- The leaders of the week's three best clans on a podium, beside the list of top clans.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Clans = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("Clans"))
local ShopUi = require(script.Parent:WaitForChild("ShopUi"))
local TvScale = require(script.Parent:WaitForChild("TvScale"))

local ClanPodium = {}

-- Each place, from the approved frame: the middle as a share of the free width, the top of its block and the pilot's
-- height as shares of the free height, and the block's color.
local SPOTS = {
	{ x = 0.5, y = 0.66, tall = 0.36, color = Color3.fromHex("#ffc93c") },
	{ x = 0.2, y = 0.72, tall = 0.28, color = Color3.fromHex("#c3cad4") },
	{ x = 0.8, y = 0.72, tall = 0.28, color = Color3.fromHex("#b5713a") },
}
local BLOCK_TALL = 0.055
local TAG_COLOR = Color3.fromHex("#7FE0FF")
-- The camera of each small 3D window: how far in front of the pilot, and how wide it sees, in studs and degrees.
local AWAY, VIEW_ANGLE = 11, 32

export type Podium = {
	-- Shows the first three of `rows`, or nothing for an empty list. `taken` is what the panel covers at the right.
	show: (rows: { Clans.BoardRow }, taken: number, tagSize: number) -> (),
}

-- Every leader's avatar that was loaded, by user ID.
local models: { [number]: Model } = {}

local function dress(view: ViewportFrame, user: number)
	if view:GetAttribute("Shows") == user then
		return
	end
	view:SetAttribute("Shows", user)
	view:ClearAllChildren()
	task.spawn(function()
		if not models[user] then
			local ok, model = pcall(Players.CreateHumanoidModelFromUserIdAsync, Players, user)
			if not ok then
				-- Tried again the next time the board opens.
				view:SetAttribute("Shows", nil)
				return
			end
			models[user] = model
		end
		if view:GetAttribute("Shows") ~= user then
			return
		end
		local world = Instance.new("WorldModel")
		world.Parent = view
		local model = models[user]:Clone()
		local box, size = model:GetBoundingBox()
		-- The avatar's middle in the middle of the view, facing it.
		model:PivotTo(CFrame.Angles(0, math.pi, 0) * box:ToObjectSpace(model:GetPivot()))
		model.Parent = world
		local camera = Instance.new("Camera")
		camera.FieldOfView = VIEW_ANGLE
		local back = AWAY * math.max(size.Y / 5.5, 0.6)
		camera.CFrame = CFrame.lookAt(Vector3.new(0, 0, back), Vector3.zero)
		camera.Parent = view
		view.CurrentCamera = camera
	end)
end

function ClanPodium.create(parent: Frame): Podium
	local stands: { { view: ViewportFrame, tag: TextLabel, block: TextLabel } } = {}
	for place, spot in SPOTS do
		local view = ShopUi.view(parent)
		view.AnchorPoint = Vector2.new(0.5, 1)
		view.LightDirection = Vector3.new(-1, -1, -2)
		local tag = ShopUi.label(parent, "", 22, ShopUi.fonts.number)
		tag.AnchorPoint = Vector2.new(0.5, 1)
		tag.TextColor3 = TAG_COLOR
		tag.TextXAlignment = Enum.TextXAlignment.Center
		tag.TextWrapped = false
		ShopUi.outline(tag)
		local block = ShopUi.label(parent, tostring(place), 22, ShopUi.fonts.title)
		block.AnchorPoint = Vector2.new(0.5, 0)
		block.BackgroundTransparency = 0
		block.BackgroundColor3 = spot.color
		block.TextColor3 = ShopUi.colors.ink
		block.TextXAlignment = Enum.TextXAlignment.Center
		stands[place] = { view = view, tag = tag, block = block }
	end
	return {
		show = function(rows: { Clans.BoardRow }, taken: number, tagSize: number)
			local room = TvScale.size(parent)
			local wide, high = room.X - taken, room.Y
			for place, stand in stands do
				local spot, row = SPOTS[place], rows[place]
				-- On an upright phone the panel takes the whole width.
				local isShown = row ~= nil and wide > 200
				stand.view.Visible, stand.tag.Visible, stand.block.Visible = isShown, isShown, isShown
				if not row or not isShown then
					continue
				end
				local x, y = wide * spot.x, high * spot.y
				local tall = high * spot.tall
				stand.view.Position = UDim2.fromOffset(x, y)
				stand.view.Size = UDim2.fromOffset(tall * 0.8, tall)
				stand.tag.Position = UDim2.fromOffset(x, y - tall)
				stand.tag.Size = UDim2.fromOffset(wide / 3, tagSize + 6)
				stand.tag.TextSize = ShopUi.text(tagSize)
				stand.tag.Text = `[{row.tag}]`
				stand.block.Position = UDim2.fromOffset(x, y)
				stand.block.Size = UDim2.fromOffset(wide * (if place == 1 then 0.26 else 0.21), high * BLOCK_TALL)
				stand.block.TextSize = ShopUi.text(tagSize)
				if row.leader and row.leader > 0 then
					dress(stand.view, row.leader)
				end
			end
		end,
	}
end

return ClanPodium
