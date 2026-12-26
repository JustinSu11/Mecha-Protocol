--!strict
-- The sparks where the pieces of the gun snap together: a star, a glow and a few streaks that fly off. They lie on the screen in
-- front of the gun and are as sharp as the screen is. As part of the film's pictures, which are smaller, they were white squares.
local FilmKit = require(script.Parent:WaitForChild("FilmKit"))

local FilmSparks = {}

-- When a piece snaps into place, how big it is, from 0 to 1, and where, as the film has it.
export type Snap = { at: number, big: number, place: Vector3 }
-- One picture: which, where it is, how wide and high in studs, how much of it shows, and the way its upper end points, if any.
export type Card = { look: string, place: Vector3, wide: number, high: number, share: number, way: Vector3? }

-- How long it takes for all of it, and for the star alone.
local LASTS, STAR_LASTS = 0.4, 0.25
local STREAKS = 7
-- The most pictures at once. More would only be more white.
local MOST = 200
-- They stand this far in front of the piece.
local BEFORE = 3
-- Where each lies on its sheet, and its color.
local LOOKS: { [string]: { at: Vector2, size: Vector2, color: Color3 } } = {
	glow = { at = Vector2.new(514, 2), size = Vector2.new(508, 508), color = Color3.fromHex("B78CFF") },
	star = { at = Vector2.new(2, 2), size = Vector2.new(508, 508), color = Color3.fromHex("F3EDFF") },
	streak = { at = Vector2.new(2, 514), size = Vector2.new(124, 508), color = Color3.fromHex("F6F2FF") },
}

-- What shows `t` seconds into the shot, seen from `eye`.
function FilmSparks.cards(snaps: { Snap }, t: number, eye: CFrame): { Card }
	local cards: { Card } = {}
	local toEye = eye.Position.Unit
	for i, snap in snaps do
		local since = t - snap.at
		if since <= 0 or since >= LASTS then
			continue
		end
		local place = snap.place + toEye * BEFORE
		local left = (1 - since / LASTS) ^ 2
		local glow = (2 + 4 * snap.big) * (1 + since * 3)
		table.insert(cards, { look = "glow", place = place, wide = glow, high = glow, share = left * 0.6 })
		if since < STAR_LASTS then
			local star = (4 + 7 * snap.big) * (1 - since)
			local share = math.min(1, 1.5 * (1 - since / STAR_LASTS))
			table.insert(cards, { look = "star", place = place, wide = star, high = star, share = share })
		end
		local random = Random.new(i)
		for _ = 1, STREAKS do
			local turn, speed, lives =
				random:NextNumber(0, 2 * math.pi), random:NextNumber(12, 40), random:NextNumber(0.15, LASTS)
			local way = eye.RightVector * math.cos(turn) + eye.UpVector * math.sin(turn)
			if since < lives then
				local gone = speed * (1 - math.exp(-since * 6)) / 6 + 1
				table.insert(cards, {
					look = "streak",
					place = place + way * gone,
					wide = 0.22,
					high = FilmKit.mix(2.6, 0.5, since / lives),
					share = 1 - since / lives,
					way = way,
				})
			end
		end
	end
	return cards
end

-- Call the result each frame with the second of the shot, the camera as the shot sees it, and the height of the screen. Nothing
-- shows without a second.
function FilmSparks.new(stage: FilmKit.Stage): (t: number?, eye: CFrame, view: number, high: number) -> ()
	local kit = stage.kit
	local snaps: { Snap } = {}
	for i, one in kit.pieces.sparks do
		snaps[i] = { at = one[1], big = one[2], place = Vector3.new(one[3], one[4], one[5]) }
	end
	local labels: { ImageLabel } = {}
	for i = 1, MOST do
		local label = FilmKit.image(kit.picture("sparks"), kit.gui)
		label.AnchorPoint = Vector2.new(0.5, 0.5)
		label.ZIndex = 3
		label.Visible = false
		labels[i] = label
	end
	local shown = 0
	return function(t, eye, view, high)
		local count = 0
		-- Heights of the screen for each stud, one stud away.
		local scale = high / (2 * math.tan(math.rad(view) / 2))
		for _, card in if t then FilmSparks.cards(snaps, t, eye) else {} do
			local at = eye:PointToObjectSpace(card.place)
			if at.Z > -1 or count == MOST then
				continue
			end
			count += 1
			local label, look = labels[count], LOOKS[card.look]
			local size = scale / -at.Z
			label.ImageRectOffset, label.ImageRectSize = look.at, look.size
			label.ImageColor3, label.ImageTransparency = look.color, 1 - card.share
			label.Size = UDim2.fromOffset(card.wide * size, card.high * size)
			label.Position = UDim2.new(0.5, at.X * size, 0.5, -at.Y * size)
			local way = if card.way then eye:VectorToObjectSpace(card.way) else Vector3.yAxis
			label.Rotation = math.deg(math.atan2(way.X, way.Y))
			label.Visible = true
		end
		for i = count + 1, shown do
			labels[i].Visible = false
		end
		shown = count
	end
end

return FilmSparks
