--!strict
-- The Getaway: a stolen prison train that throws a party for everyone in the hangar. A copy of the owner's mech pulls it
-- around the ring. This file has its numbers, its way and who may call it. See "The Getaway" in docs/DESIGN.md.
local Getaway = {}

Getaway.NAME = "The Getaway"

type Extras = { [string]: number }

-- The entries of a save: the dance car itself, when it can be called again, the single rides left, and the last day a
-- gift was handed out. The first of those times is in minutes since 1970, because a save counts no higher than a billion.
Getaway.CAR = "TrainDance"
Getaway.READY = "TrainReady"
Getaway.RIDES = "TrainRides"
Getaway.GIFT_DAY = "TrainGiftDay"

-- How long one ride lasts, and how long the owner of the car waits after it before they can call it again, in seconds.
Getaway.LASTS = 300
Getaway.REST = 600
-- What a rider gets, after this many seconds on board, once a day.
Getaway.GIFT = 400
Getaway.GIFT_AFTER = 60
-- Someone who gets the car a second time, as a gift, gets this many single rides for it. They cost about the same.
Getaway.RIDES_FOR_DOUBLE = 20

-- In studs per second. A whole trip around the ring would take 9 minutes.
Getaway.SPEED = 40
-- The middle of the walkway is this far from the middle of the map in Solo, in studs.
Getaway.RADIUS = 3490

-- The dance car, in its own axes: -z is forward and 0 is the hangar floor. In studs.
Getaway.LONG, Getaway.WIDE = 92, 44
Getaway.DECK = 16.5
-- Between the end of the mech and the front of the car.
Getaway.HITCH = 14
-- The dance floor: how far apart the riders stand, and its rows and columns.
local APART, COLUMNS, ROWS = 5.2, 6, 6
local FLOOR_BACK = 4

-- Room for everyone else in the server.
Getaway.SPOTS = COLUMNS * ROWS

-- The owner stands behind the desk at the back, a step up.
function Getaway.host(): Vector3
	return Vector3.new(0, 21.4, 27.5)
end

-- Where rider `number` stands on the deck, from 1. The first ones stand in the middle, close to the desk.
function Getaway.spot(number: number): Vector3
	local column, row = (number - 1) % COLUMNS, (number - 1) // COLUMNS
	-- 0, 1, 2, 3 become the middle, right of it, left of it and so on.
	local side = if column % 2 == 0 then column // 2 + 0.5 else -(column // 2) - 0.5
	-- Every second row stands a little to the side, so nobody looks at the back of a head.
	local shift = if row % 2 == 0 then APART / 8 else -APART / 8
	return Vector3.new(side * APART + shift, Getaway.DECK, FLOOR_BACK - row * APART)
end

-- Where something on the train is once it has come `along` studs from an `angle` on the ring, and which way it faces.
-- `middle` is the middle of the map, on the hangar floor.
function Getaway.place(middle: Vector3, angle: number, along: number): CFrame
	local turned = angle + along / Getaway.RADIUS
	local out = Vector3.new(math.cos(turned), 0, math.sin(turned))
	return CFrame.lookAlong(middle + out * Getaway.RADIUS, Vector3.new(-out.Z, 0, out.X))
end

-- The angle on the ring closest to a point, such as the owner's dock.
function Getaway.angle(middle: Vector3, point: Vector3): number
	return math.atan2(point.Z - middle.Z, point.X - middle.X)
end

-- How many seconds the player's own car still rests at `now`, in seconds since 1970.
function Getaway.rests(extras: Extras, now: number): number
	return math.max((extras[Getaway.READY] or 0) * 60 - now, 0)
end

-- How a player would pay for a ride now: with their own car, with a single ride, or not at all.
function Getaway.means(extras: Extras, now: number): "Car" | "Ride" | nil
	if (extras[Getaway.CAR] or 0) > 0 and Getaway.rests(extras, now) == 0 then
		return "Car"
	end
	return if (extras[Getaway.RIDES] or 0) > 0 then "Ride" else nil
end

function Getaway.addRides(extras: Extras, count: number)
	extras[Getaway.RIDES] = (extras[Getaway.RIDES] or 0) + count
end

-- Pays for a ride that starts now. False if the player has nothing to pay with.
function Getaway.pay(extras: Extras, now: number): boolean
	local means = Getaway.means(extras, now)
	if means == "Car" then
		extras[Getaway.READY] = math.ceil((now + Getaway.LASTS + Getaway.REST) / 60)
	elseif means == "Ride" then
		extras[Getaway.RIDES] -= 1
	end
	return means ~= nil
end

-- Whether a rider could still get a gift on `day`, which counts from 1970.
function Getaway.hasGift(extras: Extras, day: number): boolean
	return extras[Getaway.GIFT_DAY] ~= day
end

-- Hands out the gift for riding along. Returns the Scrap, which is nothing if they had it today.
function Getaway.takeGift(extras: Extras, day: number): number
	if not Getaway.hasGift(extras, day) then
		return 0
	end
	extras[Getaway.GIFT_DAY] = day
	return Getaway.GIFT
end

return Getaway
