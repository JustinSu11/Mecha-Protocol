--!nocheck
-- Puts the film's models into the place: ReplicatedStorage.CrateFilms.Kingpin with a MeshPart for each uploaded mesh and the
-- folder Surfaces. Run in Edit with IDS (from the upload) filled in. Everything else of the place stays as it is, and a
-- second run replaces only its own folder.
local AssetService = game:GetService("AssetService")
local HttpService = game:GetService("HttpService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local IDS = HttpService:JSONDecode([==[{"meshes":{"Slab0T":71477499704328,"Slab0S":117120865735611,"Slab1T":98663993969901,"Slab1S":132136209495983,"Slab2T":113695514057717,"Slab2S":96996302094280,"Slab3T":133654571677006,"Slab3S":84940749758147,"Slab4T":82149171246488,"Slab4S":123163735047599,"Slab5T":114805134610970,"Slab5S":130108841340082,"Slab6T":99582879999678,"Slab6S":125015021207294,"Slab7T":128886828818735,"Slab7S":88322307662299,"Slab8T":78997464848133,"Slab8S":77788480485995,"Slab9T":138790164238584,"Slab9S":140489252190794,"Slab10T":136545468205511,"Slab10S":84087705838293,"Slab11T":73527571764199,"Slab11S":138083823232769,"Slab12T":108724398123990,"Slab12S":125601083167216,"Slab13T":94848161281181,"Slab13S":105809680982679,"Slab14T":115639698572543,"Slab14S":111317412550702,"Slab15T":90290373970110,"Slab15S":77440032369296,"Slab16T":85623004221780,"Slab16S":130054629259248,"Slab17T":123965697529873,"Slab17S":81013327844322,"Slab18T":126608866273000,"Slab18S":102835395579423,"Slab19T":91569030872555,"Slab19S":83046910602207,"Slab20T":124509217594097,"Slab20S":93560120135093,"Slab21T":129952389382770,"Slab21S":120118806463833,"Slab22T":71394655556594,"Slab22S":104298579991541,"Slab23T":137416243531131,"Slab23S":138142613805824,"Slab24T":71359842351424,"Slab24S":102921381027495,"Slab25T":92297109972390,"Slab25S":110186244699950,"Slab26T":117370271536296,"Slab26S":87921980939522,"Slab27T":117556225986953,"Slab27S":121728497635763,"Slab28T":104017207263812,"Slab28S":131752521172596,"Slab29T":117731402837380,"Slab29S":82237022023404,"RimT":82688095378353,"RimS":124832867108489,"Rock1":114708939238461,"Rock2":117820742911372,"Rock3":110470007824256,"Rod1":79348445351115,"Rod2":90569330987069,"Rod3":83517051784597,"Rod4":72751750524723,"Rod5":138740416033846,"Rod6":130806042060287,"LetterCBody":77898915943759,"LetterCDark":113692701774879,"LetterCPlate":140288985409551,"LetterCBolt":120596585293167,"LetterCTube":118734361742769,"LetterABody":127970263272915,"LetterADark":87923540482199,"LetterAPlate":136036531712665,"LetterABolt":107661477388253,"LetterATube":120905397606869,"LetterLBody":90208599631121,"LetterLDark":131720020130947,"LetterLPlate":137378479302180,"LetterLBolt":135276418008967,"LetterLTube":133096847964633,"LetterMBody":92839401645215,"LetterMDark":125891408221146,"LetterMPlate":133083973459296,"LetterMBolt":130502651339401,"LetterMTube":124243704241339,"LetterIBody":129862837906169,"LetterIDark":109698494453720,"LetterIPlate":115849039986534,"LetterIBolt":104782202877457,"LetterITube":135600894256423,"LetterTBody":96934111913347,"LetterTDark":123199665404729,"LetterTPlate":137575227084195,"LetterTBolt":85448467096119,"LetterTTube":110067553586796,"LetterYBody":83245092629738,"LetterYDark":72405370918041,"LetterYPlate":96634110901239,"LetterYBolt":106119734613970,"LetterYTube":135281233938962,"CaseBar0":107131038380126,"CaseBar1":85108863052701,"CaseBody1":116175013345829,"CaseBody2":80133620483769,"CaseBody3":83625583772551,"CaseBody4":91849375978939,"CaseBodyGem":85283418836917,"CaseBodyGlow":134472569754349,"CaseFinger0j":98269784443923,"CaseFinger0jGem":139093583547982,"CaseFinger0":74044877729256,"CaseFinger0c":88158428714870,"CaseFinger1j":108732753063632,"CaseFinger1jGem":71546216791976,"CaseFinger1":94092328283278,"CaseFinger1c":84995844520603,"CaseFinger2j":99315278424681,"CaseFinger2jGem":74142350158803,"CaseFinger2":128029641847313,"CaseFinger2c":113583117469008,"CaseFinger3j":96728736052421,"CaseFinger3jGem":121635117486409,"CaseFinger3":102732793532678,"CaseFinger3c":87548373516355,"CaseLid1":95063048830623,"CaseLid2":76725457022621,"CaseLidGlow":117385728140452,"GunCoreAccent":109951302640069,"GunCoreGlow":125193130812449,"GunCoreHardware":132998074980495,"GunGimbalAccent":81100239620274,"GunRearAccent":78314375807827,"GunRearGlow":95084280301563,"GunRearHardware":107209017763926,"GunRing0Accent":125558314384779,"GunRing0Primary":119216541892936,"GunRing0Void":76923915766851,"GunRing7Accent":83006599802649,"GunRing7Primary":71019109400618,"GunRing7Void":108220817916967,"GunRing3Accent":122543513155587,"GunRing3Primary":101167533268818,"GunRing3Void":76346609981073,"GunRing10Accent":137806279561752,"GunRing10Primary":81778374610706,"GunRing10Void":88264655546052,"GunRing1Accent":95864368891674,"GunRing1Primary":102304770017634,"GunRing1Void":109666321944020,"GunRing8Accent":93165068079810,"GunRing8Primary":139383353251476,"GunRing8Void":112030258292783,"GunRing5Accent":102371208556239,"GunRing5Primary":71432327081940,"GunRing5Void":123042489086065,"GunRing12Accent":99356146359539,"GunRing12Primary":125949286723595,"GunRing12Void":89459121355959,"GunRing2Accent":87009412765603,"GunRing2Primary":74551480739275,"GunRing2Void":80217945304436,"GunRing9Accent":120761061787268,"GunRing9Primary":132146277354626,"GunRing9Void":135643427459887,"GunRing4Accent":136701074853040,"GunRing4Primary":87586168143054,"GunRing4Void":83555876342972,"GunRing11Accent":88301496876803,"GunRing11Primary":78948530043030,"GunRing11Void":109413588567234,"GunRing6Accent":125297335943204,"GunRing6Primary":87296227051664,"GunRing6Void":105585115250040,"GunRing13Accent":132218802128735,"GunRing13Primary":121558766707476,"GunRing13Void":107709810097088,"GunTail0Accent":126854792259190,"GunTail0Primary":131902287587143,"GunTail0Void":97524604528131,"GunTail1Accent":86997520398115,"GunTail1Primary":129481800181327,"GunTail1Void":134940050601176,"GunTail2Accent":114499003960437,"GunTail2Primary":125343106766149,"GunTail2Void":78165011700677,"GunTail3Accent":94999706809703,"GunTail3Primary":116525790167213,"GunTail3Void":85073400158302,"GunCoil4Accent":91707097747888,"GunCoil4Hardware":80371294047496,"GunCoil3Accent":88381683494037,"GunCoil3Hardware":90080274482142,"GunCoil1Accent":77654102345905,"GunCoil1Hardware":83190880580744,"GunCoil0Accent":108602034169814,"GunCoil0Hardware":135372239834452,"GunPl0Accent":133936978665056,"GunPl0Primary":95330001905659,"GunPl0Void":79621139058495,"GunPl7Accent":112183736108819,"GunPl7Primary":111670179845904,"GunPl7Void":102946009177538,"GunPl4Accent":123690121772029,"GunPl4Primary":109883764095795,"GunPl4Void":95743752334030,"GunPl11Accent":82636963451371,"GunPl11Primary":100577270905779,"GunPl11Void":78493853668598,"GunPl1Accent":87978282339687,"GunPl1Primary":122723987890161,"GunPl1Void":136871273336877,"GunPl8Accent":125836030647662,"GunPl8Primary":116479562793414,"GunPl8Void":87247643858117,"GunPl5Accent":103013321989277,"GunPl5Primary":128411585762079,"GunPl5Void":104883372446213,"GunPl12Accent":102415841817821,"GunPl12Primary":85183793704916,"GunPl12Void":90609987354846,"GunPl2Accent":112348584100423,"GunPl2Primary":126600065255094,"GunPl2Void":92058263714794,"GunPl9Accent":107300672988568,"GunPl9Primary":117641373425543,"GunPl9Void":88841467454155,"GunPl6Accent":85455556027468,"GunPl6Primary":73559564083186,"GunPl6Void":73701276364798,"GunPl13Accent":92435129796114,"GunPl13Primary":86999012281643,"GunPl13Void":81307339979630,"GunPl3Accent":71076281641855,"GunPl3Primary":95995245581348,"GunPl3Void":139587737493674,"GunPl10Accent":89622705159799,"GunPl10Primary":130891830600964,"GunPl10Void":94051612672766,"GunRail0Glow":114924801965267,"GunRail0Hardware":115814695859065,"GunRail1Glow":136904708334579,"GunRail1Hardware":117675797733352,"Sleeve1":127088054736702,"PistonRod1":84059996643203,"Sleeve2":107320917345345,"PistonRod2":102757518751013,"Ferrule":95089280874719,"Gas1":121079435846041,"Gas2":123216988342872,"Gas3":105047002292532,"GasEye":77175443925525,"YardRoadWide":97869103982143,"YardMastWide":115411662871439,"YardGateWide":109026115160042,"YardTowerGlassWide":140225132415424,"YardGateOverWide":93118641025692,"YardCurbInnerWide":98037368645668,"YardGroundAWide":134860244378484,"YardTowerWide":121449056041658,"YardPaintRoadWide":85266954925831,"YardDrainOuterWide":91731013316051,"YardPlazaWide":89618961928255},"surfaces":{"case":{"color":75486524108538,"normal":100723916960396,"rough":137521822241404,"metal":119970882890713},"side":{"color":104055071520620,"normal":106355799658160,"rough":117867133547593,"metal":97058973068900,"glow":117897696791440},"steel":{"color":124856423595106,"normal":122993958688787,"rough":110041746494885,"metal":72699029123263},"void":{"color":99561634038776,"rough":137136734943032,"metal":91266014141998,"glow":83953664759308}}}]==])
local WANTED = 268
local PANE = 93774038055196

local films = ReplicatedStorage:FindFirstChild("CrateFilms") or Instance.new("Folder")
films.Name = "CrateFilms"
local made = Instance.new("Folder")
made.Name = "Kingpin"
local count, failed = 0, {}
for name, id in IDS.meshes do
	local ok, part
	for attempt = 1, 4 do
		ok, part = pcall(function()
			return AssetService:CreateMeshPartAsync(Content.fromAssetId(id), {
				CollisionFidelity = Enum.CollisionFidelity.Box,
				RenderFidelity = Enum.RenderFidelity.Precise,
			})
		end)
		if ok then
			break
		end
		task.wait(attempt * 2)
	end
	if ok then
		part.Name = name
		part.Anchored, part.CanCollide, part.CanTouch, part.CanQuery = true, false, false, false
		part.Parent = made
		count += 1
	else
		table.insert(failed, `{name}: {part}`)
	end
end
-- The flat square that carries the sky on weak devices. Its box is larger than a MeshPart can be, so it is a SpecialMesh.
local pane = Instance.new("SpecialMesh")
pane.Name, pane.MeshType, pane.MeshId, pane.Parent = "Pane", Enum.MeshType.FileMesh, `rbxassetid://{PANE}`, made
local surfaces = Instance.new("Folder")
surfaces.Name = "Surfaces"
surfaces.Parent = made
for name, maps in IDS.surfaces do
	local surface = Instance.new("SurfaceAppearance")
	surface.Name = name
	for map, id in maps do
		if map == "glow" then
			surface.EmissiveMaskContent = Content.fromAssetId(id)
			surface.EmissiveStrength = if name == "void" then 2 else 1.5
		else
			surface[({ color = "ColorMap", normal = "NormalMap", rough = "RoughnessMap", metal = "MetalnessMap" })[map]] =
				`rbxassetid://{id}`
		end
	end
	if name == "steel" then
		surface.AlphaMode = Enum.AlphaMode.Overlay
	end
	surface.Parent = surfaces
end
-- The broken ground looks like the yard's own floor.
local floor = nil
for _, part in workspace:GetDescendants() do
	if part:IsA("MeshPart") and string.find(part.Name, "YardGround") then
		floor = part:FindFirstChildOfClass("SurfaceAppearance")
		if floor then
			break
		end
	end
end
if floor then
	local ground = floor:Clone()
	ground.Name = "ground"
	ground.Parent = surfaces
else
	table.insert(failed, "no floor in the yard to copy")
end
if count == WANTED and #failed == 0 then
	local old = films:FindFirstChild("Kingpin")
	if old then
		old:Destroy()
	end
	made.Parent = films
	films.Parent = ReplicatedStorage
	return `KINGPIN MODELS IN: {count} meshes, {#surfaces:GetChildren()} surfaces`
end
made:Destroy()
return `NOTHING CHANGED: {count} of {WANTED} meshes. {table.concat(failed, "; ")}`
