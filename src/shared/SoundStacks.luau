--!strict
-- Sounds that are several recordings at once, by name, and each recording has one job. They are from Pro Sound Effects in
-- Roblox's Creator Store, which are free to play by asset ID and not ours to upload again, so the game stacks them while
-- it plays. Every other sound is in `SoundFiles`. Justin picked the flak gun's on 2027-01-01, without one more
-- recording that was in its burst: "Get rid of the shrapnel whiz and the new one would be good".
-- `speed` also sets the pitch. A recording is at full volume for `hold` seconds and then dies away, to a third every
-- `fade` seconds. The numbers are Claude's choice, and keep each sound as loud as the one that it replaced.
type Layer = { asset: number, volume: number, speed: number?, hold: number?, fade: number? }
local stacks: { [string]: { Layer } } = {
	Flak = {
		-- The body, the deep push and the snap of the shot.
		{ asset = 9114706864, volume = 0.29, speed = 0.7, hold = 0.11, fade = 0.06 },
		{ asset = 9114727327, volume = 0.16, speed = 0.9, hold = 0.07, fade = 0.05 },
		{ asset = 9113188870, volume = 0.15, speed = 0.75, hold = 0.05, fade = 0.04 },
	},
	FlakBurst = {
		-- The blast, its crack and the debris, which starts 0.2 seconds late by itself.
		{ asset = 9114363404, volume = 0.64, speed = 1.1, hold = 0.15, fade = 0.45 },
		{ asset = 9114224354, volume = 0.26, speed = 1.1, hold = 0.06, fade = 0.3 },
		{ asset = 9116556641, volume = 0.15, speed = 0.8, hold = 0.67, fade = 0.3 },
	},
}

return stacks
