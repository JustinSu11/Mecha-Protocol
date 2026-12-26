-- For the open window: run this in Edit after each `view` (about a second after it). It puts the name signs in front of their
-- lights and keeps them apart, as the game does it from now on (src/client/SiteBeams.luau). The mech of robot_wreck stood on a
-- tilted plate, so it moves onto open ground.
local GAP, ROWS, TOP = 6, 4, 0.07
local camera = workspace.CurrentCamera
local screen = camera.ViewportSize
local signs, nearest = {}, nil
for _, board in workspace:GetDescendants() do
	if board:IsA("BillboardGui") and board.Name == "PlaceSign" then
		board.AlwaysOnTop = true
		board.SizeOffset = Vector2.zero
		if board.Enabled then
			local foot = board.Parent
			local at = camera:WorldToViewportPoint(foot.Position + board.StudsOffsetWorldSpace)
			local wide, high = board.Size.X.Offset, board.Size.Y.Offset
			if at.Z > 0 and at.X > -wide / 2 and at.X < screen.X + wide / 2 then
				table.insert(signs, { board = board, x = at.X, y = at.Y, wide = wide, high = high, far = if high > 44 * screen.Y / 900 then 0 else at.Z })
			end
		end
	end
end
table.sort(signs, function(a, b)
	return a.far < b.far
end)
local placed, top = {}, screen.Y * TOP
for index, sign in signs do
	local start = math.max(sign.y, top + sign.high / 2)
	local function isFree(y)
		for other, at in placed do
			local besides = signs[other]
			if math.abs(besides.x - sign.x) < (besides.wide + sign.wide) / 2 + GAP and math.abs(at - y) < (besides.high + sign.high) / 2 + GAP then
				return false
			end
		end
		return y - sign.high / 2 >= top
	end
	local found = start
	for step = 0, ROWS * 2 do
		local y = start + math.ceil(step / 2) * (if step % 2 == 1 then -1 else 1) * (sign.high + GAP)
		if isFree(y) then
			found = y
			break
		end
	end
	placed[index] = found
	sign.board.SizeOffset = Vector2.new(0, (sign.y - found) / sign.high)
end
local cast = workspace:FindFirstChild("LookCast")
if cast and workspace:GetAttribute("ArenaLook") == "view robot_wreck" or cast and cast:GetAttribute("Moved") == nil and (camera.CFrame.Position - (workspace.SoloYard.Arena:GetAttribute("Middle") + Vector3.new(-3148.9, 483.5, 455.1))).Magnitude < 30 then
	if not cast:GetAttribute("Moved") then
		cast:SetAttribute("Moved", true)
		for _, one in cast:GetChildren() do
			one:PivotTo(one:GetPivot() + Vector3.new(-108, 0, -190))
		end
	end
end
print(`ALOOK signs {#signs}`)
