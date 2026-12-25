-- Gives the eight pilots in ServerStorage.PilotLooks their new outfits. Run it in Studio, in Edit, with the IDs of the uploaded meshes in
-- IDS. Every piece is a MeshPart in the look's folder Workwear, held by a Weld on one part of the body, so no joint changes.
local AssetService = game:GetService("AssetService")
local ServerStorage = game:GetService("ServerStorage")
local LOOKS = {
	Echo = {
		suit = "#9F835A", legs = "#826C4D", skin = "#75432D", hands = "#75432D", feet = "#3B3029",
		pieces = {
			{ on = "UpperTorso", name = "Collar", mesh = "PilotShared.UpperTorso_Collar", color = "#6F5C3F", at = Vector3.new(0.0, 0.0894, 0.0041) },
			{ on = "UpperTorso", name = "Dark", mesh = "PilotEcho.UpperTorso_Dark", color = "#1F2024", at = Vector3.new(0.0, 0.0601, -0.0131) },
			{ on = "UpperTorso", name = "Plate", mesh = "PilotShared.UpperTorso_Plate", color = "#D6CBB0", at = Vector3.new(0.0, 0.1, -0.0153) },
			{ on = "UpperTorso", name = "Steel", mesh = "PilotShared.UpperTorso_Steel", color = "#7E8489", at = Vector3.new(0.0001, 0.095, 0.0073) },
			{ on = "LeftLowerArm", name = "Tag", mesh = "PilotShared.LeftLowerArm_Tag", color = "#3E434A", at = Vector3.new(-0.113, -0.1835, -0.0037) },
			{ on = "RightLowerArm", name = "Cuff", mesh = "PilotShared.RightLowerArm_Cuff", color = "#6F5C3F", at = Vector3.new(0.0745, -0.196, -0.0052) },
			{ on = "LeftLowerLeg", name = "Boot", mesh = "PilotShared.LeftLowerLeg_Boot", color = "#66533F", at = Vector3.new(-0.0535, -0.0315, -0.017) },
			{ on = "RightLowerLeg", name = "Boot", mesh = "PilotShared.RightLowerLeg_Boot", color = "#66533F", at = Vector3.new(0.0535, -0.0084, -0.0143) },
			{ on = "LeftFoot", name = "Boot", mesh = "PilotShared.LeftFoot_Boot", color = "#6B5F50", at = Vector3.new(-0.0522, 0.0225, -0.0327) },
			{ on = "RightFoot", name = "Boot", mesh = "PilotShared.RightFoot_Boot", color = "#6B5F50", at = Vector3.new(0.0522, 0.0225, -0.0327) },
			{ on = "Head", name = "Hair", mesh = "PilotEcho.Head_Hair", color = "#2C211C", at = Vector3.new(0.0, 0.2423, 0.0372) },
			{ on = "Head", name = "Headset", mesh = "PilotEcho.Head_Headset", color = "#24262B", at = Vector3.new(0.0, 0.2072, -0.0087) },
			{ on = "Head", name = "Plates", mesh = "PilotEcho.Head_Plates", color = "#D8942A", at = Vector3.new(0.0, 0.069, 0.3045) },
			{ on = "Head", name = "Steel", mesh = "PilotEcho.Head_Steel", color = "#A4AAAE", at = Vector3.new(0.0, 0.6481, 0.3054) },
		},
	},
	Relay = {
		suit = "#606C40", legs = "#565C3B", skin = "#F1C598", hands = "#F1C598", feet = "#3B3029",
		pieces = {
			{ on = "UpperTorso", name = "Collar", mesh = "PilotShared.UpperTorso_Collar", color = "#434C2D", at = Vector3.new(0.0, 0.0894, 0.0041) },
			{ on = "UpperTorso", name = "Dark", mesh = "PilotRelay.UpperTorso_Dark", color = "#1F2024", at = Vector3.new(0.0, 0.0601, -0.0131) },
			{ on = "UpperTorso", name = "Plate", mesh = "PilotShared.UpperTorso_Plate", color = "#D6CBB0", at = Vector3.new(0.0, 0.1, -0.0153) },
			{ on = "UpperTorso", name = "Steel", mesh = "PilotShared.UpperTorso_Steel", color = "#7E8489", at = Vector3.new(0.0001, 0.095, 0.0073) },
			{ on = "LeftLowerArm", name = "Tag", mesh = "PilotShared.LeftLowerArm_Tag", color = "#3E434A", at = Vector3.new(-0.113, -0.1835, -0.0037) },
			{ on = "RightLowerArm", name = "Cuff", mesh = "PilotShared.RightLowerArm_Cuff", color = "#434C2D", at = Vector3.new(0.0745, -0.196, -0.0052) },
			{ on = "LeftLowerLeg", name = "Boot", mesh = "PilotShared.LeftLowerLeg_Boot", color = "#66533F", at = Vector3.new(-0.0535, -0.0315, -0.017) },
			{ on = "RightLowerLeg", name = "Boot", mesh = "PilotShared.RightLowerLeg_Boot", color = "#66533F", at = Vector3.new(0.0535, -0.0084, -0.0143) },
			{ on = "LeftFoot", name = "Boot", mesh = "PilotShared.LeftFoot_Boot", color = "#6B5F50", at = Vector3.new(-0.0522, 0.0225, -0.0327) },
			{ on = "RightFoot", name = "Boot", mesh = "PilotShared.RightFoot_Boot", color = "#6B5F50", at = Vector3.new(0.0522, 0.0225, -0.0327) },
			{ on = "Head", name = "Cap", mesh = "PilotRelay.Head_Cap", color = "#A8502A", at = Vector3.new(0.0, 0.4926, 0.015) },
			{ on = "Head", name = "Goggles", mesh = "PilotRelay.Head_Goggles", color = "#2B2A2C", at = Vector3.new(-0.0001, 0.6964, -0.1016) },
			{ on = "Head", name = "Rings", mesh = "PilotRelay.Head_Rings", color = "#9A7B3C", at = Vector3.new(0.0, 0.6699, -0.1127) },
			{ on = "Head", name = "Lenses", mesh = "PilotRelay.Head_Lenses", color = "#A8D0C6", at = Vector3.new(0.0, 0.7443, -0.928) },
		},
	},
	Silt = {
		suit = "#B2842D", legs = "#8F6D2D", skin = "#E8AF7E", hands = "#4A3D33", feet = "#3B3029",
		pieces = {
			{ on = "UpperTorso", name = "Collar", mesh = "PilotShared.UpperTorso_Collar", color = "#7D5C1F", at = Vector3.new(0.0, 0.0894, 0.0041) },
			{ on = "UpperTorso", name = "Dark", mesh = "PilotSilt.UpperTorso_Dark", color = "#1F2024", at = Vector3.new(0.0, 0.0601, -0.0131) },
			{ on = "UpperTorso", name = "Plate", mesh = "PilotShared.UpperTorso_Plate", color = "#D6CBB0", at = Vector3.new(0.0, 0.1, -0.0153) },
			{ on = "UpperTorso", name = "Steel", mesh = "PilotShared.UpperTorso_Steel", color = "#7E8489", at = Vector3.new(0.0001, 0.095, 0.0073) },
			{ on = "LeftLowerArm", name = "Tag", mesh = "PilotShared.LeftLowerArm_Tag", color = "#3E434A", at = Vector3.new(-0.113, -0.1835, -0.0037) },
			{ on = "RightLowerArm", name = "Cuff", mesh = "PilotShared.RightLowerArm_Cuff", color = "#7D5C1F", at = Vector3.new(0.0745, -0.196, -0.0052) },
			{ on = "LeftLowerLeg", name = "Boot", mesh = "PilotShared.LeftLowerLeg_Boot", color = "#66533F", at = Vector3.new(-0.0535, -0.0315, -0.017) },
			{ on = "RightLowerLeg", name = "Boot", mesh = "PilotShared.RightLowerLeg_Boot", color = "#66533F", at = Vector3.new(0.0535, -0.0084, -0.0143) },
			{ on = "LeftFoot", name = "Boot", mesh = "PilotShared.LeftFoot_Boot", color = "#6B5F50", at = Vector3.new(-0.0522, 0.0225, -0.0327) },
			{ on = "RightFoot", name = "Boot", mesh = "PilotShared.RightFoot_Boot", color = "#6B5F50", at = Vector3.new(0.0522, 0.0225, -0.0327) },
			{ on = "Head", name = "Hat", mesh = "PilotSilt.Head_Hat", color = "#5A6350", at = Vector3.new(0.0, 0.7101, 0.0) },
			{ on = "Head", name = "Lamp", mesh = "PilotSilt.Head_Lamp", color = "#3A3D40", at = Vector3.new(0.0, 0.8524, -0.1174) },
			{ on = "Head", name = "Glass", mesh = "PilotSilt.Head_Glass", color = "#FFE3A0", at = Vector3.new(0.0, 0.7995, -0.9297) },
			{ on = "Head", name = "Cloth", mesh = "PilotSilt.Head_Cloth", color = "#8A6A3E", at = Vector3.new(0.0076, 0.1016, 0.2585) },
		},
	},
	Switch = {
		suit = "#903931", legs = "#773830", skin = "#CA895A", hands = "#CA895A", feet = "#3B3029",
		pieces = {
			{ on = "UpperTorso", name = "Collar", mesh = "PilotShared.UpperTorso_Collar", color = "#652822", at = Vector3.new(0.0, 0.0894, 0.0041) },
			{ on = "UpperTorso", name = "Dark", mesh = "PilotSwitch.UpperTorso_Dark", color = "#1F2024", at = Vector3.new(0.0, 0.0601, -0.0131) },
			{ on = "UpperTorso", name = "Plate", mesh = "PilotShared.UpperTorso_Plate", color = "#D6CBB0", at = Vector3.new(0.0, 0.1, -0.0153) },
			{ on = "UpperTorso", name = "Steel", mesh = "PilotShared.UpperTorso_Steel", color = "#7E8489", at = Vector3.new(0.0001, 0.095, 0.0073) },
			{ on = "LeftLowerArm", name = "Tag", mesh = "PilotShared.LeftLowerArm_Tag", color = "#3E434A", at = Vector3.new(-0.113, -0.1835, -0.0037) },
			{ on = "RightLowerArm", name = "Cuff", mesh = "PilotShared.RightLowerArm_Cuff", color = "#652822", at = Vector3.new(0.0745, -0.196, -0.0052) },
			{ on = "LeftLowerLeg", name = "Boot", mesh = "PilotShared.LeftLowerLeg_Boot", color = "#66533F", at = Vector3.new(-0.0535, -0.0315, -0.017) },
			{ on = "RightLowerLeg", name = "Boot", mesh = "PilotShared.RightLowerLeg_Boot", color = "#66533F", at = Vector3.new(0.0535, -0.0084, -0.0143) },
			{ on = "LeftFoot", name = "Boot", mesh = "PilotShared.LeftFoot_Boot", color = "#6B5F50", at = Vector3.new(-0.0522, 0.0225, -0.0327) },
			{ on = "RightFoot", name = "Boot", mesh = "PilotShared.RightFoot_Boot", color = "#6B5F50", at = Vector3.new(0.0522, 0.0225, -0.0327) },
			{ on = "Head", name = "Helmet", mesh = "PilotSwitch.Head_Helmet", color = "#5B5F63", at = Vector3.new(0.0, 0.441, 0.0) },
			{ on = "Head", name = "Base", mesh = "PilotSwitch.Head_Base", color = "#2A2B2E", at = Vector3.new(0.032, 0.3102, -0.0916) },
			{ on = "Head", name = "Blades", mesh = "PilotSwitch.Head_Blades", color = "#B9743A", at = Vector3.new(0.6031, 1.173, 0.0) },
			{ on = "Head", name = "Grip", mesh = "PilotSwitch.Head_Grip", color = "#E0B23A", at = Vector3.new(0.7395, 1.4548, 0.0) },
		},
	},
	Frost = {
		suit = "#387670", legs = "#3A635C", skin = "#E2A888", hands = "#4A3D33", feet = "#3B3029",
		pieces = {
			{ on = "UpperTorso", name = "Collar", mesh = "PilotShared.UpperTorso_Collar", color = "#27534E", at = Vector3.new(0.0, 0.0894, 0.0041) },
			{ on = "UpperTorso", name = "Dark", mesh = "PilotFrost.UpperTorso_Dark", color = "#1F2024", at = Vector3.new(0.0, 0.0601, -0.0131) },
			{ on = "UpperTorso", name = "Plate", mesh = "PilotShared.UpperTorso_Plate", color = "#D6CBB0", at = Vector3.new(0.0, 0.1, -0.0153) },
			{ on = "UpperTorso", name = "Steel", mesh = "PilotShared.UpperTorso_Steel", color = "#7E8489", at = Vector3.new(0.0001, 0.095, 0.0073) },
			{ on = "LeftLowerArm", name = "Tag", mesh = "PilotShared.LeftLowerArm_Tag", color = "#3E434A", at = Vector3.new(-0.113, -0.1835, -0.0037) },
			{ on = "RightLowerArm", name = "Cuff", mesh = "PilotShared.RightLowerArm_Cuff", color = "#27534E", at = Vector3.new(0.0745, -0.196, -0.0052) },
			{ on = "LeftLowerLeg", name = "Boot", mesh = "PilotShared.LeftLowerLeg_Boot", color = "#66533F", at = Vector3.new(-0.0535, -0.0315, -0.017) },
			{ on = "RightLowerLeg", name = "Boot", mesh = "PilotShared.RightLowerLeg_Boot", color = "#66533F", at = Vector3.new(0.0535, -0.0084, -0.0143) },
			{ on = "LeftFoot", name = "Boot", mesh = "PilotShared.LeftFoot_Boot", color = "#6B5F50", at = Vector3.new(-0.0522, 0.0225, -0.0327) },
			{ on = "RightFoot", name = "Boot", mesh = "PilotShared.RightFoot_Boot", color = "#6B5F50", at = Vector3.new(0.0522, 0.0225, -0.0327) },
			{ on = "Head", name = "Shell", mesh = "PilotFrost.Head_Shell", color = "#5A4132", at = Vector3.new(0.0, 0.576, 0.0067) },
			{ on = "Head", name = "Fur", mesh = "PilotFrost.Head_Fur", color = "#CDBFA6", at = Vector3.new(0.0, 0.3427, -0.0392) },
			{ on = "Head", name = "Ice", mesh = "PilotFrost.Head_Ice", color = "#BFE6EE", at = Vector3.new(0.0038, 0.0865, 0.1175) },
			{ on = "Head", name = "Badge", mesh = "PilotFrost.Head_Badge", color = "#7E8489", at = Vector3.new(0.0, 0.6272, -0.8579) },
		},
	},
	Loom = {
		suit = "#385F8B", legs = "#3A536F", skin = "#AC6C41", hands = "#4A3D33", feet = "#3B3029",
		pieces = {
			{ on = "UpperTorso", name = "Collar", mesh = "PilotShared.UpperTorso_Collar", color = "#274261", at = Vector3.new(0.0, 0.0894, 0.0041) },
			{ on = "UpperTorso", name = "Dark", mesh = "PilotLoom.UpperTorso_Dark", color = "#1F2024", at = Vector3.new(0.0, 0.0601, -0.0131) },
			{ on = "UpperTorso", name = "Plate", mesh = "PilotShared.UpperTorso_Plate", color = "#D6CBB0", at = Vector3.new(0.0, 0.1, -0.0153) },
			{ on = "UpperTorso", name = "Steel", mesh = "PilotShared.UpperTorso_Steel", color = "#7E8489", at = Vector3.new(0.0001, 0.095, 0.0073) },
			{ on = "LeftLowerArm", name = "Tag", mesh = "PilotShared.LeftLowerArm_Tag", color = "#3E434A", at = Vector3.new(-0.113, -0.1835, -0.0037) },
			{ on = "RightLowerArm", name = "Cuff", mesh = "PilotShared.RightLowerArm_Cuff", color = "#274261", at = Vector3.new(0.0745, -0.196, -0.0052) },
			{ on = "LeftLowerLeg", name = "Boot", mesh = "PilotShared.LeftLowerLeg_Boot", color = "#66533F", at = Vector3.new(-0.0535, -0.0315, -0.017) },
			{ on = "RightLowerLeg", name = "Boot", mesh = "PilotShared.RightLowerLeg_Boot", color = "#66533F", at = Vector3.new(0.0535, -0.0084, -0.0143) },
			{ on = "LeftFoot", name = "Boot", mesh = "PilotShared.LeftFoot_Boot", color = "#6B5F50", at = Vector3.new(-0.0522, 0.0225, -0.0327) },
			{ on = "RightFoot", name = "Boot", mesh = "PilotShared.RightFoot_Boot", color = "#6B5F50", at = Vector3.new(0.0522, 0.0225, -0.0327) },
			{ on = "Head", name = "Wrap", mesh = "PilotLoom.Head_Wrap", color = "#B8842C", at = Vector3.new(0.0046, 0.7467, 0.0127) },
			{ on = "Head", name = "Band", mesh = "PilotLoom.Head_Band", color = "#7C2F22", at = Vector3.new(-0.0776, 0.2843, 0.0022) },
			{ on = "Head", name = "Needle", mesh = "PilotLoom.Head_Needle", color = "#A4AAAE", at = Vector3.new(0.1832, 1.2082, -0.0365) },
			{ on = "Head", name = "Thread", mesh = "PilotLoom.Head_Thread", color = "#D6CBB0", at = Vector3.new(-0.2265, 1.2607, -0.3379) },
		},
	},
	Jinx = {
		suit = "#6A4E8B", legs = "#5D476F", skin = "#98613E", hands = "#98613E", feet = "#3B3029",
		pieces = {
			{ on = "UpperTorso", name = "Collar", mesh = "PilotShared.UpperTorso_Collar", color = "#4A3761", at = Vector3.new(0.0, 0.0894, 0.0041) },
			{ on = "UpperTorso", name = "Dark", mesh = "PilotJinx.UpperTorso_Dark", color = "#1F2024", at = Vector3.new(0.0, 0.0601, -0.0131) },
			{ on = "UpperTorso", name = "Plate", mesh = "PilotShared.UpperTorso_Plate", color = "#D6CBB0", at = Vector3.new(0.0, 0.1, -0.0153) },
			{ on = "UpperTorso", name = "Steel", mesh = "PilotShared.UpperTorso_Steel", color = "#7E8489", at = Vector3.new(0.0001, 0.095, 0.0073) },
			{ on = "LeftLowerArm", name = "Tag", mesh = "PilotShared.LeftLowerArm_Tag", color = "#3E434A", at = Vector3.new(-0.113, -0.1835, -0.0037) },
			{ on = "RightLowerArm", name = "Cuff", mesh = "PilotShared.RightLowerArm_Cuff", color = "#4A3761", at = Vector3.new(0.0745, -0.196, -0.0052) },
			{ on = "LeftLowerLeg", name = "Boot", mesh = "PilotShared.LeftLowerLeg_Boot", color = "#66533F", at = Vector3.new(-0.0535, -0.0315, -0.017) },
			{ on = "RightLowerLeg", name = "Boot", mesh = "PilotShared.RightLowerLeg_Boot", color = "#66533F", at = Vector3.new(0.0535, -0.0084, -0.0143) },
			{ on = "LeftFoot", name = "Boot", mesh = "PilotShared.LeftFoot_Boot", color = "#6B5F50", at = Vector3.new(-0.0522, 0.0225, -0.0327) },
			{ on = "RightFoot", name = "Boot", mesh = "PilotShared.RightFoot_Boot", color = "#6B5F50", at = Vector3.new(0.0522, 0.0225, -0.0327) },
			{ on = "Head", name = "Helmet", mesh = "PilotJinx.Head_Helmet", color = "#565365", at = Vector3.new(0.0, 0.3677, -0.0148) },
			{ on = "Head", name = "Horns", mesh = "PilotJinx.Head_Horns", color = "#92989C", at = Vector3.new(-0.036, 0.9654, -0.02) },
			{ on = "Head", name = "Staples", mesh = "PilotJinx.Head_Staples", color = "#D8CBAE", at = Vector3.new(-0.0475, 0.568, 0.0135) },
			{ on = "Head", name = "Strap", mesh = "PilotJinx.Head_Strap", color = "#3B3029", at = Vector3.new(0.0186, -0.3021, -0.2938) },
		},
	},
	Arc = {
		suit = "#7C8184", legs = "#696A6A", skin = "#74462E", hands = "#4A3D33", feet = "#3B3029",
		pieces = {
			{ on = "UpperTorso", name = "Collar", mesh = "PilotShared.UpperTorso_Collar", color = "#575A5C", at = Vector3.new(0.0, 0.0894, 0.0041) },
			{ on = "UpperTorso", name = "Dark", mesh = "PilotArc.UpperTorso_Dark", color = "#1F2024", at = Vector3.new(0.0, 0.0601, -0.0131) },
			{ on = "UpperTorso", name = "Plate", mesh = "PilotShared.UpperTorso_Plate", color = "#D6CBB0", at = Vector3.new(0.0, 0.1, -0.0153) },
			{ on = "UpperTorso", name = "Steel", mesh = "PilotShared.UpperTorso_Steel", color = "#7E8489", at = Vector3.new(0.0001, 0.095, 0.0073) },
			{ on = "LeftLowerArm", name = "Tag", mesh = "PilotShared.LeftLowerArm_Tag", color = "#3E434A", at = Vector3.new(-0.113, -0.1835, -0.0037) },
			{ on = "RightLowerArm", name = "Cuff", mesh = "PilotShared.RightLowerArm_Cuff", color = "#575A5C", at = Vector3.new(0.0745, -0.196, -0.0052) },
			{ on = "LeftLowerLeg", name = "Boot", mesh = "PilotShared.LeftLowerLeg_Boot", color = "#66533F", at = Vector3.new(-0.0535, -0.0315, -0.017) },
			{ on = "RightLowerLeg", name = "Boot", mesh = "PilotShared.RightLowerLeg_Boot", color = "#66533F", at = Vector3.new(0.0535, -0.0084, -0.0143) },
			{ on = "LeftFoot", name = "Boot", mesh = "PilotShared.LeftFoot_Boot", color = "#6B5F50", at = Vector3.new(-0.0522, 0.0225, -0.0327) },
			{ on = "RightFoot", name = "Boot", mesh = "PilotShared.RightFoot_Boot", color = "#6B5F50", at = Vector3.new(0.0522, 0.0225, -0.0327) },
			{ on = "Head", name = "Mask", mesh = "PilotArc.Head_Mask", color = "#6A6E77", at = Vector3.new(0.0, 0.244, -0.4835) },
			{ on = "Head", name = "Frame", mesh = "PilotArc.Head_Frame", color = "#B65A22", at = Vector3.new(0.0, 0.151, -0.1045) },
			{ on = "Head", name = "Window", mesh = "PilotArc.Head_Window", color = "#5CC6DE", at = Vector3.new(0.0, 0.114, -0.924) },
			{ on = "Head", name = "Straps", mesh = "PilotArc.Head_Straps", color = "#75563A", at = Vector3.new(0.0, 0.279, 0.062) },
		},
	},
}
local IDS = {
	["PilotArc.Head_Frame"] = 77972863309719,
	["PilotArc.Head_Mask"] = 109762533392533,
	["PilotArc.Head_Straps"] = 128715826649405,
	["PilotArc.Head_Window"] = 91608642510691,
	["PilotArc.UpperTorso_Dark"] = 91330247482630,
	["PilotEcho.Head_Hair"] = 119573990840980,
	["PilotEcho.Head_Headset"] = 82163610182048,
	["PilotEcho.Head_Plates"] = 71817748049628,
	["PilotEcho.Head_Steel"] = 140547691765126,
	["PilotEcho.UpperTorso_Dark"] = 133221190801981,
	["PilotFrost.Head_Badge"] = 139641110881182,
	["PilotFrost.Head_Fur"] = 108477266589529,
	["PilotFrost.Head_Ice"] = 108805615842510,
	["PilotFrost.Head_Shell"] = 121311127276827,
	["PilotFrost.UpperTorso_Dark"] = 125265272902479,
	["PilotJinx.Head_Helmet"] = 72321426099277,
	["PilotJinx.Head_Horns"] = 75234074217152,
	["PilotJinx.Head_Staples"] = 107406040014152,
	["PilotJinx.Head_Strap"] = 89024495922622,
	["PilotJinx.UpperTorso_Dark"] = 130913724248863,
	["PilotLoom.Head_Band"] = 70507814325205,
	["PilotLoom.Head_Needle"] = 81477888453778,
	["PilotLoom.Head_Thread"] = 75960999531905,
	["PilotLoom.Head_Wrap"] = 104719275882055,
	["PilotLoom.UpperTorso_Dark"] = 113099698192734,
	["PilotRelay.Head_Cap"] = 77115204246862,
	["PilotRelay.Head_Goggles"] = 132882898336992,
	["PilotRelay.Head_Lenses"] = 111846857128999,
	["PilotRelay.Head_Rings"] = 106829979862944,
	["PilotRelay.UpperTorso_Dark"] = 83111464560132,
	["PilotShared.LeftFoot_Boot"] = 107851944074931,
	["PilotShared.LeftLowerArm_Tag"] = 84379781803594,
	["PilotShared.LeftLowerLeg_Boot"] = 93859742432185,
	["PilotShared.RightFoot_Boot"] = 139167788910729,
	["PilotShared.RightLowerArm_Cuff"] = 98162268913796,
	["PilotShared.RightLowerLeg_Boot"] = 89439275189487,
	["PilotShared.UpperTorso_Collar"] = 102337696566906,
	["PilotShared.UpperTorso_Plate"] = 118196238772046,
	["PilotShared.UpperTorso_Steel"] = 117350609304863,
	["PilotSilt.Head_Cloth"] = 91631039406722,
	["PilotSilt.Head_Glass"] = 91980253696765,
	["PilotSilt.Head_Hat"] = 126473450954638,
	["PilotSilt.Head_Lamp"] = 115607462884090,
	["PilotSilt.UpperTorso_Dark"] = 119773885054823,
	["PilotSwitch.Head_Base"] = 95816868761655,
	["PilotSwitch.Head_Blades"] = 93264059739341,
	["PilotSwitch.Head_Grip"] = 137005422100102,
	["PilotSwitch.Head_Helmet"] = 112744253046114,
	["PilotSwitch.UpperTorso_Dark"] = 140219693910983,
}

