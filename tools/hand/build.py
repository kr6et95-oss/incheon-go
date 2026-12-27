"""손으로 그린 구역을 모아 장면마다 한 파일로: python3 -B tools/hand/build.py paeru [out.glb]"""
import sys, os, importlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import handkit
ZONES = dict(paeru=["paeru_jeondong", "paeru_jayuro"])
if __name__ == "__main__":
    s = sys.argv[1]; out = sys.argv[2] if len(sys.argv) > 2 else os.path.join(handkit.TOOLS, "..", "assets", "walk", f"{s}-hand.glb")
    handkit.save(out, f"{s} hand", [importlib.import_module(m).build() for m in ZONES[s]], os.path.join(handkit.HERE, f"rim_{s}.npz"))
