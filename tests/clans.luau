-- Clans: the tag and name a player may pick, and who in a clan may do what (the plan Justin was told on 2026-12-21).
local Clans = require("../src/shared/Clans")

-- Tags are 2 to 4 letters or digits, shown in capitals.
assert(Clans.cleanTag("grim") == "GRIM", "A tag is shown in capitals")
assert(Clans.cleanTag("A1") == "A1", "Two signs are enough")
assert(Clans.cleanTag("X") == nil, "One sign is too short")
assert(Clans.cleanTag("ABCDE") == nil, "Five signs are too long")
assert(Clans.cleanTag("A B") == nil and Clans.cleanTag("A_B") == nil, "Only letters and digits")
assert(Clans.cleanTag("ÄB") == nil, "Only plain letters")

-- Names are up to 20 characters, with tidy spaces.
assert(Clans.cleanName("  Scrap   Kings ") == "Scrap Kings", "Spaces are tidied")
assert(Clans.cleanName("Ab") == nil, "Too short")
assert(Clans.cleanName(string.rep("a", 20)) ~= nil, "20 characters fit")
assert(Clans.cleanName(string.rep("a", 21)) == nil, "21 characters don't")
assert(Clans.cleanName("Rust<b>") == nil, "No markup signs")

-- The founder leads.
local clan = Clans.new("c1", "Scrap Kings", "SK", 1, 0)
assert(Clans.roleOf(clan, 1) == "Leader" and Clans.leader(clan) == 1 and Clans.size(clan) == 1, "Founder leads")

-- Invites: leader and officers only.
assert(Clans.inviteProblem(clan, 1) == nil, "The leader can invite")
assert(Clans.join(clan, 2) == nil and Clans.roleOf(clan, 2) == "Member", "An invited pilot joins as a member")
assert(Clans.join(clan, 2) ~= nil, "Can't join twice")
assert(Clans.inviteProblem(clan, 2) ~= nil, "A member can't invite")
assert(Clans.inviteProblem(clan, 99) ~= nil, "An outsider can't invite")

-- Up to 3 officers, set by the leader.
for user = 3, 5 do
	assert(Clans.join(clan, user) == nil, "Joins")
end
assert(Clans.setRole(clan, 2, 3, "Officer") ~= nil, "A member can't promote")
for user = 2, 4 do
	assert(Clans.setRole(clan, 1, user, "Officer") == nil, "The leader promotes")
end
assert(Clans.inviteProblem(clan, 2) == nil, "An officer can invite")
assert(Clans.setRole(clan, 1, 5, "Officer") ~= nil, "A fourth officer is too many")
assert(Clans.setRole(clan, 1, 1, "Member") ~= nil, "The leader's own role can't be changed this way")

-- Kicking: the leader removes anyone, an officer only members.
assert(Clans.kick(clan, 2, 3) ~= nil, "An officer can't remove an officer")
assert(Clans.kick(clan, 2, 1) ~= nil, "An officer can't remove the leader")
assert(Clans.kick(clan, 2, 5) == nil and Clans.roleOf(clan, 5) == nil, "An officer removes a member")
assert(Clans.kick(clan, 1, 4) == nil, "The leader removes an officer")
assert(Clans.kick(clan, 1, 1) ~= nil, "Nobody kicks themselves")

-- 30 pilots at most.
local full = Clans.new("c2", "Full House", "FULL", 100, 0)
for user = 101, 129 do
	assert(Clans.join(full, user) == nil, "Room left")
end
assert(Clans.size(full) == 30, "30 pilots")
assert(Clans.join(full, 130) ~= nil, "The 31st pilot can't join")
assert(Clans.inviteProblem(full, 100) ~= nil, "A full clan can't invite")

-- Leaving and handing over.
assert(Clans.leave(clan, 1) ~= nil, "The leader hands the clan over before leaving")
assert(Clans.handOver(clan, 2, 3) ~= nil, "Only the leader hands over")
assert(Clans.handOver(clan, 1, 99) ~= nil, "Only to a pilot in the clan")
assert(Clans.handOver(clan, 1, 3) == nil, "Hands over")
assert(Clans.leader(clan) == 3 and Clans.roleOf(clan, 1) == "Officer", "Old leader becomes an officer")
assert(Clans.leave(clan, 1) == nil and Clans.roleOf(clan, 1) == nil, "Then can leave")
assert(Clans.disbandProblem(clan, 2) ~= nil and Clans.disbandProblem(clan, 3) == nil, "Only the leader closes it")

-- With 3 officers already, the old leader becomes a member.
local busy = Clans.new("c3", "Busy Bees", "BB", 1, 0)
for user = 2, 5 do
	Clans.join(busy, user)
end
for user = 2, 4 do
	Clans.setRole(busy, 1, user, "Officer")
end
assert(Clans.handOver(busy, 1, 5) == nil and Clans.roleOf(busy, 1) == "Member", "No fourth officer")

-- A lone leader can just leave.
local alone = Clans.new("c4", "Solo Act", "SOLO", 1, 0)
assert(Clans.leave(alone, 1) == nil and Clans.size(alone) == 0, "Last pilot leaves")

-- Scores count for one week, for the pilot and the clan. A pilot who leaves takes nothing off the clan's score.
local scoring = Clans.new("c6", "Point Club", "PTS", 1, 0)
Clans.join(scoring, 2)
assert(Clans.weekScore(scoring, 7) == 0 and Clans.scoreOf(scoring, 1, 7) == 0, "A new clan has no score")
assert(Clans.addScore(scoring, 1, 100, 7) == nil and Clans.addScore(scoring, 1, 50, 7) == nil, "Fights add up")
assert(Clans.addScore(scoring, 2, 30, 7) == nil, "Another pilot scores")
assert(Clans.addScore(scoring, 3, 500, 7) ~= nil, "Someone outside the clan can't score for it")
assert(Clans.scoreOf(scoring, 1, 7) == 150 and Clans.scoreOf(scoring, 2, 7) == 30, "Each pilot has their own score")
Clans.leave(scoring, 2)
assert(Clans.weekScore(scoring, 7) == 180, "The clan keeps the points of a pilot who left")
assert(Clans.weekScore(scoring, 8) == 0 and Clans.scoreOf(scoring, 1, 8) == 0, "A new week starts from nothing")
assert(Clans.addScore(scoring, 1, 20, 8) == nil and Clans.weekScore(scoring, 8) == 20, "Last week is not carried over")

-- The buttons a pilot gets match what the rules let them do.
local function offers(mine: any, theirs: any): string
	return table.concat(Clans.actions(mine, theirs), " ")
end
assert(offers("Leader", "Member") == "officer handover kick", "The leader manages members")
assert(offers("Leader", "Officer") == "member handover kick", "The leader manages officers")
assert(offers("Officer", "Member") == "kick", "Officers only remove members")
assert(offers("Officer", "Officer") == "" and offers("Officer", "Leader") == "", "Officers can't touch the staff")
assert(offers("Member", "Member") == "" and offers("Leader", "Leader") == "", "Nothing for members or on yourself")

-- Records from a data store.
assert(Clans.isClan(Clans.new("c5", "Okay Name", "OK", 1, 0)), "A clan record")
assert(not Clans.isClan({ id = "x", name = "y", tag = "z", founded = 0, roles = { a = "King" } }), "Bad role")
assert(not Clans.isClan("clan"), "Not a table")

print("clans: ok")
