--!strict
-- Draws our screens bigger on a TV and in a big window: see TvFit. A UIScale multiplies offsets and text sizes, but AbsoluteSize, AbsolutePosition
-- and input positions stay in real pixels, so code that turns one into an offset divides it here first.
local GuiService = game:GetService("GuiService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local TextPx = require(Shared:WaitForChild("TextPx"))
local TvFit = require(Shared:WaitForChild("TvFit"))

local TvScale = {}

local NAME = "TvScale"

-- Until Roblox knows how big the screen is, it says one pixel, and every screen would come out as a phone's. The wait has
-- an end, so that a device that never says still gets its screens.
local LONGEST_WAIT = 5
local waited = 0
while waited < LONGEST_WAIT and (not workspace.CurrentCamera or workspace.CurrentCamera.ViewportSize.X <= 1) do
	waited += task.wait()
end

local screens: { [ScreenGui]: true } = {}
local limits: { [UITextSizeConstraint]: { most: number, least: number } } = {}

-- Worked out on every call, so it is right even before the screens hear of a change.
function TvScale.now(): number
	local camera = workspace.CurrentCamera
	-- Roblox's docs say to ask this to tell a TV apart, not IsTenFootInterface.
	local isTv = GuiService.ViewportDisplaySize == Enum.DisplaySize.Large
	local screen = if camera then camera.ViewportSize else Vector2.zero
	return TvFit.scale(isTv, screen.X, screen.Y)
end

-- Whether this is a phone, by its screen's short side.
function TvScale.isPhone(): boolean
	local camera = workspace.CurrentCamera
	local screen = if camera then camera.ViewportSize / TvScale.now() else Vector2.new(1280, 720)
	return TextPx.isPhone(screen.X, screen.Y)
end

-- How big something is, in the units that offsets use.
function TvScale.size(item: GuiBase2d): Vector2
	return item.AbsoluteSize / TvScale.now()
end

-- The size of a grid's cells. Under a UIScale a cell can end between two real pixels, and rounding them up would push the
-- last one of a full line to the next. So they get a little smaller there.
function TvScale.cell(width: number, height: number): UDim2
	return UDim2.fromOffset(if TvScale.now() % 1 == 0 then width else width - 2, height)
end

-- Real screen pixels in the units that offsets use.
function TvScale.at(point: Vector2): Vector2
	return point / TvScale.now()
end

-- How many real pixels one offset of something is, with every UIScale above it. A window can have one of its own.
function TvScale.of(item: Instance): number
	local scale = 1
	local at: Instance? = item
	while at do
		for _, child in at:GetChildren() do
			if child:IsA("UIScale") then
				scale *= child.Scale
			end
		end
		at = if at:IsA("ScreenGui") then nil else at.Parent
	end
	return scale
end

local function apply(gui: ScreenGui)
	local found = gui:FindFirstChild(NAME)
	local scale = TvScale.now()
	-- Other devices get no UIScale at all.
	if scale == 1 then
		if found then
			found:Destroy()
		end
		return
	end
	local made = if found and found:IsA("UIScale") then found else Instance.new("UIScale")
	made.Name = NAME
	made.Scale = scale
	made.Parent = gui
end

local function applyLimit(limit: UITextSizeConstraint, most: number, least: number)
	local scale = TvScale.now()
	limit.MaxTextSize, limit.MinTextSize = math.round(most * scale), math.round(least * scale)
end

-- Sets the biggest and smallest text of a label that fits its text to its box. A UIScale leaves these alone, so without
-- this the text stays small on a TV.
function TvScale.limit(limit: UITextSizeConstraint, most: number, least: number?)
	local small = least or 1
	-- A screen may set new sizes many times.
	if not limits[limit] then
		limit.Destroying:Connect(function()
			limits[limit] = nil
		end)
	end
	limits[limit] = { most = most, least = small }
	applyLimit(limit, most, small)
end

local function applyAll()
	for limit, sizes in limits do
		applyLimit(limit, sizes.most, sizes.least)
	end
	for gui in screens do
		apply(gui)
	end
end

-- Call for every ScreenGui we make. Roblox's own screens are left alone.
function TvScale.fit(gui: ScreenGui)
	screens[gui] = true
	gui.Destroying:Connect(function()
		screens[gui] = nil
	end)
	apply(gui)
end

local watched: RBXScriptConnection? = nil
local function watchCamera()
	if watched then
		watched:Disconnect()
	end
	local camera = workspace.CurrentCamera
	watched = if camera then camera:GetPropertyChangedSignal("ViewportSize"):Connect(applyAll) else nil
	applyAll()
end
GuiService:GetPropertyChangedSignal("ViewportDisplaySize"):Connect(applyAll)
workspace:GetPropertyChangedSignal("CurrentCamera"):Connect(watchCamera)
watchCamera()

return TvScale
