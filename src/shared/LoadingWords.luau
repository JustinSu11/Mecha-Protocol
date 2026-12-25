--!strict
-- What the loading screens say: tips that are true in this game, and short lines in the voice of the show, because this
-- prison is only a game to the people watching. It needs nothing else, so the screen for joining can read it before
-- the rest of the game has arrived. tests/loadingWords.luau holds every number in a tip against the game's own.
local LoadingWords = {}

-- How long one tip stays while a screen lasts, in seconds: time to read 90 letters twice.
LoadingWords.EVERY = 8
-- The most letters of a tip and of a line of the show, so that both fit under the name on a phone.
LoadingWords.LONGEST, LoadingWords.LONGEST_LINE = 90, 75
-- Up to this level a player gets the basics.
LoadingWords.NEW_UNTIL = 5

export type Place = "Match" | "Hangar"

-- The rules that decide a first fight.
local BASICS = {
	"A mech explodes when 25% of its Power is left. Shoot off its strongest parts first.",
	"Shoot off the block that holds a gun or a leg, and that part drops off with it.",
	"Destroy a mech and yours is fully repaired. Lost parts come back too.",
	"Every weapon is good at one range or one job. Close in on long guns.",
	"You earn Scrap for time survived, damage dealt and squadmates repaired.",
	"In the last two minutes the arena closes in. Outside it nothing repairs your mech.",
	"Your shield starts to refill after 10 seconds without a hit.",
	"Spot an enemy, and your whole squad sees its tag for 15 seconds.",
}

local FIGHT = {
	"The lifts stay raised, so you can see where other squads came up.",
	"Cut a mech in two, and only the piece with the most Power fights on.",
	"The stronger the mech you destroy, the more Scrap it pays.",
	"Hiding doesn't pay: after 30 seconds without a fight, your survival Scrap stops.",
	"Machine guns spread while you hold the trigger. Short bursts hit more.",
	"Most missiles take 2.5 seconds to lock. Get behind a rock and they lose you.",
	"Rings on the ground show where mortar shells will land. Red ones are not yours.",
	"Flak bursts near flying mechs, but it only fires from the ground.",
	"A railgun shot flies on through the part it breaks.",
	"Blades cut for as long as they touch. Get close and stay there.",
	"A scattergun does nothing from far away. Keep your distance, or close it.",
	"An EMP switches off the guns of every enemy nearby for 3 seconds.",
	"A cloak ends when you attack or get hit.",
	"Cloaked mechs still shimmer up close. Look for it within 200 studs.",
	"The repair beam only works on squadmates. Stay close to yours.",
	"Tall, narrow mechs tip over easily. Wide ones stay on their feet.",
	"Spider legs climb slopes without slowing down.",
	"Weapon energy fills up in 10 seconds. Let go of the trigger now and then.",
}

local HANGAR = {
	"Body blocks are free, and you never run out of them.",
	"A mech can have 400 parts and be 330 studs wide, tall and long.",
	"Your saved build is never damaged. Try risky things.",
	"Test your mech in the yard first. Nobody can hurt it there.",
	"Turn on the mirror in the builder, and both sides build themselves.",
	"One part can be in several of your saved builds.",
	"A mix of legs and wheels is only as fast as the slowest of them.",
	"Ten parts of one grade fuse into one part of the next.",
	"Every level gives you a crate.",
	"Three contracts a day, one crate each. New ones come every day.",
	"Each friend on your server adds 10% to your Scrap, up to 30%.",
	"Paint one part or all at once. Reset brings the old colors back.",
	"The build archive is full of other players' mechs. Copy one and change it.",
	"TRY IT in the shop puts a part on your mech for 60 seconds.",
}

