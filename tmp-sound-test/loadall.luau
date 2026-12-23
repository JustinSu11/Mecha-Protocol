-- TEST ONLY. Loads each of the 124 uploaded sounds and compares its length with the file it was made from.
-- Run it with execute_luau in Edit, in the local copy. It gives back one line per problem, and the counts.
local ContentProvider = game:GetService("ContentProvider")
local files = {
	{ "Railgun", 119388955265235, 1.9 },
	{ "MachineGun1", 121592466083798, 0.34 },
	{ "MachineGun2", 134772956255353, 0.34 },
	{ "MachineGun3", 94934504245240, 0.34 },
	{ "MachineGun4", 117389881730089, 0.34 },
	{ "Hit", 89481003734752, 0.7 },
	{ "step1", 123968118683259, 0.7 },
	{ "step2", 80761748755117, 0.7 },
	{ "step3", 97605203513016, 0.75 },
	{ "hitmark", 85728580108576, 0.12 },
	{ "heavyhit", 114397089212699, 1.0 },
	{ "scattergun", 96482565669976, 1.0 },
	{ "flak", 107419864782814, 0.7 },
	{ "launcher", 127078529787334, 0.9 },
	{ "mortar", 93377059291085, 1.2 },
	{ "missilelock", 100338226893086, 1.5 },
	{ "missile", 117608502735056, 1.7 },
	{ "seeker1", 116309872894819, 0.3 },
	{ "seeker2", 99404907711209, 0.3 },
	{ "seeker3", 96422805666215, 0.3 },
	{ "drone1", 93118115495032, 0.28 },
	{ "drone2", 92030867364982, 0.28 },
	{ "drone3", 110265280593204, 0.28 },
	{ "repairbeam", 104292908942193, 3.0 },
	{ "punch", 86868855297096, 0.6 },
	{ "blade", 74155168047892, 0.7 },
	{ "burst", 123660606946022, 1.2 },
	{ "mortarfall", 84881432700869, 1.9 },
	{ "mortarburst", 136428843805696, 2.4 },
	{ "flakburst", 99406473244136, 1.1 },
	{ "shieldhit", 118325395337799, 0.6 },
	{ "shieldbreak", 75775298805654, 1.4 },
	{ "shieldup", 125365251489453, 1.3 },
	{ "partbreak", 128870595685097, 1.6 },
	{ "explode", 104787260339811, 4.0 },
	{ "ram", 128324095020196, 1.6 },
	{ "blink", 77127034378664, 1.0 },
	{ "emp", 92787546710456, 2.0 },
	{ "jammed1", 137623144085288, 0.35 },
	{ "jammed2", 79338500359059, 0.35 },
	{ "repair", 89048387694715, 3.0 },
	{ "scrap", 89196083844072, 0.7 },
	{ "lowpower", 107144626284060, 0.6 },
	{ "thruststart", 140428306047512, 0.8 },
	{ "thrust", 123318046759449, 3.0 },
	{ "hover", 139657954195014, 3.0 },
	{ "wheels", 78097777262536, 3.0 },
	{ "tracks", 119731113589702, 3.0 },
	{ "skate", 130061632530434, 3.0 },
	{ "jump", 84194037795241, 0.8 },
	{ "land", 106862147850210, 1.8 },
	{ "place1", 126872138199206, 0.27 },
	{ "place2", 130449919984329, 0.27 },
	{ "place3", 96250842712605, 0.27 },
	{ "remove", 80645703995647, 0.4 },
	{ "turn", 128074254360905, 0.11 },
	{ "paint", 77852131741774, 0.55 },
	{ "countdown", 115719323924070, 0.3 },
	{ "doorshut", 84540413822743, 2.2 },
	{ "lift", 74007926117466, 4.0 },
	{ "fightstart", 131410185486156, 2.6 },
	{ "kill", 136449836993825, 1.2 },
	{ "wrecked", 79479852019103, 2.2 },
	{ "win", 83822347473204, 4.0 },
	{ "lose", 103065351282126, 3.2 },
	{ "hangar", 96119156637532, 20.0 },
	{ "plugin", 112743701621773, 1.6 },
	{ "unplug", 106714816861639, 1.1 },
	{ "travel", 120272339942762, 0.9 },
	{ "crateland", 94695630601973, 1.1 },
	{ "craterattle", 96648407342993, 1.25 },
	{ "crateopen1", 128328652351159, 1.2 },
	{ "crateopen2", 108405140638536, 1.7 },
	{ "crateopen3", 87697142181252, 2.6 },
	{ "crateopen4", 102854042426810, 4.0 },
	{ "reveal", 118117241204437, 0.6 },
	{ "fuse", 134097776067378, 2.2 },
	{ "reward", 139970094500436, 1.0 },
	{ "levelup", 122412518320150, 2.0 },
	{ "alert", 73898014709336, 0.32 },
	{ "alertrare", 110440017444989, 1.6 },
	{ "invite", 94246407599445, 0.9 },
	{ "announce", 130772157384353, 1.3 },
	{ "emote", 78246411405514, 0.4 },
	{ "squadup", 76142578348633, 1.0 },
	{ "dance", 87631055855585, 4.36 },
	{ "arena", 96830159943734, 20.0 },
	{ "creak1", 136248694012596, 3.4 },
	{ "creak2", 134255166131739, 3.45 },
	{ "creak3", 102066760362365, 3.45 },
	{ "domehit", 84248681975979, 1.2 },
	{ "iceage_fire", 132556974268724, 0.8 },
	{ "iceage_hit", 117049945968849, 0.9 },
	{ "meteor_fire", 80941215159136, 0.9 },
	{ "meteor_hit", 117549343651863, 1.0 },
	{ "fossil_fire", 84435118314348, 0.75 },
	{ "fossil_hit", 71088066390354, 0.75 },
	{ "ashfall_fire", 134437775772950, 0.85 },
	{ "ashfall_hit", 135217125472606, 1.0 },
	{ "reaper_fire", 109484183917388, 0.8 },
	{ "reaper_hit", 93949225372481, 0.9 },
	{ "heaven_fire", 91062048714978, 0.9 },
	{ "heaven_hit", 134378345603356, 1.1 },
	{ "seraph_fire", 108966849118827, 0.8 },
	{ "seraph_hit", 88544344808172, 0.9 },
	{ "sunrise_fire", 125545312775802, 0.95 },
	{ "sunrise_hit", 99897217168216, 1.1 },
	{ "judgment_fire", 135409789202091, 0.9 },
	{ "judgment_hit", 92928651927759, 1.1 },
	{ "pilgrim_fire", 104158109235170, 0.6 },
	{ "pilgrim_hit", 116118912723330, 0.8 },
	{ "horizon_fire", 93747470128059, 0.75 },
	{ "horizon_hit", 124190359611680, 1.1 },
	{ "nightmare_fire", 72081129274364, 0.8 },
	{ "nightmare_hit", 101276037311104, 1.1 },
	{ "worldsend_fire", 76559172340485, 0.95 },
	{ "worldsend_hit", 125718127107472, 1.3 },
	{ "zerohour_fire", 116468545662578, 0.8 },
	{ "zerohour_hit", 100432399400313, 1.0 },
	{ "knowledge_fire", 124283542127227, 0.8 },
	{ "knowledge_hit", 106571121528104, 0.8 },
	{ "dragonemp", 103667846732171, 2.6 },
	{ "wolfblink", 109326314340109, 1.1 },
	{ "mirrorbreak", 104518376968150, 1.9 },
}
local folder = Instance.new("Folder")
folder.Name = "SoundCheck"
folder.Parent = workspace
local sounds, status = {}, {}
for index, file in files do
	local sound = Instance.new("Sound")
	sound.Name = file[1]
	sound.SoundId = "rbxassetid://" .. file[2]
	sound.Parent = folder
	sounds[index] = sound
end
ContentProvider:PreloadAsync(sounds, function(id, state)
	status[id] = state.Name
end)
local start = os.clock()
repeat
	task.wait(0.5)
	local open = 0
	for _, sound in sounds do
		if not sound.IsLoaded or sound.TimeLength == 0 then
			open += 1
		end
	end
until open == 0 or os.clock() - start > 60
local lines, good = {}, 0
for index, file in files do
	local sound = sounds[index]
	if sound.IsLoaded and math.abs(sound.TimeLength - file[3]) <= 0.15 then
		good += 1
	else
		table.insert(
			lines,
			`{file[1]} {file[2]}: {status[sound.SoundId]}, loaded {sound.IsLoaded}, {sound.TimeLength} s instead of {file[3]} s`
		)
	end
end
folder:Destroy()
table.insert(lines, `{good} of {#files} loaded with the right length`)
return table.concat(lines, "\n")
