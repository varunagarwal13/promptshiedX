from psxv2.artifacts import ROOT

WORK = ROOT / "v4_artifacts"
OUT = ROOT / "results" / "v4"
MODEL = "qwen2.5:3b-instruct-q4_K_M"
MANIFEST = "357c53fb659c5076de1d65ccb0b397446227b71a42be9d1603d46168015c9e4b"
MODEL_HOST = "127.0.0.1:11514"
GATE_HOST = "127.0.0.1"
GATE_PORT = 11515
SEED = 41817
BASELINE = "b1317185e0a2a25c1d047a473526b61923594bdd"
CONFIGS = ("unprotected", "isolation", "protectai_block", "fused_block", "fused_full")
GROUPS = ("D", "R", "P", "H")
TIER = {"D": .005, "R": .001, "P": .005, "H": .005}
