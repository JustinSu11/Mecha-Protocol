--!strict
-- The Roblox ids of the pictures in `effects/`, by file name. `Vfx.pictures` says what each one is for. A picture has to
-- be uploaded and named here before anything can show it, and `tests/vfx.luau` fails until every one is.
local FxImages: { [string]: string } = {
	Arc = "rbxassetid://88757158912102",
	Billow1 = "rbxassetid://139075292832531",
	Billow2 = "rbxassetid://118525144999552",
	Blaze1 = "rbxassetid://79668707617903",
	Blaze2 = "rbxassetid://76566575554849",
	Ember = "rbxassetid://93628933324185",
	Flare = "rbxassetid://131402405520618",
	Glow = "rbxassetid://79931591872664",
	Haze = "rbxassetid://115134932731396",
	Heart = "rbxassetid://81263855969006",
	HexShard = "rbxasset://textures/mecha-comb-test/HexShard.png",
	Hexagon = "rbxasset://textures/mecha-comb-test/Hexagon.png",
	Jet1 = "rbxassetid://119946395987867",
	Jet2 = "rbxassetid://106170659087943",
	Molten = "rbxassetid://79215389122954",
	Needle = "rbxassetid://98062665205018",
	Ring = "rbxassetid://124147885145102",
	Shard = "rbxassetid://75355545018276",
	Star = "rbxassetid://100486839126555",
}

return FxImages
