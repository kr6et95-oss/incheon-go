"""Check the Jayu Park and Chinatown reference constraints in the shipped walking scene."""
from pathlib import Path
import json
import math
import struct
import sys

ROOT = Path(__file__).resolve().parent.parent


def scene_extras(path):
    with path.open("rb") as glb:
        magic, version, size, length, kind = struct.unpack("<4sIII4s", glb.read(20))
        assert (magic, version, kind) == (b"glTF", 2, b"JSON")
        assert size == path.stat().st_size
        doc = json.loads(glb.read(length))
    return doc["scenes"][doc.get("scene", 0)]["extras"]


def check(path):
    data = scene_extras(path)
    spots = data["spots"]
    for key in ("west-fork", "west-turn", "west-square", "west-ramp", "park-east",
                "garden-foot", "garden-top", "garden-path", "mac-base"):
        assert len(spots[key]) == 3 and all(map(math.isfinite, spots[key])), key

    # Compare the two site elevations. The monument pickup is inside the sunken court.
    delta = spots["p-start"][1] - spots["p-mac"][1]
    assert math.isclose(delta, 65 - 62, abs_tol=.02), delta
    assert abs(spots["p-mac"][1] - spots["mac-base"][1] - .06) < .02
    osm = json.loads((ROOT / "tools/data/jayu_park_osm.json").read_text("utf8"))
    stairs = next(w["p"] for w in osm["ways"] if w["id"] == 1541064694)
    for key, point in zip(("garden-foot", "garden-top"), stairs):
        assert math.dist(spots[key][::2], point) < .1, key
    climb = [spots[key][1] for key in ("garden-foot", "garden-top", "garden-path", "p-mac")]
    assert all(a < b for a, b in zip(climb, climb[1:])), climb
    assert spots["club-foot"][1] < spots["club-fork"][1] < spots["club-turn"][1] < spots["club-top"][1]

    flights = data["stairArt"]
    assert len(flights) == 4   # 선린문 바로 앞 넓은 계단은 그림 없는 화강석(2023-04-30 사진)
    assert all(group and all(len(r) == 7 and all(map(math.isfinite, r)) and r[4] > r[1]
                             for r in group) for group in flights)
    # The vertical art extends under the landings. Compare the tops of successive treads.
    steps = [r for group in flights for r in group]
    assert all(a[3] < b[0] and a[4] < b[4] for a, b in zip(steps, steps[1:]))
    # Look east from the shopping street. North is on the left.
    x, _, z = spots["emperor"]
    for shop, side in (("중국제과담", -1), ("연경", 1)):
        assert any(shop in item.get("t", "").replace(" ", "") and abs(item["at"][0]-x) < 16
                   and (item["at"][2]-z)*side > 0 for item in data["signs"]), shop
    print(f"Site delta {delta:.2f} m | Garden approach {climb} | Stair flights {list(map(len, flights))}")


if __name__ == "__main__":
    check(Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "assets/walk/chinatown-movers.glb")
