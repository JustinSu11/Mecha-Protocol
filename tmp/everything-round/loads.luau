-- Made by make-loads.py. Asks Roblox for every picture, sound and animation that the code names and prints LOADS lines.
-- Run it in Edit, in the place where the game is. It changes nothing.
local ContentProvider = game:GetService("ContentProvider")
local LIST = {
	{ "Image", "PartAuras.Fire", "77291697056409" },
	{ "Image", "UiImages.DAILY", "136303997999181" },
	{ "Image", "UiImages.TRAVEL", "129564427529022" },
	{ "Image", "UiImages.ACHIEVEMENTS", "79890437113676" },
	{ "Image", "UiImages.SHOP", "88758369250753" },
	{ "Image", "UiImages.INVENTORY", "72521299383507" },
	{ "Image", "UiImages.OUTFIT", "133036897366970" },
	{ "Image", "UiImages.INVITE", "76454720394100" },
	{ "Image", "UiImages.CLAN", "125032994008752" },
	{ "Image", "UiImages.LEADERBOARD", "104490457231535" },
	{ "Image", "UiImages.LEADERBOARD", "98393607494297" },
	{ "Image", "UiImages.SETTINGS", "86646339407904" },
	{ "Image", "UiImages.Invite", "129576666509579" },
	{ "Image", "UiImages.Stats", "82336272741141" },
	{ "Image", "UiImages.Friend", "99314856389532" },
	{ "Image", "UiImages.Clan", "80248405064680" },
	{ "Image", "UiImages.Block", "112187854252882" },
	{ "Image", "UiImages.Scrap", "133163246073108" },
	{ "Image", "UiImages.ScrapPile", "136739099985334" },
	{ "Image", "UiImages.ScrapHeap", "137545903199588" },
	{ "Image", "UiImages.Xp", "80367721255022" },
	{ "Image", "UiImages.KindAll", "97800055905516" },
	{ "Image", "UiImages.KindWeapons", "122504120882992" },
	{ "Image", "UiImages.KindMovement", "74615994593301" },
	{ "Image", "UiImages.KindStructure", "95898136438173" },
	{ "Image", "UiImages.KindUtility", "96810522309427" },
	{ "Image", "UiImages.Border1", "115975713593525" },
	{ "Image", "UiImages.Border2", "94946965012798" },
	{ "Image", "UiImages.Border3", "130898751606543" },
	{ "Image", "UiImages.Border4", "132643545255164" },
	{ "Image", "UiImages.Border5", "110276595915261" },
	{ "Image", "UiImages.Border6", "71881480570079" },
	{ "Image", "UiImages.Border7", "72685948878698" },
	{ "Image", "UiImages.Border8", "83548661535798" },
	{ "Image", "UiImages.Border9", "96151054264481" },
	{ "Image", "UiImages.Border10", "71826577213936" },
	{ "Image", "UiImages.Border11", "73951601766585" },
	{ "Image", "UiImages.Border12", "85108859467254" },
	{ "Image", "UiImages.Star", "94369511766202" },
	{ "Image", "UiImages.LoadingJoin", "87052544327641" },
	{ "Image", "UiImages.LoadingHome", "78316733971931" },
	{ "Image", "UiImages.BuyPlate", "113476064234255" },
	{ "Animation", "Emotes.", "507770239" },
	{ "Animation", "Emotes.", "507770453" },
	{ "Animation", "Emotes.", "507770677" },
	{ "Animation", "Emotes.", "507770818" },
	{ "Animation", "Emotes.", "507771019" },
	{ "Animation", "Emotes.", "507776043" },
	{ "Animation", "Emotes.", "507777268" },
	{ "Image", "FxImages.Arc", "88757158912102" },
	{ "Image", "FxImages.Billow1", "139075292832531" },
	{ "Image", "FxImages.Billow2", "118525144999552" },
	{ "Image", "FxImages.Blaze1", "79668707617903" },
	{ "Image", "FxImages.Blaze2", "76566575554849" },
	{ "Image", "FxImages.Ember", "93628933324185" },
	{ "Image", "FxImages.Flare", "131402405520618" },
	{ "Image", "FxImages.Glow", "79931591872664" },
	{ "Image", "FxImages.Haze", "115134932731396" },
	{ "Image", "FxImages.Heart", "81263855969006" },
	{ "Image", "FxImages.Jet1", "119946395987867" },
	{ "Image", "FxImages.Jet2", "106170659087943" },
	{ "Image", "FxImages.Molten", "79215389122954" },
	{ "Image", "FxImages.Needle", "98062665205018" },
	{ "Image", "FxImages.Ring", "124147885145102" },
	{ "Image", "FxImages.Shard", "75355545018276" },
	{ "Image", "FxImages.Star", "100486839126555" },
	{ "Mesh", "FxMeshes.ShieldBall", "86791219605287" },
	{ "Mesh", "FxMeshes.ShieldTile", "129212034074620" },
	{ "Sound", "SoundFiles.Cannon", "75790607242698" },
	{ "Sound", "SoundFiles.CannonHit", "134366468414228" },
	{ "Sound", "SoundFiles.CannonGround", "130683041367337" },
	{ "Sound", "SoundFiles.MachineGun", "87976140296324" },
	{ "Sound", "SoundFiles.MachineGun", "89364376692666" },
	{ "Sound", "SoundFiles.MachineGun", "122861660839609" },
	{ "Sound", "SoundFiles.MachineGun", "137581366386793" },
	{ "Sound", "SoundFiles.Railgun", "97821589725947" },
	{ "Sound", "SoundFiles.RailgunHit", "113622334392916" },
	{ "Sound", "SoundFiles.Explode", "84721844658689" },
	{ "Sound", "SoundFiles.Launcher", "72545735641082" },
	{ "Sound", "SoundFiles.Burst", "78433026825319" },
	{ "Sound", "SoundFiles.FlakBurst", "139537117896555" },
	{ "Sound", "SoundFiles.Mortar", "106585006318294" },
	{ "Sound", "SoundFiles.Missile", "79510650827665" },
	{ "Sound", "SoundFiles.Punch", "101355223179633" },
	{ "Sound", "SoundFiles.ShieldBreak", "110389705314693" },
	{ "Sound", "SoundFiles.ShieldUp", "117673045980089" },
	{ "Sound", "SoundFiles.Step", "112693090639664" },
	{ "Sound", "SoundFiles.Step", "116822428139470" },
	{ "Sound", "SoundFiles.Step", "140120102592040" },
	{ "Sound", "SoundFiles.Jump", "70636786357296" },
	{ "Sound", "SoundFiles.Land", "82632729141776" },
	{ "Sound", "SoundFiles.ThrustStart", "90508616378236" },
	{ "Sound", "SoundFiles.Thrust", "78285309379322" },
	{ "Sound", "SoundFiles.Hover", "89238429772522" },
	{ "Sound", "SoundFiles.HoverFast", "115565044368082" },
	{ "Sound", "SoundFiles.Tracks", "74292596790014" },
	{ "Sound", "SoundFiles.Lift", "126248397949210" },
	{ "Sound", "SoundFiles.Wrecked", "76692702713274" },
	{ "Sound", "SoundFiles.Creak", "113984342511533" },
	{ "Sound", "SoundFiles.Creak", "108979103323906" },
	{ "Sound", "SoundFiles.Creak", "116135896989512" },
	{ "Sound", "SoundFiles.Travel", "118284002441125" },
	{ "Sound", "SoundFiles.Hangar", "117398043318047" },
	{ "Sound", "SoundFiles.CrateLand", "139147172393882" },
	{ "Sound", "SoundFiles.Hit", "89481003734752" },
	{ "Sound", "SoundFiles.Scattergun", "96482565669976" },
	{ "Sound", "SoundFiles.Flak", "107419864782814" },
	{ "Sound", "SoundFiles.MissileLock", "100338226893086" },
	{ "Sound", "SoundFiles.Seeker", "116309872894819" },
	{ "Sound", "SoundFiles.Seeker", "99404907711209" },
	{ "Sound", "SoundFiles.Seeker", "96422805666215" },
	{ "Sound", "SoundFiles.Drone", "93118115495032" },
	{ "Sound", "SoundFiles.Drone", "92030867364982" },
	{ "Sound", "SoundFiles.Drone", "110265280593204" },
	{ "Sound", "SoundFiles.RepairBeam", "104292908942193" },
	{ "Sound", "SoundFiles.Blade", "74155168047892" },
	{ "Sound", "SoundFiles.HeavyHit", "114397089212699" },
	{ "Sound", "SoundFiles.Ram", "128324095020196" },
	{ "Sound", "SoundFiles.MortarFall", "84881432700869" },
	{ "Sound", "SoundFiles.MortarBurst", "136428843805696" },
	{ "Sound", "SoundFiles.ShieldHit", "118325395337799" },
	{ "Sound", "SoundFiles.PartBreak", "128870595685097" },
	{ "Sound", "SoundFiles.Blink", "77127034378664" },
	{ "Sound", "SoundFiles.Emp", "92787546710456" },
	{ "Sound", "SoundFiles.Jammed", "137623144085288" },
	{ "Sound", "SoundFiles.Jammed", "79338500359059" },
	{ "Sound", "SoundFiles.Repair", "89048387694715" },
	{ "Sound", "SoundFiles.LowPower", "107144626284060" },
	{ "Sound", "SoundFiles.HitMark", "85728580108576" },
	{ "Sound", "SoundFiles.Wheels", "78097777262536" },
	{ "Sound", "SoundFiles.Skate", "130061632530434" },
	{ "Sound", "SoundFiles.Countdown", "115719323924070" },
	{ "Sound", "SoundFiles.DoorShut", "84540413822743" },
	{ "Sound", "SoundFiles.FightStart", "131410185486156" },
	{ "Sound", "SoundFiles.Kill", "136449836993825" },
	{ "Sound", "SoundFiles.Win", "83822347473204" },
	{ "Sound", "SoundFiles.Lose", "103065351282126" },
	{ "Sound", "SoundFiles.PlugIn", "112743701621773" },
	{ "Sound", "SoundFiles.Unplug", "106714816861639" },
	{ "Sound", "SoundFiles.Place", "126872138199206" },
	{ "Sound", "SoundFiles.Place", "130449919984329" },
	{ "Sound", "SoundFiles.Place", "96250842712605" },
	{ "Sound", "SoundFiles.Remove", "80645703995647" },
	{ "Sound", "SoundFiles.Turn", "128074254360905" },
	{ "Sound", "SoundFiles.CrateRattle", "96648407342993" },
	{ "Sound", "SoundFiles.CrateOpen1", "128328652351159" },
	{ "Sound", "SoundFiles.CrateOpen2", "108405140638536" },
	{ "Sound", "SoundFiles.CrateOpen3", "87697142181252" },
	{ "Sound", "SoundFiles.CrateOpen4", "102854042426810" },
	{ "Sound", "SoundFiles.Reveal", "118117241204437" },
	{ "Sound", "SoundFiles.Fuse", "134097776067378" },
	{ "Sound", "SoundFiles.Reward", "139970094500436" },
	{ "Sound", "SoundFiles.LevelUp", "122412518320150" },
	{ "Sound", "SoundFiles.Alert", "73898014709336" },
	{ "Sound", "SoundFiles.Arena", "96830159943734" },
	{ "Sound", "UiSound.Hover", "81545962799634" },
	{ "Sound", "UiSound.Press", "96164509145324" },
}
local items: { Instance } = {}
local names: { [string]: string } = {}
for _, one in LIST do
	local id = "rbxassetid://" .. one[3]
	names[id] = one[1] .. " " .. one[2]
	if one[1] == "Sound" then
		local sound = Instance.new("Sound")
		sound.SoundId = id
		table.insert(items, sound)
	elseif one[1] == "Animation" then
		local animation = Instance.new("Animation")
		animation.AnimationId = id
		table.insert(items, animation)
	elseif one[1] == "Image" then
		local decal = Instance.new("Decal")
		decal.Texture = id
		table.insert(items, decal)
	end
end
local good, heard = 0, {}
-- An effect's mesh becomes a part the way the game does it.
for _, one in LIST do
	if one[1] == "Mesh" then
		local id = "rbxassetid://" .. one[3]
		heard[id] = true
		local isThere, made = pcall(function()
			return game:GetService("AssetService"):CreateMeshPartAsync(Content.fromUri(id))
		end)
		if isThere then
			good += 1
			made:Destroy()
		else
			warn("LOADS NOT", names[id], id, made)
		end
	end
end
ContentProvider:PreloadAsync(items, function(id: string, status: Enum.AssetFetchStatus)
	heard[id] = true
	if status == Enum.AssetFetchStatus.Success then
		good += 1
	else
		warn("LOADS NOT", names[id] or "?", id, status.Name)
	end
end)
for id, name in names do
	if not heard[id] then
		warn("LOADS SILENT", name, id)
	end
end
print("LOADS", good, "of", #LIST, "load in", game.Name)
for _, item in items do
	item:Destroy()
end
