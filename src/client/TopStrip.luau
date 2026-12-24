--!strict
-- The strip at the top of the screen, where Roblox has its own round buttons at the left. The heading of a big window and
-- the next match lie in it, as in the design, and stay clear of those buttons. Our screens start below the strip, so
-- whatever belongs in it moves up by its height.
local GuiService = game:GetService("GuiService")
local Players = game:GetService("Players")
local TvScale = require(script.Parent:WaitForChild("TvScale"))

local TopStrip = {}

-- The gap to Roblox's buttons.
local GAP = 8

-- An empty screen that Roblox keeps exactly as big as the free part of the strip. No other property says where that is
-- in the units of our own screens.
local free = Instance.new("ScreenGui")
TvScale.fit(free)
free.Name = "TopStrip"
free.ScreenInsets = Enum.ScreenInsets.TopbarSafeInsets
free.ResetOnSpawn = false
free.Parent = Players.LocalPlayer:WaitForChild("PlayerGui")

-- How tall the strip is, in the units that offsets use.
function TopStrip.height(): number
	return GuiService:GetGuiInset().Y / TvScale.now()
end

-- How far Roblox's buttons reach into an item that lies in the strip, from its left edge and from its right edge.
function TopStrip.taken(item: GuiBase2d): (number, number)
	-- Before Roblox has worked it out, the free part has no size.
	if free.AbsoluteSize.X <= 0 or item.AbsoluteSize.X <= 0 then
		return 0, 0
	end
	local left = free.AbsolutePosition.X - item.AbsolutePosition.X
	local right = item.AbsolutePosition.X + item.AbsoluteSize.X - free.AbsolutePosition.X - free.AbsoluteSize.X
	local scale = TvScale.now()
	return if left > 0 then left / scale + GAP else 0, if right > 0 then right / scale + GAP else 0
end

-- Calls back now and whenever Roblox's buttons or the screen change. A screen that isn't in the game yet has no size, so
-- it counts as a change when it gets one.
function TopStrip.follow(owner: Instance, onChange: () -> ())
	local changes = {
		free:GetPropertyChangedSignal("AbsoluteSize"):Connect(onChange),
		free:GetPropertyChangedSignal("AbsolutePosition"):Connect(onChange),
	}
	local screen = if owner:IsA("ScreenGui") then owner else owner:FindFirstAncestorWhichIsA("ScreenGui")
	if screen then
		table.insert(changes, screen:GetPropertyChangedSignal("AbsoluteSize"):Connect(onChange))
	end
	owner.Destroying:Once(function()
		for _, change in changes do
			change:Disconnect()
		end
	end)
	onChange()
end

return TopStrip
