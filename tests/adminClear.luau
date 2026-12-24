--!strict
-- The ADMIN button never covers the match lines, the clock, a squad or a button at the edge. Playtests found it on the
-- clock on a PC, on the friendly squad on a phone (HANDOFF D144), on Daily on a phone (HANDOFF D147), and on the
-- hamburger button and Leave on a phone (HANDOFF D210).
local EdgeColumn = require("../src/shared/EdgeColumn")
local ScreenFit = require("../src/shared/ScreenFit")

type Box = ScreenFit.Box
local function check(name: string, blockers: { Box }, width: number, height: number): (number, number)
	-- The left thumb steers in the lowest 96 pixels of a phone.
	local corner = EdgeColumn.admin(width, height)
	local admin: Box = { x = corner.x, y = corner.y, width = 96, height = 44 }
	local x, y = ScreenFit.free(admin, blockers, width, height - 96, 8)
	assert(x >= 0 and x + admin.width <= width and y >= 0 and y + admin.height <= height - 96, `{name}: on the screen`)
	for at, blocker in blockers do
		local apart = x >= blocker.x + blocker.width
			or blocker.x >= x + admin.width
			or y >= blocker.y + blocker.height
			or blocker.y >= y + admin.height
		assert(apart, `{name}: covers {at} from {x}, {y}`)
	end
	return x, y
end

-- A fight on a 750 wide phone, from the handoff's measured layout: the match lines at the top left and the squads in
-- the middle.
local lines, squads = { x = 10, y = 8, width = 172, height = 82 }, { x = 200, y = 8, width = 350, height = 40 }
check("a fight on a phone", { lines, squads }, 750, 338)

-- Twelve kinds of weapon in a row below them, on a phone and in a low window. ADMIN covered the second (HANDOFF D92).
for _, screen in { { 668, 308 }, { 684, 499 }, { 684, 280 } } do
	local kinds = { x = 40, y = 62, width = screen[1] - 50, height = 63 }
	local scores = { x = 200, y = 8, width = 300, height = 40 }
	check("a fight with twelve weapons", { lines, scores, kinds }, screen[1], screen[2])
end

-- The hangar on the phone of the playtest, 668 by 308: four buttons down the left edge and the next match in the middle.
local phone: { Box } = { { x = 283, y = 0, width = 105, height = 28 }, { x = 260, y = 28, width = 150, height = 66 } }
for at = 0, 3 do
	table.insert(phone, { x = 10, y = 2 + at * 46, width = 150, height = 44 })
end
check("the hangar on a phone", phone, 668, 308)

-- The hangar on a PC, where the buttons start lower: it stays in its corner.
local pc: { Box } = { { x = 500, y = 0, width = 300, height = 90 } }
for at = 0, 3 do
	table.insert(pc, { x = 10, y = 188 + at * 50, width = 150, height = 44 })
end
local x, y = check("the hangar on a PC", pc, 1280, 720)
assert(x == 12 and y == 12, `in the corner: got {x}, {y}`)
x, y = check("nothing in the way", {}, 1280, 720)
assert(x == 12 and y == 12, "in the corner without anything")

-- A phone with the menu folded: its hamburger button and the shop's, the other nine on foot or Invite in a mech with
-- Leave above, and the next match in the middle.
local function menu(width: number, height: number, isPiloting: boolean, isOpen: boolean): { Box }
	local half = EdgeColumn.HEIGHT / 2
	local boxes: { Box } = {
		{ x = width / 2 - 52, y = 0, width = 105, height = 28 },
		{ x = width / 2 - 75, y = 28, width = 150, height = 66 },
	}
	-- An upright phone has the level and the Scrap in a row at the right, below Roblox's own buttons.
	if width < height then
		table.insert(boxes, { x = width - 265, y = 10, width = 257, height = 36 })
	end
	local burger = EdgeColumn.burger(width, height, isPiloting)
	table.insert(boxes, { x = burger.x, y = burger.y - half, width = EdgeColumn.HEIGHT, height = EdgeColumn.HEIGHT })
	local shopX, shopY, shopWide = EdgeColumn.shop(width, height, isPiloting)
	table.insert(boxes, { x = shopX, y = shopY - half, width = shopWide, height = EdgeColumn.HEIGHT })
	if isPiloting then
		local leave = EdgeColumn.middle(0, height, true)
		table.insert(boxes, { x = 10, y = leave - half, width = 150, height = EdgeColumn.HEIGHT })
	end
	for at = 1, if not isOpen then 0 elseif isPiloting then 1 else 9 do
		local x, y, wide = EdgeColumn.folded(at, width, height, isPiloting)
		table.insert(boxes, { x = x, y = y - half, width = wide, height = EdgeColumn.HEIGHT })
	end
	return boxes
end
for _, screen in { { 668, 280 }, { 668, 308 }, { 684, 280 }, { 750, 323 }, { 844, 390 }, { 360, 640 }, { 390, 750 } } do
	local width, height = screen[1], screen[2]
	for _, isPiloting in { false, true } do
		for _, isOpen in { false, true } do
			local name = `{width} by {height}{if isPiloting then ", docked" else ""}{if isOpen then ", open" else ""}`
			check(name, menu(width, height, isPiloting, isOpen), width, height)
		end
	end
end
print("ok: ADMIN covers nothing")
