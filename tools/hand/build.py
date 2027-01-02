"""손으로 그린 구역을 모아 장면마다 한 파일로: python3 -B tools/hand/build.py paeru [out.glb]"""
import sys, os, importlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import handkit
ZONES = dict(baedari=["baedari_book", "baedari_e1", "baedari_e2", "baedari_x1", "baedari_x2", "baedari_s1", "baedari_s2", "baedari_s3", "baedari_s4", "baedari_n1"], dapdong=["dapdong_market1", "dapdong_market2", "dapdong_market3", "dapdong_market4", "dapdong_hill1", "dapdong_hill2", "dapdong_wh1", "dapdong_w39", "dapdong_w35", "dapdong_w35b", "dapdong_w16", "dapdong_w16s", "dapdong_w39w", "dapdong_noodle", "dapdong_w35w", "dapdong_sinporo", "dapdong_ae1", "dapdong_ae2"], wolmi=["wolmi_park", "wolmi_mus"], paeru=["paeru_jeondong", "paeru_jayuro", "paeru_china1", "paeru_china2", "paeru_china3", "paeru_china4", "paeru_china5", "paeru_china6", "paeru_china7", "paeru_china8", "paeru_china9", "paeru_china10", "paeru_china11", "paeru_jayu1", "paeru_jayu2", "paeru_jayu3", "paeru_jayu4", "paeru_jayu5", "paeru_jayu6", "paeru_jayu7", "paeru_jayu8", "paeru_jayu9", "paeru_jayu10", "paeru_jayu11", "paeru_st", "paeru_art1"])
def all_(s):
    """장면의 구역을 차례로 지어요(뒤 구역은 앞 구역의 높이에 맞춰요)"""
    handkit.MATES.clear()
    if s == "wolmi": handkit.GOV_ = []
    for m in ZONES[s]: z = importlib.import_module(m).build(); print(z.name, '덧댄 옹벽 토막', z.hem(), '이음매를 막은 토막', z.seam() + sum(z.seam(q) for q in handkit.MATES if q.Z.distance(z.Z) < .05)); handkit.MATES.append(z)
    return list(handkit.MATES)
if __name__ == "__main__":
    s = sys.argv[1]; out = sys.argv[2] if len(sys.argv) > 2 else os.path.join(handkit.TOOLS, "..", "assets", "walk", f"{s}-hand.glb")
    handkit.save(out, f"{s} hand", all_(s), os.path.join(handkit.HERE, f"rim_{s}.npz"))
    import shop_inside; shop_inside.main(out, False)                     # 가게 속을 간판·건물 자료의 업종에 맞게
