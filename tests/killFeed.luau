--!strict
-- The list at the top right says who destroyed whom, as in the Fight picture in docs/screens: the reader and their
-- squad in blue, the others in red, at most 4 lines for about 6 seconds each. Everyone in the match hears of it, and
-- so do those who watch.
local KillFeed = require("../src/shared/KillFeed")
local fs = require("@lune/fs")
local luau = require("@lune/luau")

local colors = { plain = "white", friend = "blue", enemy = "red" }
local function read(line: KillFeed.Line, both: number?, most: number?): string
	local words = KillFeed.text(line, both or 40, most or 20, colors)
	local text = string.gsub(words, '<font color="#(%a+)">(.-)</font>', "[%1 %2]")
	return text
end

local function is(got: unknown, wanted: unknown)
	assert(got == wanted, `got "{got}", wanted "{wanted}"`)
end

is(
	read({ victim = "bolt_grinder", victimSide = "Theirs", killer = "Danny", killerSide = "Ours" }),
	"[blue Danny][white  destroyed ][red bolt_grinder]"
)
is(
	read({ victim = "Kestrel_09", victimSide = "Theirs", killer = "Lee", killerSide = "You" }),
	"[blue You][white  destroyed ][red Kestrel_09]"
)
is(
	read({ victim = "Lee", victimSide = "You", killer = "Kim", killerSide = "Theirs" }),
	"[red Kim][white  destroyed ][blue you]"
)
is(read({ victim = "Kim", victimSide = "Theirs" }), "[red Kim][white  was destroyed]")
is(read({ victim = "Lee", victimSide = "You" }), "[blue You][white  were destroyed]")

-- A long name is shortened, by letters and not bytes, and a name can't write rich text of its own.
is(read({ victim = "ÄÄÄÄÄÄÄÄÄÄ", victimSide = "Theirs" }, 12, 6), "[red ÄÄÄÄÄ…][white  was destroyed]")
is(read({ victim = "<b>", victimSide = "Theirs" }), "[red &lt;b&gt;][white  was destroyed]")

is(KillFeed.MOST, 4)
is(KillFeed.fade(0), 0)
is(KillFeed.fade(5.9), 0)
assert(KillFeed.fade(7) == nil, "A line stays too long")

-- A phone on its side, as in the picture: the list ends above the weapons, and even two long names stay beside the
-- squads' scores, which end at 572 of 844.
local phone = KillFeed.place(844, 390)
assert(phone.top + KillFeed.MOST * phone.tall <= 62, "The list reaches the round weapon pictures")
local both, most = KillFeed.letters(844, 390, 844 - 572 - 2 * phone.right)
assert(both >= 20 and most >= 10 and (both + 11) * phone.text * 0.52 <= 844 - 572 - phone.right)
local bothOnPc, mostOnPc = KillFeed.letters(1920, 1080, 700)
assert(bothOnPc >= 40 and mostOnPc >= 20, "A PC shortens a name Roblox allows")
-- A smaller phone shortens two long names more. A bot's name beside a short one stays whole, as in "You destroyed
-- Hungry Otter", because the short one leaves it room.
both, most = KillFeed.letters(667, 375, 170)
local lee: KillFeed.Line = { victim = "Hungry Otter", victimSide = "Theirs", killer = "Lee", killerSide = "You" }
is(read(lee, both, most), "[blue You][white  destroyed ][red Hungry Otter]")
is(
	read({ victim = "Lee", victimSide = "You", killer = "Hungry Otter", killerSide = "Theirs" }, both, most),
	"[red Hungry Otter][white  destroyed ][blue you]"
)
is(read({ victim = "Hungry Otter", victimSide = "Theirs" }, both, most), "[red Hungry Otter][white  was destroyed]")
local long = KillFeed.text(
	{ victim = "Hungry Otter", victimSide = "Theirs", killer = "bolt_grinder", killerSide = "Theirs" },
	both,
	most,
	colors
)
local plain = string.gsub(long, "<.->", "")
assert((utf8.len(plain) :: number) * 11 * 0.52 <= 170, `"{plain}" doesn't fit on a small phone`)

