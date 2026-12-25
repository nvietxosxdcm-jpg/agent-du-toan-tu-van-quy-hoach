#!/usr/bin/env python3
"""Lập dự toán chi phí tư vấn.
  du_toan.py tinh vao.json --ra THU_MUC [--ten TEN_FILE]   tính, xuất Excel + Word
  du_toan.py tinh vao.json --chi-tinh                      chỉ in kết quả
  du_toan.py bang [MÃ]                                     liệt kê bảng định mức / hàng, cột
  du_toan.py tra MÃ HÀNG QUY_MÔ                            tra và nội suy nhanh
"""
import argparse, json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from tinh import DM, LoiDuToan, tinh, tien, tra_dinh_muc


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    s = p.add_subparsers(dest="lenh", required=True)
    a = s.add_parser("tinh"); a.add_argument("vao"); a.add_argument("--ra", default="."); a.add_argument("--ten", default="du-toan"); a.add_argument("--chi-tinh", action="store_true")
    a = s.add_parser("bang"); a.add_argument("ma", nargs="?")
    a = s.add_parser("tra"); a.add_argument("ma"); a.add_argument("hang"); a.add_argument("quy_mo", type=float)
    x = p.parse_args()
    try:
        if x.lenh == "bang":
            for m, b in DM.items():
                if x.ma in (None, m): print(f"{m:6} {b['ten']} | cơ sở: {b['co_so']} ({b['don_vi_quy_mo']}) | {', '.join(b['hang'])}")
        elif x.lenh == "tra":
            n, g, h, ng, nh = tra_dinh_muc(x.ma, x.hang, x.quy_mo); print(f"Nt = {n:.6g} (cận dưới {g:g}: {ng:g}; cận trên {h:g}: {nh:g})")
        else:
            kq = tinh(json.loads(Path(x.vao).read_text(encoding="utf-8-sig")))
            for i, o in enumerate(kq["hang_muc"], 1): print(f"{i}. {o['ten']}: trước thuế {tien(o['truoc_thue'])}; tổng {tien(o['tong'])} [{o['can_cu']}]")
            print(f"TỔNG: trước thuế {tien(kq['truoc_thue'])}; GTGT {tien(kq['tien_thue'])}; dự phòng {tien(kq['tien_dp'])}; TỔNG CỘNG {tien(kq['tong'])} đồng")
            if kq["gia_chao"]: g = kq["gia_chao"]; print(f"GIÁ CHÀO sau thuế: {tien(g['tong'])}; mức so sánh {tien(g['tran'])}; chênh {tien(g['chenh'])}")
            print("\nCẢNH BÁO:"); [print(" -", c) for c in kq["canh_bao"]]
            if not x.chi_tinh:
                import xuat_excel, xuat_word
                r = Path(x.ra); r.mkdir(parents=True, exist_ok=True)
                xuat_excel.xuat(kq, r / f"{x.ten}.xlsx"); xuat_word.xuat(kq, r / f"{x.ten}-thuyet-minh.docx")
                print(f"\nĐã xuất: {r / (x.ten + '.xlsx')} và {r / (x.ten + '-thuyet-minh.docx')}")
    except (LoiDuToan, OSError, json.JSONDecodeError) as e:
        sys.exit(f"LỖI: {e}")


if __name__ == "__main__": main()
