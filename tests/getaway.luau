-- The Getaway, as docs/DESIGN.md describes it: a ride lasts 5 minutes, the own car rests 10 minutes after it, riders get
-- 400 Scrap once a day after a minute, and everyone in a server fits on the car.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")
local serde = require("@lune/serde")

local CFrame, Vector3 = roblox.CFrame, roblox.Vector3
local Getaway = luau.load(fs.readFile("src/shared/Getaway.luau"), {
	environment = { Vector3 = Vector3, CFrame = CFrame },
})()

local NOW = 1798000000
-- Without anything there is no ride.
assert(Getaway.means({}, NOW) == nil and not Getaway.pay({}, NOW), "A ride without paying")

-- The own car: again 10 minutes after the ride of 5 minutes, and never sooner. A save counts in minutes there.
local extras = { TrainDance = 1 }
assert(Getaway.pay(extras, NOW), "The own car can't be called")
assert(Getaway.means(extras, NOW + 15 * 60 - 1) == nil, "The car didn't rest for 10 minutes")
assert(Getaway.means(extras, NOW + 16 * 60) == "Car", "The car rests too long")
assert(extras.TrainDance == 1, "The car was used up")
for key, value in extras do
	assert(value < 1e9 and value % 1 == 0, `A save can't hold {key} = {value}`)
end

-- A single ride is used up once, and only while the own car rests.
extras = { TrainDance = 1, TrainRides = 1 }
assert(Getaway.pay(extras, NOW) and extras.TrainRides == 1, "The single ride went before the own car")
assert(Getaway.pay(extras, NOW + 400) and extras.TrainRides == 0, "The single ride wasn't used")
assert(not Getaway.pay(extras, NOW + 400), "One ride paid twice")

-- The gift.
local rider = {}
assert(Getaway.GIFT_AFTER == 60)
assert(Getaway.takeGift(rider, 20000) == 400, "Not 400 Scrap")
assert(Getaway.takeGift(rider, 20000) == 0, "Two gifts on one day")
assert(Getaway.takeGift(rider, 20001) == 400, "No gift on the next day")

-- A server holds 32 players. The other 31 fit on the deck, at least an avatar's 4 studs apart, and clear of the desk.
assert(Getaway.SPOTS >= 31, "Not everyone fits")
for number = 1, Getaway.SPOTS do
	local spot = Getaway.spot(number)
	assert(math.abs(spot.X) < Getaway.WIDE / 2 - 3, `Rider {number} hangs over the side`)
	assert(spot.Z > -Getaway.LONG / 2 + 3 and spot.Z < 18, `Rider {number} is off the dance floor`)
	for other = 1, number - 1 do
		assert((spot - Getaway.spot(other)).Magnitude >= 4, `Riders {number} and {other} stand in each other`)
	end
end

-- The train follows the ring: always as far from the middle, and facing the way it goes.
local middle = Vector3.new(10, 5, -20)
for along = 0, 22000, 500 do
	local at, soon = Getaway.place(middle, 1, along), Getaway.place(middle, 1, along + 10)
	assert(math.abs((at.Position - middle).Magnitude - 3490) < 0.1, "It leaves the ring")
	assert(at.LookVector:Dot((soon.Position - at.Position).Unit) > 0.999, "It doesn't face the way it goes")
end
local back = Getaway.place(middle, Getaway.angle(middle, Vector3.new(10, 5, 3636)), 0)
assert((back.Position - Vector3.new(10, 5, 3470)).Magnitude < 0.1, "It doesn't start at the owner's dock")

-- Its way through the hangar is free: a mech needs 120 studs. The docks and airlocks stay out of that.
local layout = serde.decode("json", fs.readFile("docs/maps/hangar-layout.json"))
local HALF = 60
local function far(cf): number
	return math.sqrt(cf[1] ^ 2 + cf[3] ^ 2)
end
for _, dock in layout.docks do
	-- A docked mech is up to 120 studs wide around this spot.
	assert(far(dock.MechOrigin.cf) - 60 > Getaway.RADIUS + HALF, `{dock.name} is in the way`)
end
for _, lock in layout.airlocks do
	for _, part in lock.parts do
		if part.n == "HangarDoor" then
			assert(far(part.cf) < Getaway.RADIUS - HALF, "An airlock door is in the way")
		end
	end
end
print("The Getaway keeps its rules")