-- It moves below what is in its way, one thing after the other, and past nothing that is beside it.
local scores = { left = 45, right = 345, top = 8, bottom = 42 }
local weapons = { left = 150, right = 380, top = 62, bottom = 125 }
local top = KillFeed.below(6, 200, 382, 56, { weapons, scores })
assert(top >= 125, "The list covers the weapons of an upright phone")
is(KillFeed.below(6, 600, 836, 56, { scores }), 6)

local function thing(name: string, attributes: { [string]: any }, parent: any?): any
	return {
		Name = name,
		Parent = parent,
		GetAttribute = function(_, key: string)
			return attributes[key]
		end,
	}
end

-- Lee fights, Dana is Lee's squadmate who is out and watches, Kim fights Lee, and Ray walks around the hangar.
local mine = thing("1", { Pilot = "Lee", Squad = 1, InMatch = true, Armed = true }, true)
local theirs = thing("3", { Pilot = "Kim", Squad = 2, InMatch = true, Armed = true }, true)
local bot = thing("Bot1", { Pilot = "bolt_grinder", Squad = 1000, InMatch = true, Armed = true }, true)
local inMatch: { [string]: any } = { ["1"] = mine, ["3"] = theirs }
local function person(id: number, attributes: { [string]: any }): any
	local made = thing(tostring(id), attributes)
	made.UserId = id
	return made
end
local everyone = { person(1, {}), person(2, { Watching = "3" }), person(3, {}), person(4, {}) }

local sent: { string } = {}
local services: { [string]: any } = {
	Players = {
		GetPlayers = function()
			return everyone
		end,
	},
	ReplicatedStorage = { Shared = { KillFeed = KillFeed } },
}
local Squads = {
	side = function(_: any)
		return 1
	end,
}
local server = luau.load(fs.readFile("src/server/KillFeed.luau"), {
	environment = {
		game = {
			GetService = function(_, name: string)
				return services[name]
			end,
		},
		script = { Parent = { Squads = Squads } },
		workspace = {
			FindFirstChild = function()
				return {
					FindFirstChild = function(_, name: string)
						return inMatch[name]
					end,
				}
			end,
		},
		require = function(module: any)
			return module
		end,
		Instance = {
			new = function()
				return {
					FireClient = function(_, to: any, victim: string, victimSide: string, by: string?, bySide: string?)
						table.insert(sent, `{to.Name}: {by} {bySide}, {victim} {victimSide}`)
					end,
				}
			end,
		},
		typeof = typeof,
	} :: any,
})()

local function tell(mech: any, attacker: any?): string
	table.clear(sent)
	server.send(mech, attacker)
	return table.concat(sent, "\n")
end

-- A bot destroys a player. A player destroys a bot.
is(tell(theirs, mine), "1: Lee You, Kim Theirs\n2: Lee Ours, Kim Theirs\n3: Lee Theirs, Kim You")
is(
	tell(mine, bot),
	"1: bolt_grinder Theirs, Lee You\n2: bolt_grinder Theirs, Lee Ours\n3: bolt_grinder Theirs, Lee Theirs"
)
is(
	tell(bot, theirs),
	"1: Kim Theirs, bolt_grinder Theirs\n2: Kim Theirs, bolt_grinder Theirs\n3: Kim You, bolt_grinder Theirs"
)
-- Nobody to blame: they left, or did it themselves.
is(tell(bot), "1: nil nil, bolt_grinder Theirs\n2: nil nil, bolt_grinder Theirs\n3: nil nil, bolt_grinder Theirs")
is(tell(bot, bot), tell(bot))

-- Practice, the hangar and a mech that is already gone say nothing.
is(tell(thing("5", { Pilot = "Sam", Armed = true }, true), mine), "")
is(tell(thing("5", { Pilot = "Sam", InMatch = true }, true)), "")
is(tell(thing("5", { Pilot = "Sam", InMatch = true, Armed = true })), "")

print("ok")