-- What gets which color. The head has the skin color.
local BODY = {
	suit = { "UpperTorso", "LowerTorso", "LeftUpperArm", "RightUpperArm", "LeftLowerArm", "RightLowerArm" },
	legs = { "LeftUpperLeg", "RightUpperLeg", "LeftLowerLeg", "RightLowerLeg" },
	hands = { "LeftHand", "RightHand" },
	feet = { "LeftFoot", "RightFoot" },
	skin = { "Head" },
}

local meshes: { [string]: MeshPart } = {}
local function meshOf(key: string): MeshPart
	if not meshes[key] then
		local id = assert(IDS[key], `no ID for {key}`)
		local options = { CollisionFidelity = Enum.CollisionFidelity.Box }
		meshes[key] = AssetService:CreateMeshPartAsync(Content.fromAssetId(id), options)
	end
	return meshes[key]:Clone()
end

local function dress(look: Model, plan)
	for color, names in BODY do
		for _, name in names do
			(look:FindFirstChild(name) :: BasePart).Color = Color3.fromHex(plan[color])
		end
	end
	local colors = look:FindFirstChildOfClass("BodyColors")
	if colors then
		colors.HeadColor3 = Color3.fromHex(plan.skin)
		colors.TorsoColor3 = Color3.fromHex(plan.suit)
		colors.LeftArmColor3, colors.RightArmColor3 = colors.TorsoColor3, colors.TorsoColor3
		colors.LeftLegColor3, colors.RightLegColor3 = Color3.fromHex(plan.legs), Color3.fromHex(plan.legs)
	end
	local folder = Instance.new("Folder")
	folder.Name = "Workwear"
	for _, piece in plan.pieces do
		local body = look:FindFirstChild(piece.on) :: BasePart
		local part = meshOf(piece.mesh)
		part.Name = piece.name
		part.Color = Color3.fromHex(piece.color)
		part.Material = Enum.Material.SmoothPlastic
		part.Massless, part.Anchored = true, false
		part.CanCollide, part.CanTouch, part.CanQuery = false, false, false
		part.CFrame = body.CFrame * CFrame.new(piece.at)
		local weld = Instance.new("Weld")
		weld.Name = "Pin"
		weld.Part0, weld.Part1 = body, part
		weld.C0 = CFrame.new(piece.at)
		weld.Parent = folder
		part.Parent = folder
	end
	local old = look:FindFirstChild("Workwear")
	if old then
		old:Destroy()
	end
	folder.Parent = look
end

local folder = assert(ServerStorage:FindFirstChild("PilotLooks"), "no PilotLooks in ServerStorage")
local done = 0
for name, plan in LOOKS do
	local look = folder:FindFirstChild(name)
	if not look then
		print(`PILOT WRONG: no look {name}`)
		continue
	end
	local ok, problem = pcall(dress, look, plan)
	if ok then
		done += 1
	else
		print(`PILOT WRONG: {name}: {problem}`)
	end
end
print(`PILOT done: {done} of 8 looks, {#folder:GetDescendants()} descendants`)
