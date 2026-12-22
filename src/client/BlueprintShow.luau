--!strict
-- The two big moments of the Blueprint look. A mech arrives on its own drawing: the empty sheet unfolds on the ground, and
-- the lines of the mech are drawn from the feet up. When it is destroyed only the lines are left, they fold flat onto the
-- sheet, it is stamped SCRAPPED, and the paper rolls up. LookShows.luau plays these in a match, and LookStage.luau in the shop.
local MechLooks = require(script.Parent:WaitForChild("MechLooks"))

local BlueprintShow = {}

type Step = (now: number) -> ()

-- The arrival in seconds: the sheet unfolds, the lines are drawn, the sheet fades, and then the lines.
local SHEET_FROM, SHEET_OUT, DRAW_FROM = 0.1, 0.7, 0.35
BlueprintShow.DRAWN = 1.6
local SHEET_FADES, SHEET_GONE, LINES_FADE = 3, 3.8, 3.6
BlueprintShow.ARRIVES = 4.3
-- The end in seconds: the paper is there, the lines fold, the stamp falls and lands, and the paper rolls up.
local PAPER_FROM, PAPER_THERE, FOLD_FROM, FOLDED = 0.15, 0.5, 0.62, 0.96
local STAMP_FROM, STAMPED, ROLL_FROM = 1.25, 1.39, 2.25
BlueprintShow.STAMPED = STAMPED
BlueprintShow.ROLLED = 3.05
-- The width of the sheet and of each strip of it, in studs, as models/looks/Blueprint.py makes them.
local SHEET, STRIP = 120, 10
-- How thick the roll starts and how much it gains.
local ROLL, ROLL_GAINS = 1.5, 5
-- How far above the ground the paper, the folded lines and the stamp lie.
local PAPER_UP, LINES_UP, STAMP_UP = 0.6, 0.4, 0.8
-- From how high the stamp falls, and how much larger it starts.
local STAMP_FALLS, STAMP_LARGE = 30, 0.9
-- A line that runs level is drawn from one end to the other while the drawing grows by this much, in studs.
local LEVEL = 4

-- 0 before `from`, 1 after `to`, and soft at both ends.
local function ease(from: number, to: number, now: number): number
	local share = math.clamp((now - from) / (to - from), 0, 1)
	return share * share * (3 - 2 * share)
end

local function copy(pieces: Instance, name: string): BasePart?
	local template = pieces:FindFirstChild(name)
	if not template or not template:IsA("BasePart") then
		return nil
	end
	local part = template:Clone()
	part.Anchored = true
	part.CanCollide, part.CanTouch, part.CanQuery, part.CastShadow = false, false, false, false
	return part
end

type Piece = { part: BasePart, size: Vector3, pivot: Vector3 }

local function take(pieces: Instance, name: string, parts: { BasePart }): Piece?
	local part = copy(pieces, name)
	if not part then
		return nil
	end
	table.insert(parts, part)
	return { part = part, size = part.Size, pivot = part.PivotOffset.Position }
end

local function put(piece: Piece, at: CFrame, scale: Vector3)
	piece.part.Size = piece.size * scale
	piece.part.CFrame = at * CFrame.new(-piece.pivot * scale)
end

type Line = { piece: Piece, from: Vector3, to: Vector3 }

-- The first `most` lines of a mech, with their ends counted from the middle of the mech and the lower end first.
local function linesOf(pieces: Instance, items: { MechLooks.Item }, most: number, parts: { BasePart }): { Line }
	local lines: { Line } = {}
	for _, item in items do
		if #lines >= most then
			break
		end
		local piece = if item.piece == "Line" or item.piece == "Thin" then take(pieces, item.piece, parts) else nil
		if piece then
			local reach = item.at.LookVector * piece.size.Z * item.scale.Z / 2
			local from, to = item.at.Position - reach, item.at.Position + reach
			if from.Y > to.Y then
				from, to = to, from
			end
			table.insert(lines, { piece = piece, from = from, to = to })
		end
	end
	return lines
end

-- The lowest and the highest point of a drawing.
local function heights(lines: { Line }): (number, number)
	local low: number, high: number = math.huge, -math.huge
	for _, line in lines do
		low = math.min(low, line.from.Y)
		high = math.max(high, line.to.Y)
	end
	return low, high
end

local function drawLine(line: Line, from: Vector3, to: Vector3)
	local long = math.max((to - from).Magnitude, 0.05)
	put(line.piece, MechLooks.along(from, to), Vector3.new(1, 1, long / line.piece.size.Z))
end

