--!strict
local BotBrain = require("../src/server/BotBrain")

-- It fights the nearest mech, and only switches to one that is much closer.
assert(BotBrain.pick({ A = 300, B = 200 }, nil) == "B")
assert(BotBrain.pick({ A = 300, B = 200 }, "A") == "A", "A bot left its target for one that is only a bit closer")
assert(BotBrain.pick({ A = 300, B = 100 }, "A") == "B")
assert(BotBrain.pick({ B = 900 }, "A") == "B", "A bot kept a target that is gone")
assert(BotBrain.pick({} :: { [string]: number }, "A") == nil)

-- A better bot is faster and misses by less. A bot never misses by more than its skill says.
local easy, middle, hard = BotBrain.skill(0), BotBrain.skill(0.5), BotBrain.skill(1)
assert(easy.miss == BotBrain.EASIEST.miss and math.abs(hard.reaction - BotBrain.HARDEST.reaction) < 1e-9)
assert(easy.miss > middle.miss and middle.miss > hard.miss and hard.miss > 0)
assert(easy.reaction > middle.reaction and middle.reaction > hard.reaction and hard.reaction > 0)
-- Nobody steers without a moment of delay, and weaker bots need longer.
assert(easy.lag > middle.lag and middle.lag > hard.lag and hard.lag >= 0.2, "A bot steers faster than a pilot can")
assert(BotBrain.miss(easy, 500, 1) > BotBrain.miss(hard, 500, 1) and BotBrain.miss(easy, 500, 0) == 0)
-- It is off by an angle, so it misses by twice as much at twice the distance, to either side.
assert(math.abs(BotBrain.miss(hard, 1000, 1) - 2 * BotBrain.miss(hard, 500, 1)) < 1e-9)
assert(BotBrain.miss(hard, 500, -1) == -BotBrain.miss(hard, 500, 1))

-- In someone's first matches even the best bot aims worse than half of the bots do elsewhere, and they still differ.
assert(BotBrain.easySkill(0).miss == BotBrain.EASIEST.miss)
local best = BotBrain.easySkill(1)
assert(best.miss > middle.miss and best.reaction > middle.reaction and best.miss < easy.miss, "Easy bots aim too well")

-- A badly hurt bot goes for a weak enemy that is a bit farther off, because destroying it repairs the bot. One that is
-- fine just takes the nearest.
local function picks(own: number): string?
	return BotBrain.pick({
		Weak = BotBrain.feelsLike(500, own, 0.4),
		Whole = BotBrain.feelsLike(300, own, 1),
	}, nil)
end
assert(picks(0.4) == "Weak" and picks(1) == "Whole", "A hurt bot doesn't look for a kill")
assert(BotBrain.feelsLike(500, 1, 0.4) == 500)

-- It comes closer, circles at a good distance and backs off when it is too close. It never walks faster than a player.
for _, side in { -1, 1 } do
	local ahead, aside = BotBrain.walk(900, 1000, side)
	assert(ahead == 1 and aside == 0)
	ahead, aside = BotBrain.walk(600, 1000, side)
	assert(ahead == 0 and aside == side)
	ahead, aside = BotBrain.walk(100, 1000, side)
	assert(ahead < 0 and aside * side > 0)
	for distance = 0, 1500, 50 do
		ahead, aside = BotBrain.walk(distance, 1000, side)
		assert(ahead * ahead + aside * aside <= 1)
	end
end
-- It fights from within 960 studs, also with guns that reach 2,260, because it aims too badly for more. With a scattergun
-- it still has to come as close as that needs.
local far = BotBrain.distance(2260)
assert(BotBrain.walk(1000, far, 1) == 1, "A bot stands farther off than it can aim")
assert(BotBrain.walk(900, far, 1) == 0, "A bot comes closer than it has to")
assert(BotBrain.walk(700, BotBrain.distance(750), 1) == 1, "A bot with a scattergun stands too far off")
-- On wheels and tracks it drives ahead until it is close and backward until it is far again, so it never stops.
assert(BotBrain.gear(900, 1000, -1) == 1 and BotBrain.gear(100, 1000, 1) == -1)
assert(BotBrain.gear(720, 1000, 1) == 1 and BotBrain.gear(720, 1000, -1) == -1)
for _, side in { -1, 1 } do
	for _, gear in { -1, 1 } do
		local along, across = BotBrain.weave(side, gear)
		-- It points at its target well enough to shoot, and whichever gear it is in, it moves to the same side.
		assert(along >= math.cos(math.rad(45)), "A weaving bot points too far off its target")
		assert(across * gear * side > 0, "Weaving doesn't take it around its target")
	end
end
-- A flying bot stays about 90 to 150 studs over what is under it, a bit differently for each one.
assert(BotBrain.cruise(0) < BotBrain.cruise(1), "All bots fly at the same height")
for _, roll in { 0, 0.5, 1 } do
	local cruise = BotBrain.cruise(roll)
	local function keys(over: number, room: number?): string
		local jump, sink = BotBrain.fly(over, cruise, room or 1700)
		assert(not (jump and sink), "A bot holds jump and sink at once")
		return if jump then "jump" elseif sink then "sink" else "neither"
	end
	assert(cruise > 90 and cruise < 150)
	assert(keys(0) == "jump", "It doesn't take off")
	assert(keys(89) == "jump" and keys(151) == "sink", "It leaves 90 to 150 studs")
	assert(keys(cruise) == "neither", "It never holds its height")
	-- Ground or a wall ahead that is higher than it flies makes `over` negative.
	assert(keys(-80) == "jump")
	-- Near its ceiling it doesn't rise, and right under it, it comes down.
	assert(keys(50, 150) ~= "jump", "It rises close to its ceiling")
	assert(keys(120, 50) == "sink")
end
print("ok: bots pick a target, miss by their skill, repair when it is safe, keep their distance and fly")
