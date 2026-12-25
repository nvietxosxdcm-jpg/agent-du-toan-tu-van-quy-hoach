import sys, json, math
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import pytest
from tinh import *

def D(*hm, **k): return dict({"thue_gtgt": 0.1, "ngay_lap": "2027-01-05", "hang_muc": list(hm)}, **k)
def dm(**k): return dict({"loai": "dinh_muc", "ten": "x"}, **k)
def cg(**k): return dict({"loai": "chuyen_gia", "ten": "x", "ly_do_chuyen_gia": "chưa có định mức", "chuyen_gia": [{"ten": "A", "muc": 1, "thoi_gian": 2}]}, **k)

def test_noi_suy_bcnckt():
    r = tinh(D(dm(bang="2.3", hang="giao_thong", gia_tri_xd=120e9, gia_tri_tb=5e9)))
    assert r["truoc_thue"] == 453_125_000 and r["tong"] == 498_437_500
def test_diem_bang_va_hai_dau():
    assert tra_dinh_muc("2.3", "giao_thong", 200)[0] == 0.271
    assert tra_dinh_muc("2.3", "giao_thong", 1)[0] == 0.689
    assert tra_dinh_muc("2.3", "giao_thong", 99999)[0] == 0.063
@pytest.mark.parametrize("a", [("2.4", "dan_dung", 41), ("QH6", "lap_quy_hoach", 1001), ("CN1", "220kv", 4), ("2.11", "IV", 1500), ("2.7", "IV", 700)])
def test_ngoai_bang(a):
    with pytest.raises(LoiDuToan, match="chuyên gia"): tra_dinh_muc(*a)
def test_thiet_ke_hai_buoc():
    o = dict(loai="thiet_ke_hai_buoc", ten="TK", loai_cong_trinh="dan_dung", cap="II", gia_tri_xd=100e9)
    assert [x["truoc_thue"] for x in tinh(D(o))["hang_muc"]] == [1_770_000_000, 973_500_000]
    assert tinh(D(dict(o, loai_cong_trinh="cong_nghiep")))["hang_muc"][1]["truoc_thue"] == 876_000_000
def test_he_so_nhan_va_ly_do():
    o = dm(bang="2.3", hang="dan_dung", gia_tri_xd=50e9, he_so=[{"k": 1.15, "ly_do": "a"}, {"k": 1.1, "ly_do": "b"}])
    assert tinh(D(o))["truoc_thue"] == lam_tron(50e9 * .00751 * 1.15 * 1.1)
    with pytest.raises(LoiDuToan): tinh(D(dm(bang="2.3", hang="dan_dung", gia_tri_xd=5e10, he_so=[{"k": 1.1}])))
def test_toi_thieu():
    assert tinh(D(dm(bang="2.19", hang="giao_thong", gia_tri_xd=1e9)))["truoc_thue"] == 2_000_000
def test_quy_hoach_do_thi():
    r = tinh(D(dm(bang="QH1", hang="lap_quy_hoach", quy_mo=3000, mat_do=1200)))
    assert r["truoc_thue"] == lam_tron(2549e6 * 1.15)
    assert tinh(D(dm(bang="QH6", hang="lap_quy_hoach", quy_mo=15, ty_le=.65, ly_do_ty_le="TMB")))["truoc_thue"] == lam_tron(631e6 * .65)
@pytest.mark.parametrize("m,k", [(8000, 2), (999, 1.08), (500, 1), (499, .9), (399, .65), (199, .25)])
def test_mat_do(m, k): assert he_so_mat_do(m) == k
def test_chuyen_gia_tt36():
    r = tinh(D(cg(chi_phi_khac=[{"ten": "In", "khoi_luong": 1, "don_gia": 1e7, "co_so": "bg"}], du_phong=.05)))["hang_muc"][0]
    assert (r["ccg"], r["cql"], r["tl"], r["truoc_thue"]) == (140e6, 77e6, 13_020_000, 240_020_000)
    assert r["tong"] == lam_tron(264_022_000 * 1.05)
@pytest.mark.parametrize("c,t", [(999_999_999, .55), (1e9, .5), (4.99e9, .5), (5e9, .45)])
def test_bac_quan_ly(c, t): assert ty_le_quan_ly(c) == t
def test_don_vi_cong():
    x = [{"ten": "A", "muc": 2, "thoi_gian": 26, "don_vi": "ngày"}]
    assert tinh(D(cg(chuyen_gia=x)))["hang_muc"][0]["ccg"] == 26 * 2_115_385
