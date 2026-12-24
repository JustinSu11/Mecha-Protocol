-- Run on the CLIENT while playing. Lists what a picture can hide: cut text, things off the screen, buttons under
-- Roblox's own, and card grids that leave room for another card. Prints one line per find and a count at the end.
local GuiService = game:GetService("GuiService")
local UserInputService = game:GetService("UserInputService")
local gui = game:GetService("Players").LocalPlayer.PlayerGui
local camera = workspace.CurrentCamera
local screen = camera.ViewportSize
local bar = GuiService.TopbarInset -- the free part of the strip beside Roblox's own buttons
local inset = GuiService:GetGuiInset()
local found = {}
local function say(kind, item, detail)
	local path = item:GetFullName():gsub("^Players%.[^%.]+%.PlayerGui%.", "")
	table.insert(found, `{kind} | {path} | {detail}`)
end
local function isShown(item)
	local at = item
	while at and at ~= gui do
		if at:IsA("GuiObject") and not at.Visible then
			return false
		elseif at:IsA("LayerCollector") and not at.Enabled then
			return false
		end
		at = at.Parent
	end
	return true
end
local function isInScroll(item)
	return item:FindFirstAncestorWhichIsA("ScrollingFrame") ~= nil
end
print(`screen {screen}, inset {inset}, topbar {bar}, display {GuiService.ViewportDisplaySize}, input {UserInputService.PreferredInput}`)
for _, item in gui:GetDescendants() do
	if item:IsA("UIScale") and item.Name == "TvScale" then
		found.scale = item.Scale
	end
	if not item:IsA("GuiObject") or not isShown(item) or item:FindFirstAncestorWhichIsA("BillboardGui") then
		continue
	end
	-- Positions start below the inset, so the top of the screen is at -inset.Y.
	local at, size = item.AbsolutePosition + Vector2.new(0, inset.Y), item.AbsoluteSize
	if (item:IsA("TextLabel") or item:IsA("TextButton")) and item.Text ~= "" and item.TextTransparency < 1 then
		if not item.TextFits and item.TextTruncate == Enum.TextTruncate.None then
			say("CUT", item, `"{item.ContentText}" is {item.TextBounds}, its box {size}`)
		elseif item.TextTruncate ~= Enum.TextTruncate.None and not item.TextFits then
			say("DOTS", item, `"{item.ContentText}"`)
		end
		if not isInScroll(item) and (at.X < -1 or at.Y < -1 or at.X + size.X > screen.X + 1 or at.Y + size.Y > screen.Y + 1) then
			say("OFF SCREEN", item, `"{item.ContentText}" at {at}, {size}`)
		end
		-- The strip's rows hold Roblox's buttons at the left of `bar.Min.X`.
		if not isInScroll(item) and at.Y < inset.Y and at.Y + size.Y > 8 and at.X < bar.Min.X and at.X + size.X > 12 then
			say("UNDER ROBLOX", item, `"{item.ContentText}" at {at}, {size}`)
		end
	end
	local grid = item:FindFirstChildOfClass("UIGridLayout")
	if grid and grid.AbsoluteCellCount.X > 0 then
		local cell, count = grid.AbsoluteCellSize, 0
		for _, child in item:GetChildren() do
			count += if child:IsA("GuiObject") and child.Visible then 1 else 0
		end
		local perLine = grid.AbsoluteCellCount.X
		local empty = size.X - grid.AbsoluteContentSize.X
		if count > perLine and empty >= cell.X * 0.9 then
			say("GRID", item, `{perLine} of {count} per line, a cell is {cell.X}, {empty} pixels are empty`)
		else
			print(`grid ok | {item:GetFullName():match("PlayerGui%.(.*)")} | {perLine} per line of {count}, {math.floor(empty)} pixels left`)
		end
	end
end
print(`scale {found.scale or 1}`)
for _, line in ipairs(found) do
	print(line)
end
print(`{#found} finds`)
