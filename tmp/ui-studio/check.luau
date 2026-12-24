-- Run on the CLIENT while playing. Lists what a picture can hide: cut text, things off the screen, buttons under
-- Roblox's own, words on other words, boxes much bigger than what is in them, and card grids that leave room for another
-- card. Prints one line per find and a count at the end.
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
-- Words that lie on other words of the same screen. Only the part of a label that has letters counts.
local words = {}
for _, item in gui:GetDescendants() do
	local isText = item:IsA("TextLabel") or item:IsA("TextButton")
	if not isText or item.Text == "" or item.TextTransparency >= 1 or not isShown(item) or item:FindFirstAncestorWhichIsA("BillboardGui") then
		continue
	end
	local box, letters = item.AbsoluteSize, item.TextBounds
	local x = if item.TextXAlignment == Enum.TextXAlignment.Left then 0 elseif item.TextXAlignment == Enum.TextXAlignment.Right then box.X - letters.X else (box.X - letters.X) / 2
	local y = if item.TextYAlignment == Enum.TextYAlignment.Top then 0 elseif item.TextYAlignment == Enum.TextYAlignment.Bottom then box.Y - letters.Y else (box.Y - letters.Y) / 2
	local at = item.AbsolutePosition + Vector2.new(x, y)
	-- What a list has scrolled away isn't there.
	local list = item:FindFirstAncestorWhichIsA("ScrollingFrame")
	if list and (at.Y < list.AbsolutePosition.Y or at.Y + letters.Y > list.AbsolutePosition.Y + list.AbsoluteSize.Y) then
		continue
	end
	table.insert(words, { item = item, at = at, to = at + letters, screen = item:FindFirstAncestorWhichIsA("ScreenGui") })
end
for i, a in words do
	for j = i + 1, #words do
		local b = words[j]
		local wide = math.min(a.to.X, b.to.X) - math.max(a.at.X, b.at.X)
		local high = math.min(a.to.Y, b.to.Y) - math.max(a.at.Y, b.at.Y)
		-- A line is taller than its letters, so lines that only touch are fine.
		if wide > 3 and high > 0.35 * math.min(a.to.Y - a.at.Y, b.to.Y - b.at.Y) and not a.item:IsDescendantOf(b.item) and not b.item:IsDescendantOf(a.item) then
			say("OVERLAP", a.item, `"{a.item.ContentText}" and "{b.item.ContentText}" of {b.item:GetFullName():match("PlayerGui%.(.*)")}, {math.round(wide)} x {math.round(high)}`)
		end
	end
end
-- A box with a list in it that ends far below the list.
for _, item in gui:GetDescendants() do
	local list = item:IsA("UIListLayout") and item.Parent
	if not list or not list:IsA("GuiObject") or list:IsA("ScrollingFrame") or list.BackgroundTransparency >= 1 or not isShown(list) then
		continue
	end
	local empty = list.AbsoluteSize.Y - item.AbsoluteContentSize.Y
	if empty > 60 and item.AbsoluteContentSize.Y > 0 then
		say("ROOMY", list, `{math.round(list.AbsoluteSize.Y)} high for {math.round(item.AbsoluteContentSize.Y)} of content`)
	end
end
print(`scale {found.scale or 1}`)
for _, line in ipairs(found) do
	print(line)
end
print(`{#found} finds`)