@pytest.mark.parametrize("o", [
    cg(du_phong=.06), cg(ly_do_chuyen_gia=""), cg(ty_le_quan_ly=.6), cg(quy_dinh="TT17", ty_le_quan_ly=.4),
    cg(chuyen_gia=[{"ten": "A", "muc": 3, "thoi_gian": 1, "luong_thang": 41e6}]), cg(tran_truoc_thue=1), cg(chuyen_gia=[]),
    dm(bang="2.3", hang="giao_thong", gia_tri_xd=-1), dm(bang="2.3", hang="cau", gia_tri_xd=1e9), dm(bang="9.9"), dm(bang="2.3", hang="giao_thong", gia_tri_xd=0), {"loai": "la", "ten": "x"}])
def test_tu_choi(o):
    with pytest.raises(LoiDuToan): tinh(D(o))
def test_thieu_thue():
    with pytest.raises(LoiDuToan): tinh({"hang_muc": [cg()]})
def test_canh_bao():
    c = " ".join(tinh(D(cg(quy_dinh="VAN_DUNG", chi_phi_khac=[{"ten": "Bảo hiểm xã hội", "khoi_luong": 1, "don_gia": 1}]), thue_gtgt=.08))["canh_bao"])
    assert "VẬN DỤNG" in c and "TÍNH TRÙNG" in c and "31/12/2026" in c
def qh(**k): return dict(loai="chuyen_gia", ten="QH", quy_dinh="TT36BTC", quy_hoach=dict(dict(cap="tinh", dan_so_nghin=2980, dien_tich_km2=9750, grdp_ty=339660, k1=1.0), **k))
def test_tinh_co_so_he_so_bang_1():
    r = tinh(D(qh()))["hang_muc"][0]
    assert r["kqh"] == pytest.approx(1) and r["cql"] == 0
    ids = [x["ten"].split(". ")[0] for x in r["chuyen_gia"]]
    assert "7.a" in ids and "8.a" not in ids and "19" not in ids
    r = tinh(D(qh(thanh_pho_truc_thuoc_tw=True, k1=1.2, them=["19"])))["hang_muc"][0]
    ids = [x["ten"].split(". ")[0] for x in r["chuyen_gia"]]
    assert "7.a" not in ids and "8.a" in ids and "19" in ids and r["kqh"] == pytest.approx(1.2)
def test_gia_chao():
    r = tinh(D(cg(), gia_chao={"ty_le_giam": .05}))["gia_chao"]
    assert r["tong"] == lam_tron(lam_tron(230_020_000 * .95) * 1.1) and r["chenh"] > 0
    assert "VƯỢT" in " ".join(tinh(D(cg(), gia_chao={"gia_goi_thau": 1e8}))["canh_bao"])
def test_du_lieu_dinh_muc_hop_le():
    for m, b in DM.items():
        assert b["quy_mo"] == sorted(b["quy_mo"])
        for h, r in b["hang"].items():
            v = [x for x in r if x is not None]
            assert v == sorted(v, reverse=b["kieu"] == "ty_le"), (m, h)
import json
from pathlib import Path
from tinh import doc_so
def test_ngay_cong_theo_de_cuong():
    """Ví dụ số giả định, kết quả tính tay: Ccg = 32×2tr + 52×2×1,3tr + 42×0,9tr."""
    k = tinh(json.loads((Path(__file__).parent.parent / "examples/ke-hoach-phat-trien-do-thi.json").read_text(encoding="utf8")))
    r = k["hang_muc"][0]
    assert (r["ccg"], r["cql"], r["ck"], r["tl"], r["truoc_thue"], r["tong"]) == (237_000_000, 118_500_000, 35_700_000, 21_330_000, 412_530_000, 445_532_400)
    assert k["tong"] == 465_532_400 and k["gia_chao"]["tran"] == 445_532_400
@pytest.mark.parametrize("n,s", [(764385000, "Bảy trăm sáu mươi tư triệu ba trăm tám mươi lăm nghìn đồng"), (1005000021, "Một tỷ không trăm lẻ năm triệu không trăm hai mươi mốt đồng"), (15, "Mười lăm đồng"), (21004, "Hai mươi mốt nghìn không trăm lẻ bốn đồng"), (0, "Không đồng"), (2500000000000, "Hai nghìn năm trăm tỷ đồng")])
def test_doc_so(n, s): assert doc_so(n) == s
def test_do_thi_phai_dung_tt16(): assert "16/2026" in " ".join(tinh(D(cg(ten="Đề án công nhận loại đô thị")))["canh_bao"])
def nc(**x): return cg(chuyen_gia=None, ngay_cong={"nhan_su": [dict({"ma": "A", "ten": "A", "muc": 1}, **x)], "nhom": [{"ten": "N", "viec": [{"ten": "v", "ngay": {"A": 2}}]}]})
def test_ngay_cong_tran():
    assert tinh(D(nc(don_gia_cong=2_692_308)))["hang_muc"][0]["ccg"] == 2 * 2_692_308
    with pytest.raises(LoiDuToan): tinh(D(nc(don_gia_cong=2_692_400)))
    with pytest.raises(LoiDuToan): tinh(D(nc(ma="B")))
