-- Test only. A mech with guns on every side, as large as today's limit nearly allows, for the pictures of the bay.
local list = {}
local function add(id, x, y, z, face)
	-- Tarp blue with bone, and the shoulders and the head the other way around.
	local paint = if id == "JunkFrame" and (y == 4 or math.abs(x + 1) > 3) then { 1, 13, 6, 0 } else { 13, 1, 6, 0 }
	table.insert(list, { id = id, cell = { x = x, y = y, z = z }, face = face or 1, paint = paint })
end
for _, x in { -3, -1, 1 } do
	add("JunkFrame", x, 0, 0)
	add("JunkFrame", x, 2, 0)
	add("JunkFrame", x, 2, 2)
end
add("JunkFrame", -1, 0, 2)
add("JunkFrame", -1, 4, 0)
add("JunkFrame", -1, 4, 2)
for _, x in { -5, 3 } do
	add("JunkFrame", x, 2, 0)
	add("JunkFrame", x, 2, 2)
end
add("RiotReverseLeg", 1, -1, 0, 2)
add("RiotReverseLeg", -3, -1, 0, 2)
add("SiegeCannon", 5, 2, 0, 4)
add("SiegeCannon", -6, 2, 0, 3)
add("RiotCannon", 1, 4, 0, 4)
add("RiotCannon", -2, 4, 0, 3)
add("SiegeMachineGun", 3, 0, 0, 4)
add("SiegeMachineGun", -4, 0, 0, 3)
add("RiotFlak", 3, 4, 0, 1)
add("RiotFlak", -5, 4, 0, 1)
list[1].grid = 10
return list
