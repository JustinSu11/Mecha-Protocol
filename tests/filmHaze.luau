-- The approved crate film has warm dusk inside the bays around the crate at night, and dark blue air before the gates in the
-- last picture, which lets the letters and the gun stand out. The game has to show both, without a gap between two cards,
-- behind the letters, and never over the film's sky.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")
local CFrame, Vector3 = roblox.CFrame, roblox.Vector3

local groups: { [string]: any } = {}
local KingpinShots = {
	taken = function(seconds)
		return if seconds < 15 then 0 else 1
	end,
}
local FilmKit = {
	group = function(_, name)
		groups[name] = { parts = {}, isShown = false }
		return groups[name]
	end,
	part = function()
		return setmetatable({}, {
			__newindex = function(self, key, value)
				rawset(self, key, value)
				if key == "Parent" then
					table.insert(value.parts, self)
				end
			end,
		})
	end,
	face = function(part)
		rawset(part, "face", {})
		return part.face
	end,
	show = function(_, group, isShown)
		group.isShown = isShown
	end,
	cardBrightness = function(brightest)
		return brightest
	end,
}
local FilmHaze = luau.load(fs.readFile("src/client/FilmHaze.luau"), {
	environment = setmetatable({
		script = {
			Parent = {
				WaitForChild = function(_, name)
					return name
				end,
			},
		},
		require = function(name)
			return if name == "FilmKit" then FilmKit else KingpinShots
		end,
		Instance = {
			new = function(class)
				local made = {}
				return setmetatable({}, {
					__index = made,
					__newindex = function(self, key, value)
						made[key] = value
						if key == "Parent" then
							value[class] = self
						end
					end,
				})
			end,
		},
		CFrame = CFrame,
		Vector3 = Vector3,
		UDim2 = roblox.UDim2,
		Color3 = roblox.Color3,
		ColorSequence = roblox.ColorSequence,
		ColorSequenceKeypoint = roblox.ColorSequenceKeypoint,
		NumberSequence = roblox.NumberSequence,
		NumberSequenceKeypoint = roblox.NumberSequenceKeypoint,
		Enum = roblox.Enum,
	}, { __index = getfenv() }),
})()

-- models/map/yard_far.py: the gates stand 3,202 studs from the middle of the yard, and their pillars reach 103 studs into it.
-- The frame of a gate is 30 studs deep, 372 wide and 370 high inside. A gate and its sign are 438 studs high, and there is one
-- every 11.25 degrees. The crate stands 560 studs before the gates, and the letters 1,500 studs behind the crate.
local GATES, PILLARS, FRAME, SIGN, STEP = 3202, 103, { 30, 372, 370 }, 438, 11.25
local crate = CFrame.new(500, 20, -300) * CFrame.Angles(0, 0.7, 0)
local letters = crate * CFrame.new(0, 0, -1500)
local middle = crate * CFrame.new(0, 0, 560 - GATES)
local haze = FilmHaze.new({}, crate)
local bays, yard = groups.HazeBays, groups.HazeYard
local eye = { CFrame = letters * CFrame.new(0, 40, -240) }

-- Where the ends of a ring's cards are, in degrees, after a look at each card.
local function ends(group, check: (card: any, own: any, away: number) -> ()): { number }
	local all = {}
	for i, part in group.parts do
		local own = middle:ToObjectSpace(part.CFrame)
		assert(math.abs(own.Position.Y - part.Size.Y / 2) < 0.1, `card {i} doesn't stand on the ground`)
		-- The picture has to be on the side that the camera sees.
		assert(own.LookVector:Dot(own.Position) < 0, `card {i} shows its back`)
		for side = -1, 1, 2 do
			local corner = (own * CFrame.new(side * part.Size.X / 2, 0, 0)).Position
			check(part, own, Vector3.new(corner.X, 0, corner.Z).Magnitude)
			table.insert(all, math.deg(math.atan2(corner.X, corner.Z)))
		end
	end
	table.sort(all)
	return all
end
local seen = ends(yard, function(part, _, away)
	assert(part.Size.Y > SIGN, "the air doesn't cover a gate")
	assert(away < GATES - PILLARS, "a card cuts through the pillars of a gate")
end)
for i = 2, #seen - 1, 2 do
	assert(math.abs(seen[i] - seen[i + 1]) < 0.02, "there is a gap between two cards")
end
-- Five gates to each side can be seen as the camera flies out.
assert(seen[1] < -5 * STEP + 0.01 and seen[#seen] > 5 * STEP - 0.01, "gates at the side have no air before them")
ends(bays, function(part, own, _)
	local away = Vector3.new(own.Position.X, 0, own.Position.Z).Magnitude
	assert(
		away < GATES and away > GATES - FRAME[1],
		`the dusk of a bay stands {away} studs out, not in the frame of its gate`
	)
	assert(part.Size.X <= FRAME[2] and part.Size.Y <= FRAME[3], "the dusk of a bay sticks out of its gate")
	local turned = math.deg(math.atan2(own.Position.X, own.Position.Z)) / STEP
	assert(math.abs(turned - math.round(turned)) < 0.001, "the dusk stands between two gates")
end)

local function share(group): number
	return 1 - group.parts[1].face.Frame.BackgroundTransparency
end
-- A bright day has none of it, and the black hole takes the light of the bays too.
haze.draw({ place = "yard" }, 0, 0, eye)
assert(bays.isShown and share(bays) == 0, "there is dusk in the bays by day")
assert(not yard.isShown, "the air of the last picture hangs in front of the crate")
haze.draw({ place = "yard" }, 9, 1, eye)
assert(share(bays) > 0.3 and bays.parts[1].face.Brightness > 0, "there is no dusk in the bays at night")
haze.draw({ place = "yard" }, 17, 1, eye)
assert(bays.parts[1].face.Brightness == 0, "the bays still glow when the hole has taken all light")

-- A card that just came is black for a moment, so the last ones come while the gun hides the yard.
haze.draw({ place = "void" }, 18, 1, eye)
assert(yard.isShown and not bays.isShown, "the air comes with the last picture")
haze.draw({ place = "out" }, 26, 1, eye)
assert(yard.isShown and not bays.isShown, "the last picture has no air")
-- The film's air covers 1 - exp(-(0.0004 x distance)^2) of what lies behind it.
local far = (eye.CFrame.Position - (middle * CFrame.new(0, 0, GATES)).Position).Magnitude
assert(math.abs(share(yard) - (1 - math.exp(-(0.0004 * far) ^ 2))) < 0.01, `the air covers {share(yard)} of the gates`)
-- The sky over the gates stays as it is.
for _, point in yard.parts[1].face.Frame.UIGradient.Transparency.Keypoints do
	local height = (1 - point.Time) * yard.parts[1].Size.Y
	assert(height <= SIGN + 5 or point.Value == 1, `the air covers the sky {height} studs up`)
end
print("ok: the night's air lies in the bays and before the gates of a crate's film")
