"""차이나타운 장면을 도려내기 전 메시(CT_CUTDUMP=…/pre.npz)에서 울타리 가장자리 바닥 높이를 다시 재요: 장면을 통째로 다시 짓지 않고 울타리(chinatown_cut.keep)를 고쳐 볼 때 써요.
사용: python tools/paeru_edges.py <pre.npz> <cut.npz> [keep]   — keep 을 주면 pre.npz.keep.pkl 에 적힌 재료로 울타리부터 다시 계산해요"""
import os, pickle, sys
import numpy as np
import chinatown_cut as CUT_
HERE = os.path.dirname(os.path.abspath(__file__)); fn = os.path.join(HERE, "data", "chinatown_keep.json")
if len(sys.argv) > 3: ka, more = pickle.load(open(sys.argv[1] + ".keep.pkl", "rb")); CUT_.write(CUT_.whole(CUT_.keep(**ka), more), fn)
class M: pass
K = CUT_.read(fn); Z = np.load(sys.argv[1]); m = M(); m.p, m.c, m.i = Z["p"], Z["c"], Z["i"]
if len(sys.argv) > 3: K = CUT_.seal(m, K); CUT_.write(K, fn); K = CUT_.read(fn)
CUT_.cut(m, K, "walk")
np.savez(sys.argv[2], p=np.asarray(m.p, np.float32), i=np.asarray(m.i, np.int64)); print("keep", [round(g.area) for g in CUT_.polys(K)], "tris", len(np.asarray(m.i).ravel()) // 3)
