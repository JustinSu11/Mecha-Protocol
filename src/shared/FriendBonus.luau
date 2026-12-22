--!strict
-- The extra match Scrap for playing on a server with friends.
local FriendBonus = {}

-- In percent of the normal pay, as Justin approved on 2026-12-22.
FriendBonus.PER_FRIEND, FriendBonus.MOST = 10, 30
-- The player attribute with how many of their friends are on the server.
FriendBonus.ATTRIBUTE = "FriendsHere"

function FriendBonus.percent(friends: number): number
	return math.min(friends * FriendBonus.PER_FRIEND, FriendBonus.MOST)
end

-- The extra Scrap for a normal pay of `scrap`, before any boost, so they add up and never multiply.
function FriendBonus.scrap(scrap: number, friends: number): number
	return scrap * FriendBonus.percent(friends) // 100
end

return FriendBonus
