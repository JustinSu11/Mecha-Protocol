-- The approved crate film has dark blue air in front of its gates at night, which lets the letters and the gun stand out.
-- The game has to show it over all the gates without a gap, behind the letters, and never over the film's sky.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")
local CFrame, Vector3 = roblox.CFrame, roblox.Vector3

local parts, isThere = {}, false
local FilmKit = {
	group = function()
		return {}
	end,
	part = function()
		local part = {}
		table.insert(parts, part)
		return part
	end,
	face = function(part)
		part.face = {}
		return part.face
	end,
	show = function(_, _, isShown)
		isThere = isShown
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
			return if name == "FilmKit" then FilmKit else {}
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

-- docs/maps/yard-look.md: the gates stand 3,202 studs from the middle of the yard and their pillars reach 103 studs into it.
-- A gate and its sign are 438 studs high, and a bay is an eleventh of a quarter turn wide. The letters stand 1,142 studs
-- from the middle.
local GATES, PILLARS, SIGN, LETTERS = 3202, 103, 438, 1142
local haze = FilmHaze.new({})
local letters = CFrame.new(500, 20, -300) * CFrame.Angles(0, 0.7, 0)
local eye = { CFrame = letters * CFrame.new(0, 40, -240) }
haze.draw({ place = "yard" }, eye, letters)
assert(not isThere, "the air of the last picture hangs in front of the crate")
haze.draw({ place = "void" }, eye, letters)
assert(isThere, "the air comes with the last picture, and a card that just came is black for a moment")
haze.draw({ place = "out" }, eye, letters)
assert(isThere, "the last picture has no air")

local middle = letters * CFrame.new(0, 0, -LETTERS)
local ends = {}
for i, part in parts do
	local own = middle:ToObjectSpace(part.CFrame)
	local wide, high = part.Size.X, part.Size.Y
	assert(
		math.abs(own.Position.Y - high / 2) < 0.1 and high > SIGN,
		`card {i} doesn't cover a gate from the ground up`
	)
	for side = -1, 1, 2 do
		local corner = (own * CFrame.new(side * wide / 2, 0, 0)).Position
		local away = Vector3.new(corner.X, 0, corner.Z).Magnitude
		assert(away < GATES - PILLARS, `card {i} cuts through the pillars of a gate`)
		table.insert(ends, math.deg(math.atan2(corner.X, corner.Z)))
	end
	-- The picture has to be on the side that the camera sees.
	assert(own.LookVector:Dot(own.Position) < 0, `card {i} shows its back`)
end
table.sort(ends)
for i = 2, #ends - 1, 2 do
	assert(math.abs(ends[i] - ends[i + 1]) < 0.02, "there is a gap between two cards")
end
-- Five gates to each side can be seen as the camera flies out.
assert(ends[1] < -5 * 11.25 + 0.01 and ends[#ends] > 5 * 11.25 - 0.01, "gates at the side have no air before them")

-- The film's air covers 1 - exp(-(0.0004 x distance)^2) of what lies behind it.
local function share(): number
	return 1 - parts[1].face.Frame.BackgroundTransparency
end
local far = (eye.CFrame.Position - (middle * CFrame.new(0, 0, GATES)).Position).Magnitude
assert(math.abs(share() - (1 - math.exp(-(0.0004 * far) ^ 2))) < 0.01, `the air covers {share()} of the gates`)
local before = share()
eye.CFrame = letters * CFrame.new(0, 40, -900)
haze.draw({ place = "out" }, eye, letters)
assert(share() > before, "the air doesn't get thicker with the distance")

-- The sky over the gates stays as it is.
local fade = parts[1].face.Frame.UIGradient.Transparency
for _, point in fade.Keypoints do
	local height = (1 - point.Time) * parts[1].Size.Y
	assert(height <= SIGN + 5 or point.Value == 1, `the air covers the sky {height} studs up`)
end
print("ok: the night's air lies in front of the gates in the last picture of a crate's film")