-- One line under each arena's name, by its id in Maps.luau.
LoadingWords.MAPS = table.freeze({
	Mechyard = {
		"The big one lost here. Nobody could lift it, so it stayed.",
		"Every mech in this yard was somebody's favorite once.",
		"That giant went down swinging. Try to do the same.",
	},
	DryDock = {
		"There was a sea here once. It left before the show began.",
		"Pink salt, a stone arch and nowhere to dock.",
		"Smile when you walk under the arch. It's the best camera spot.",
	},
	Glacier = {
		"The wave froze in the middle of its big moment. Yours is next.",
		"Cold enough to keep your clone fresh.",
		"The ice has seen worse pilots than you. Not many.",
	},
	Crevasse = {
		"The crystals took ten thousand years to grow. You have six minutes.",
		"Violet cliffs on both sides. Somebody is always around the corner.",
		"Please don't scratch the crystals. Scratch each other.",
	},
	Fairground = {
		"The rides are gone. You are the ride now.",
		"One tree, a lot of leaves, no refunds.",
		"The tree drops its leaves. You drop parts. Everybody loves autumn.",
	},
	WatchHill = {
		"The giant on the hill stopped watching long ago. The cameras didn't.",
		"One eye, best seat in the arena, and it slept through every match.",
		"It only sat down for a minute. Keep moving.",
	},
	Caldera = {
		"Black ash, fresh lava, no lifeguard.",
		"Warm enough to weld without tools.",
		"The rock in the middle is older than the show. It will outlive you too.",
	},
	SlagWorks = {
		"Don't drink the green stuff. Somebody always asks.",
		"Everything here was melted down once. Your turn.",
		"It smells like winning. Or like acid. Probably acid.",
	},
} :: { [string]: { string } })

-- A match whose arena isn't known.
LoadingWords.ARENA = table.freeze({
	"This arena was built for you today. It comes down after the match.",
	"New arena, same rules. There are no rules.",
})

-- When a player joins the game.
LoadingWords.JOIN = table.freeze({
	"Good news: we cloned you again. Better news: you're on in a minute.",
	"The crowd is in. Your mech is fueled. Act surprised.",
	"Please keep all arms, legs and wheels attached for as long as possible.",
	"Today's arena was built today. Please break it.",
	"You can be replaced. That's a promise.",
	"Nobody remembers second place. We asked around.",
	"Losing a leg is no reason to stop.",
	"Safety first. Right after the explosions.",
})

-- On the way back from a match.
LoadingWords.HOME = table.freeze({
	"Fresh clone, same pilot, one more try.",
	"The crew has your mech standing again. They don't want to talk about it.",
	"The crowd is already asking who you fight next.",
	"What a match. We'll be talking about that explosion for minutes.",
	"Your last clone says hi.",
})

LoadingWords.BASICS = table.freeze(BASICS)
LoadingWords.FIGHT = table.freeze(FIGHT)
LoadingWords.HANGAR = table.freeze(HANGAR)

-- The tips that fit where a player is going. Without a `level` they may be new.
function LoadingWords.tips(place: Place, level: number?): { string }
	local isNew = level == nil or level <= LoadingWords.NEW_UNTIL
	local own = if place == "Match" then FIGHT else HANGAR
	if place == "Match" and isNew then
		return BASICS
	end
	local all = table.clone(own)
	if place == "Match" or isNew then
		table.move(BASICS, 1, #BASICS, #all + 1, all)
	end
	return all
end

-- One of `from` that `seen` doesn't have, and marks it as seen. Once all were seen it starts over, but never with the
-- same one twice in a row. `roll` goes from 0 up to but not including 1.
function LoadingWords.pick(from: { string }, seen: { [string]: boolean }, roll: number, last: string?): string
	local open: { string } = {}
	for _, line in from do
		if not seen[line] then
			table.insert(open, line)
		end
	end
	if #open == 0 then
		for _, line in from do
			seen[line] = nil
			if line ~= last or #from == 1 then
				table.insert(open, line)
			end
		end
	end
	local line = open[math.clamp(math.floor(roll * #open) + 1, 1, #open)]
	seen[line] = true
	return line
end

-- The lines of the show that fit an arena, by its id.
function LoadingWords.arena(id: string?): { string }
	return id and LoadingWords.MAPS[id] or LoadingWords.ARENA
end

return LoadingWords