-- `items` is what the mech wears, counted from `mech`, where it will stand on `ground`. Returns the parts, how long they
-- last in seconds, and what moves them. It shows at most this many lines.
function BlueprintShow.arrival(
	pieces: Instance,
	items: { MechLooks.Item },
	ground: CFrame,
	mech: CFrame,
	most: number
): ({ BasePart }, number, Step)
	local parts: { BasePart } = {}
	local floor = take(pieces, "Floor", parts)
	local lines = linesOf(pieces, items, most, parts)
	local low, high = heights(lines)
	return parts,
		BlueprintShow.ARRIVES,
		function(now)
			if floor then
				local out = math.max(ease(SHEET_FROM, SHEET_OUT, now), 0.01)
				put(floor, ground * CFrame.new(0, PAPER_UP, 0), Vector3.new(out, 1, out))
				floor.part.Transparency = ease(SHEET_FADES, SHEET_GONE, now)
			end
			local up = low + (high + LEVEL - low) * ease(DRAW_FROM, BlueprintShow.DRAWN, now)
			local faded = ease(LINES_FADE, BlueprintShow.ARRIVES, now)
			for _, line in lines do
				local share = math.clamp((up - line.from.Y) / math.max(line.to.Y - line.from.Y, LEVEL), 0, 1)
				line.piece.part.Transparency = if share <= 0 then 1 else faded
				if share > 0 then
					drawLine(line, mech * line.from, mech * line.from:Lerp(line.to, share))
				end
			end
		end
end

-- `ground` is the floor under the mech, with the top of the page toward -Z. The others are as above.
function BlueprintShow.scrapped(
	pieces: Instance,
	items: { MechLooks.Item },
	ground: CFrame,
	mech: CFrame,
	most: number
): ({ BasePart }, number, Step)
	local parts: { BasePart } = {}
	local lines = linesOf(pieces, items, most, parts)
	-- The strips of the paper and the pieces of the stamp, with how far to the right they lie.
	type Flat = { piece: Piece, x: number, turn: CFrame }
	local paper: { Flat }, stamp: { Flat } = {}, {}
	local count = SHEET / STRIP
	for at = 1, count do
		local isLast = at == count
		local piece = take(pieces, if at == 1 or isLast then "StripEnd" else "Strip", parts)
		if piece then
			local turn = if isLast then CFrame.Angles(0, math.pi, 0) else CFrame.identity
			table.insert(paper, { piece = piece, x = (at - 0.5) * STRIP - SHEET / 2, turn = turn })
		end
	end
	local slices = 0
	while pieces:FindFirstChild(`Stamp{slices + 1}`) do
		slices += 1
	end
	for at = 1, slices do
		local piece = take(pieces, `Stamp{at}`, parts)
		if piece then
			table.insert(stamp, { piece = piece, x = (at - (slices + 1) / 2) * STRIP, turn = CFrame.identity })
		end
	end
	local roll = take(pieces, "Roll", parts)
	return parts,
		BlueprintShow.ROLLED,
		function(now)
			local rolled = ease(ROLL_FROM, BlueprintShow.ROLLED, now)
			-- Everything to the right of this is rolled up.
			local edge = SHEET / 2 - SHEET * rolled
			local isRolling = now > ROLL_FROM
			local clear = 1 - ease(PAPER_FROM, PAPER_THERE, now)
			for _, flat in paper do
				put(flat.piece, ground * CFrame.new(flat.x, PAPER_UP, 0) * flat.turn, Vector3.one)
				flat.piece.part.Transparency = if isRolling and flat.x > edge then 1 else clear
			end
			local down = math.clamp((now - FOLD_FROM) / (FOLDED - FOLD_FROM), 0, 1) ^ 3
			local function fold(point: Vector3): Vector3
				local spot = ground:PointToObjectSpace(mech * point)
				return ground * Vector3.new(spot.X, spot.Y + (PAPER_UP + LINES_UP - spot.Y) * down, spot.Z)
			end
			for _, line in lines do
				local from, to = fold(line.from), fold(line.to)
				local left, right = ground:PointToObjectSpace(from).X, ground:PointToObjectSpace(to).X
				if left > right then
					from, to, left, right = to, from, right, left
				end
				line.piece.part.Transparency = if isRolling and left >= edge then 1 else 0
				if isRolling and right > edge and left < edge then
					to = from:Lerp(to, (edge - left) / (right - left))
				end
				drawLine(line, from, to)
			end
			local fallen = math.clamp((now - STAMP_FROM) / (STAMPED - STAMP_FROM), 0, 1)
			local large = 1 + STAMP_LARGE * (1 - fallen * fallen)
			for _, flat in stamp do
				local height = PAPER_UP + STAMP_UP + STAMP_FALLS * (1 - fallen * fallen)
				put(flat.piece, ground * CFrame.new(flat.x * large, height, 0), Vector3.new(large, 1, large))
				flat.piece.part.Transparency = if isRolling and flat.x > edge then 1 else 1 - math.min(1, fallen * 2)
			end
			if roll then
				local thick = ROLL + ROLL_GAINS * math.sqrt(rolled)
				local turn = CFrame.Angles(0, 0, edge / thick)
				put(roll, ground * CFrame.new(edge, PAPER_UP + thick, 0) * turn, Vector3.new(thick, thick, 1))
				roll.part.Transparency = if isRolling then 0 else 1
			end
		end
end

return BlueprintShow
