"""Bộ tính dự toán chi phí tư vấn. Mọi số tiền: đồng. Tỷ lệ: số thập phân (0.05 = 5%)."""
import json, math, re
from datetime import date
from pathlib import Path

GOC = Path(__file__).resolve().parent.parent
DM = json.loads((GOC / "data/dinh-muc.json").read_text(encoding="utf8"))
LUONG = {1: 70e6, 2: 55e6, 3: 40e6, 4: 30e6}            # TT 7/2026/TT-BNV, Điều 3 (mức tối đa)
QUY_DOI = {"tháng": 1, "tuần": 12 / 52, "ngày": 1 / 26, "giờ": 1 / 208}
QUY_DINH = {
    "TT36": "Phụ lục VI Thông tư 36/2026/TT-BXD",
    "TT16": "Điều 7 và Phụ lục Thông tư 16/2026/TT-BXD",
    "TT17": "Phụ lục số 2 Thông tư 17/2025/TT-BXD",
    "VAN_DUNG": "Vận dụng Phụ lục VI Thông tư 36/2026/TT-BXD",
    "TT36BTC": "Thông tư 36/2026/TT-BTC",
}
CO_SO = {
    "tinh": dict(p=2980, s=9750, g=339660, tep="quy-hoach-tinh.tsv", pl="Phụ lục VII, VIII"),
    "vung": dict(p=16890, s=55220, g=1925000, tep="quy-hoach-vung.tsv", pl="Phụ lục V, VI"),
}
TKKT = {"dan_dung": "2.7", "cong_nghiep": "2.9", "giao_thong": "2.11",
        "nong_nghiep_moi_truong": "2.13", "ha_tang_ky_thuat": "2.15"}


DO_THI = re.compile(r"(chương trình|kế hoạch|trình độ) phát triển đô thị|công nhận loại đô thị|phân loại đô thị", re.I)


TEN_HANG = {"giao_thong": "giao thông", "dan_dung": "dân dụng", "cong_nghiep": "công nghiệp", "nong_nghiep_moi_truong": "nông nghiệp và môi trường",
            "ha_tang_ky_thuat": "hạ tầng kỹ thuật", "lap_quy_hoach": "lập quy hoạch", "lap_nhiem_vu": "lập nhiệm vụ", "chung": "áp dụng chung"}


def ten_hang(h):
    return TEN_HANG.get(h, h.replace("_", " ") if h.islower() else "cấp " + h if set(h) <= set("IV") else h)


class LoiDuToan(ValueError):
    """Dữ liệu vào sai hoặc nằm ngoài phạm vi định mức."""


def lam_tron(x):
    return math.floor(x + 0.5)


def tien(x):
    return f"{lam_tron(x):,}".replace(",", ".")


def doc_so(n):
    """Đọc số tiền bằng chữ: 764385000 -> 'Bảy trăm sáu mươi tư triệu ...'"""
    C = "không một hai ba bốn năm sáu bảy tám chín".split()
    def ba(x, day_du):
        t, c, d = x // 100, x // 10 % 10, x % 10; r = []
        if t or day_du: r += [C[t], "trăm"]
        if c > 1: r += [C[c], "mươi"]
        elif c == 1: r += ["mười"]
        elif d and r: r += ["lẻ"]
        if d: r.append("mốt" if d == 1 and c > 1 else "lăm" if d == 5 and c else "tư" if d == 4 and c > 1 else C[d])
        return r
    def doc(n, day_du=False):
        r = []
        for bac, ten in ((10**9, "tỷ"), (10**6, "triệu"), (10**3, "nghìn"), (1, "")):
            x, n = divmod(n, bac)
            if x: r += (doc(x) if x > 999 else ba(x, day_du or bool(r))) + ([ten] if ten else [])
        return r
    s = " ".join(doc(lam_tron(n)) or ["không"])
    return s[0].upper() + s[1:] + " đồng"


def so(o, khoa, bat_buoc=True, mac_dinh=None):
    v = o.get(khoa, mac_dinh)
    if v is None:
        if bat_buoc:
            raise LoiDuToan(f"Thiếu '{khoa}' ở hạng mục: {o.get('ten', o)}")
        return None
    if isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v) or v < 0:
        raise LoiDuToan(f"'{khoa}' phải là số không âm, đang là {v!r} ({o.get('ten', '')})")
    return v


def tra_dinh_muc(ma, hang, quy_mo):
    """Trả (định mức, cận dưới, cận trên, ĐM cận dưới, ĐM cận trên); nội suy tuyến tính."""
    if ma not in DM:
        raise LoiDuToan(f"Không có bảng định mức '{ma}'. Có: {', '.join(DM)}")
    b = DM[ma]
    if hang not in b["hang"]:
        raise LoiDuToan(f"Bảng {ma} không có hàng/cột '{hang}'. Có: {', '.join(b['hang'])}")
    if quy_mo <= 0:
        raise LoiDuToan(f"Bảng {ma}: quy mô tính phải lớn hơn 0")
    q, d = b["quy_mo"], b["hang"][hang]
    if quy_mo > q[-1] and not b["mo_tren"]:
        raise LoiDuToan(f"Quy mô {quy_mo:g} {b['don_vi_quy_mo']} vượt cận trên {q[-1]:g} của bảng {ma}: phải lập dự toán theo chuyên gia")
    if quy_mo < q[0] and not b["mo_duoi"]:
        raise LoiDuToan(f"Quy mô {quy_mo:g} {b['don_vi_quy_mo']} nhỏ hơn cận dưới {q[0]:g} của bảng {ma} (bảng không ghi '≤'): cần xem xét, lập dự toán theo chuyên gia")
    if quy_mo <= q[0]:
        i = j = 0
    elif quy_mo >= q[-1]:
        i = j = len(q) - 1
    else:
        j = next(k for k, x in enumerate(q) if x >= quy_mo)
        i = j if q[j] == quy_mo else j - 1
    if d[i] is None or d[j] is None:
        raise LoiDuToan(f"Bảng {ma}, '{hang}': không có định mức ở quy mô {quy_mo:g} (ô '-'): phải lập dự toán theo chuyên gia")
    nt = d[i] if i == j else d[i] - (d[i] - d[j]) / (q[j] - q[i]) * (quy_mo - q[i])
    return nt, q[i], q[j], d[i], d[j]


def he_so_mat_do(m):
    """Hệ số K theo mật độ dân số (người/km2), ghi chú a Bảng số 1 TT 17/2025."""
    for nguong, k in ((8000, 2.0), (6000, 1.85), (4000, 1.72), (3000, 1.6), (2000, 1.45), (1500, 1.3), (1000, 1.15)):
        if m >= nguong:
            return k
    if m > 500: return 1.08
    if m == 500: return 1.0
    if m >= 400: return 0.9
    if m >= 200: return 0.65
    return 0.25


def _he_so(o):
    ds = o.get("he_so", [])
    for h in ds:
        if not str(h.get("ly_do", "")).strip():
            raise LoiDuToan(f"Hệ số k={h.get('k')} của '{o['ten']}' thiếu 'ly_do' (điều khoản áp dụng)")
        so(h, "k")
    return ds


def tinh_dinh_muc(o, cb):
    ma = str(o["bang"]); b = DM.get(ma)
    if b is None: tra_dinh_muc(ma, "", 1)
    hang = o.get("hang") or ("chung" if "chung" in b["hang"] else None)
    xd, tb = so(o, "gia_tri_xd", False, 0), so(o, "gia_tri_tb", False, 0)
    cs = b["co_so"]
    if cs == "xd_tb":
        if "gia_tri_xd" not in o: so(o, "gia_tri_xd")
        co_so = xd + tb
    elif cs == "xd": co_so = so(o, "gia_tri_xd")
    elif cs == "tb": co_so = so(o, "gia_tri_tb")
    else: co_so = so(o, cs)
    quy_mo = co_so / b["chia"]
    he_so = list(_he_so(o))
    if ma == "QH1":
        md = so(o, "mat_do")
        he_so.insert(0, {"k": he_so_mat_do(md), "ly_do": f"Mật độ dân số {md:g} người/km2 (ghi chú a Bảng số 1 TT 17/2025)"})
    nt, a, c, na, nc = tra_dinh_muc(ma, hang, quy_mo)
    k = math.prod(h["k"] for h in he_so)
    ty_le = so(o, "ty_le", False, 1)
    if ty_le != 1 and not o.get("ly_do_ty_le"):
        raise LoiDuToan(f"'{o['ten']}': ty_le={ty_le} cần 'ly_do_ty_le'")
    tho = (co_so * nt / 100 if b["kieu"] == "ty_le" else nt * 1e6) * k * ty_le
    truoc = max(lam_tron(tho), b["toi_thieu"])
    if truoc > lam_tron(tho):
        cb.append(f"{o['ten']}: áp dụng mức tối thiểu {tien(b['toi_thieu'])} đồng.")
    if ma == "2.4":
        cb.append(f"{o['ten']}: Bảng 2.4 chỉ dùng cho dự án có tổng mức đầu tư không quá 40 tỷ đồng (không gồm bồi thường, GPMB, tiền sử dụng đất); cần xác nhận.")
    if ma in TKKT.values() and ty_le == 1:
        cb.append(f"{o['ten']}: đây mới là chi phí TKKT; bước TKBVTC tính thêm {'60' if ma == '2.9' else '55'}% nếu thuộc phạm vi.")
    vb = "TT 38/2026/TT-BXD" if b["van_ban"] == "TT38" else "TT 17/2025/TT-BXD"
    return dict(o, bang=ma, hang=hang, xd=xd, tb=tb, co_so=co_so, quy_mo_tinh=quy_mo, nt=nt, can=(a, c, na, nc), he_so=he_so,
                k=k, ty_le=ty_le, truoc_thue=truoc, can_cu=f"Bảng {ma.replace('QH', 'số ')} {vb}", ten_bang=b["ten"])


def ty_le_quan_ly(ccg):
    return 0.55 if ccg < 1e9 else 0.50 if ccg < 5e9 else 0.45    # Bảng 6.1 TT 36/2026/TT-BXD


def mo_rong_quy_hoach(o, cb):
    """Sinh danh sách chuyên gia trực tiếp lập quy hoạch tỉnh/vùng theo TT 36/2026/TT-BTC."""
    p = o["quy_hoach"]; c = CO_SO.get(p.get("cap"))
    if not c: raise LoiDuToan("quy_hoach.cap phải là 'tinh' hoặc 'vung'")
    v = {x: so(p, x) for x in ("dan_so_nghin", "dien_tich_km2", "grdp_ty", "k1")}
    if min(v["dan_so_nghin"], v["dien_tich_km2"], v["grdp_ty"]) <= 1: raise LoiDuToan("Dân số/diện tích/GRDP không hợp lệ")
    hop_le = {"tinh": (1.5, 1.2, 1.05, 1.0), "vung": (1.5, 1.0)}[p["cap"]]
    if v["k1"] not in hop_le: raise LoiDuToan(f"k1 phải thuộc {hop_le}")
    if v["dan_so_nghin"] > 50000: raise LoiDuToan("dan_so_nghin tính theo NGHÌN người")
    k = (math.log(v["dan_so_nghin"]) / math.log(c["p"]) * math.log(v["dien_tich_km2"]) / math.log(c["s"])
         * math.log(v["grdp_ty"]) / math.log(c["g"]) * v["k1"])
    tptw = bool(p.get("thanh_pho_truc_thuoc_tw")); them, bo = set(p.get("them", [])), set(p.get("bo", []))
    ds, ids, neu_co = [], set(), []
    for d in (GOC / "data" / c["tep"]).read_text(encoding="utf8").splitlines():
        r = d.split("|"); co = r[4].split(",") if len(r) > 4 else []; ids.add(r[0])
        if "chi_tinh" in co and tptw or "chi_tptw" in co and not tptw or r[0] in bo: continue
        if "neu_co" in co and r[0] not in them: neu_co.append(r[0]); continue
        ds.append(dict(ten=f"{r[0]}. {r[1]}", muc=int(r[2]), so_nguoi=1, thoi_gian=int(r[3]), don_vi="ngày"))
    if (them | bo) - ids: raise LoiDuToan(f"Mã công việc không có trong định mức: {sorted((them | bo) - ids)}")
    if neu_co: cb.append(f"{o['ten']}: chưa tính các nội dung 'nếu có' {', '.join(neu_co)}; bổ sung bằng quy_hoach.them nếu thuộc đề cương.")
    cb.append(f"{o['ten']}: ngày công là định mức TỐI ĐA; không gồm điều tra cơ bản, khảo sát kỹ thuật, mô hình toán (Điều 11, 12 TT 36/2026/TT-BTC).")
    return ds, k, dict(c, **v)


def mo_rong_ngay_cong(o):
    """Bảng ngày công theo đề cương: cộng ngày của từng việc thành các dòng (nhóm việc x chức danh)."""
    b = o["ngay_cong"]; ns = b.get("nhan_su") or []; ds = []
    ma = [x.get("ma") for x in ns]
    if not ns or None in ma or len(set(ma)) != len(ma): raise LoiDuToan(f"'{o['ten']}': ngay_cong.nhan_su phải có 'ma' riêng cho từng chức danh")
    for i, nh in enumerate(b.get("nhom") or []):
        sn = nh.get("so_nguoi", {})
        for v in nh.get("viec", []):
            la = (set(v.get("ngay", {})) | set(sn)) - set(ma)
            if la: raise LoiDuToan(f"'{v.get('ten')}': mã chức danh không có trong nhan_su: {sorted(la)}")
            for m in v.get("ngay", {}): so(v["ngay"], m)
        for x in ns:
            t = sum(v.get("ngay", {}).get(x["ma"], 0) for v in nh.get("viec", []))
            if t: ds.append(dict(x, noi_dung=nh["ten"], so_nguoi=sn.get(x["ma"], x.get("so_nguoi", 1)), thoi_gian=t, don_vi="ngày", _nc=(i, x["ma"])))
    return ds


def tinh_chuyen_gia(o, cb, giai_doan):
    qd = o.get("quy_dinh", "TT36")
    if qd not in QUY_DINH: raise LoiDuToan(f"quy_dinh phải thuộc {list(QUY_DINH)}")
    if qd != "TT36BTC" and not o.get("ly_do_chuyen_gia"):
        raise LoiDuToan(f"'{o['ten']}': cần 'ly_do_chuyen_gia' (chưa có định mức / định mức chưa phù hợp / vượt quy mô bảng / pháp luật yêu cầu lập dự toán)")
    kqh, qh = 1, None
    if qd == "TT36BTC":
        if "quy_hoach" not in o: raise LoiDuToan(f"'{o['ten']}': quy_dinh TT36BTC cần khối 'quy_hoach'")
        nguon, kqh, qh = mo_rong_quy_hoach(o, cb)
    elif o.get("ngay_cong"):
        if o.get("chuyen_gia"): raise LoiDuToan(f"'{o['ten']}': chỉ dùng một trong hai: 'chuyen_gia' hoặc 'ngay_cong'")
        nguon = mo_rong_ngay_cong(o)
    else: nguon = o.get("chuyen_gia") or []
    if DO_THI.search(o["ten"]) and qd != "TT16":
        cb.append(f"{o['ten']}: chi phí chương trình/kế hoạch phát triển đô thị, đề án công nhận loại đô thị, báo cáo trình độ phát triển đô thị phải theo Thông tư 16/2026/TT-BXD; đặt quy_dinh = 'TT16'.")
    if not nguon: raise LoiDuToan(f"'{o['ten']}': chưa có danh sách chuyên gia")
    cg, toi_da = [], 0
    for x in nguon:
        m = x.get("muc")
        if m not in LUONG: raise LoiDuToan(f"Chuyên gia '{x.get('ten')}': muc phải là 1-4")
        dv = x.get("don_vi", "tháng")
        if dv not in QUY_DOI: raise LoiDuToan(f"don_vi phải thuộc {list(QUY_DOI)}")
        tran = LUONG[m] * (1.5 if o.get("luong_cao_duoc_duyet") else 1)
        dgc = so(x, "don_gia_cong", False)
        lt = dgc / QUY_DOI[dv] if dgc is not None else so(x, "luong_thang", False, LUONG[m])
        if dgc is not None and dgc <= lam_tron(tran * QUY_DOI[dv]): lt = min(lt, tran)
        if lt > tran: raise LoiDuToan(f"'{x.get('ten')}': lương {tien(lt)} vượt trần {tien(tran)} đồng/tháng của mức {m} (TT 7/2026/TT-BNV)")
        toi_da += lt == LUONG[m]
        n, tg = so(x, "so_nguoi", False, 1), so(x, "thoi_gian")
        cg.append(dict(x, muc=m, don_vi=dv, luong_thang=lt, so_nguoi=n, thoi_gian=tg, cong=n * tg * kqh,
                       don_gia=(dg := dgc if dgc is not None else lam_tron(lt * QUY_DOI[dv])), tien=lam_tron(n * tg * kqh * dg)))
    if toi_da: cb.append(f"{o['ten']}: {toi_da}/{len(cg)} dòng dùng mức lương TỐI ĐA của TT 7/2026/TT-BNV; cần chứng minh bằng năng lực nhân sự.")
    if o.get("luong_cao_duoc_duyet"): cb.append(f"{o['ten']}: lương đến 1,5 lần phải được người có thẩm quyền quyết định (điểm đ khoản 1 Điều 3 TT 7/2026/TT-BNV).")
    ccg = sum(x["tien"] for x in cg)
    if qd == "TT36BTC":
        tlql, tltl = 0, 0
        cb.append(f"{o['ten']}: TT 36/2026/TT-BTC không quy định tỷ lệ chi phí quản lý và thu nhập chịu thuế tính trước; các khoản gián tiếp phải kê ở 'chi_phi_khac'.")
    else:
        tlql, tltl = so(o, "ty_le_quan_ly", False), 0.06
        chuan = ty_le_quan_ly(ccg)
        if tlql is None: tlql = chuan
        if qd in ("TT17", "TT16"):
            if not 0.45 <= tlql <= 0.55: raise LoiDuToan("TT 17/2025, TT 16/2026: chi phí quản lý từ 45% đến 55% chi phí chuyên gia")
        elif tlql > chuan: raise LoiDuToan(f"'{o['ten']}': tỷ lệ quản lý {tlql:.0%} vượt {chuan:.0%} theo Bảng 6.1")
        if qd == "VAN_DUNG": cb.append(f"{o['ten']}: các tỷ lệ chi phí quản lý, thu nhập chịu thuế là VẬN DỤNG quy định ngành xây dựng; cần chủ đầu tư/cơ quan duyệt dự toán chấp thuận và rà soát định mức chuyên ngành.")
    kh = []
    for x in o.get("chi_phi_khac", []):
        kh.append(dict(x, so_lan=so(x, "so_lan", False, 1), tien=lam_tron(so(x, "khoi_luong") * so(x, "so_lan", False, 1) * so(x, "don_gia"))))
        if qd != "TT36BTC" and re.search(r"bảo hiểm (xã hội|y tế|thất nghiệp|trách nhiệm)|thuê văn phòng|lương.*(quản lý|hành chính)", x["ten"], re.I):
            cb.append(f"{o['ten']}: khoản '{x['ten']}' có thể TÍNH TRÙNG với chi phí quản lý.")
        if not x.get("co_so"): cb.append(f"{o['ten']}: khoản '{x['ten']}' chưa nêu cơ sở đơn giá (báo giá, chế độ chi).")
    cql, ck = lam_tron(ccg * tlql), sum(x["tien"] for x in kh)
    tl = lam_tron((ccg + cql) * tltl)
    dp = so(o, "du_phong", False, 0)
    tran_dp = 0.05 if qd in ("TT36", "VAN_DUNG") and giai_doan == "du_toan" else 0.10
    if dp > tran_dp: raise LoiDuToan(f"'{o['ten']}': dự phòng {dp:.1%} vượt tối đa {tran_dp:.0%}")
    return dict(o, quy_dinh=qd, chuyen_gia=cg, chi_phi_khac=kh, kqh=kqh, qh=qh, ccg=ccg, tlql=tlql, tltl=tltl, cql=cql, ck=ck, tl=tl,
                du_phong=dp, truoc_thue=ccg + cql + ck + tl, can_cu=QUY_DINH[qd])


def mo_rong(ds):
    """Tách gói 'thiet_ke_hai_buoc' thành TKKT và TKBVTC."""
    for o in ds:
        if o.get("loai") != "thiet_ke_hai_buoc": yield o; continue
        lc = o.get("loai_cong_trinh")
        if lc not in TKKT: raise LoiDuToan(f"loai_cong_trinh phải thuộc {list(TKKT)}")
        g = {k: v for k, v in o.items() if k != "loai_cong_trinh"}
        g.update(loai="dinh_muc", bang=TKKT[lc], hang=o.get("cap"), _hai_buoc=True)
        t = 0.6 if lc == "cong_nghiep" else 0.55
        yield dict(g, ten=o["ten"] + " - bước thiết kế kỹ thuật")
        yield dict(g, ten=o["ten"] + " - bước thiết kế bản vẽ thi công", ty_le=t, ly_do_ty_le=f"TKBVTC bằng {t:.0%} định mức TKKT")


def tinh(d):
    cb, kq = [], []
    if "thue_gtgt" not in d: raise LoiDuToan("Thiếu 'thue_gtgt': phải xác nhận thuế suất tại thời điểm lập (ví dụ 0.1)")
    thue_chung = so(d, "thue_gtgt")
    if thue_chung > 0.1: raise LoiDuToan("thue_gtgt là số thập phân: 10% ghi 0.1")
    ngay = date.fromisoformat(d.get("ngay_lap") or date.today().isoformat())
    if ngay < date(2026, 7, 1): cb.append("Ngày lập trước 01/7/2026: bộ định mức này chưa có hiệu lực, phải dùng văn bản cũ.")
    gd = d.get("giai_doan", "du_toan")
    if gd not in ("du_toan", "tong_muc_dau_tu"): raise LoiDuToan("giai_doan: 'du_toan' hoặc 'tong_muc_dau_tu'")
    if not d.get("hang_muc"): raise LoiDuToan("Chưa có 'hang_muc'")
    hai_buoc = False
    for o in mo_rong(d["hang_muc"]):
        if not o.get("ten"): raise LoiDuToan("Có hạng mục thiếu 'ten'")
        l = o.get("loai")
        if l == "dinh_muc":
            r = tinh_dinh_muc(o, [] if o.get("_hai_buoc") else cb)
        elif l == "chuyen_gia": r = tinh_chuyen_gia(o, cb, gd)
        elif l == "khoan":
            if not o.get("can_cu"): raise LoiDuToan(f"'{o['ten']}': khoản nhập trực tiếp cần 'can_cu'")
            r = dict(o, truoc_thue=lam_tron(so(o, "khoi_luong", False, 1) * so(o, "don_gia")))
        else: raise LoiDuToan(f"loai không hợp lệ: {l!r}")
        r["loai"] = l
        r["thue"] = so(o, "thue_gtgt", False, thue_chung)
        r["tien_thue"] = lam_tron(r["truoc_thue"] * r["thue"])
        r["ty_le_dp"] = r.get("du_phong") if l == "chuyen_gia" else so(o, "du_phong", False, 0)
        if r["ty_le_dp"] > 0.1: raise LoiDuToan(f"'{o['ten']}': dự phòng vượt 10%")
        r["tien_dp"] = lam_tron((r["truoc_thue"] + r["tien_thue"]) * r["ty_le_dp"])
        r["tong"] = r["truoc_thue"] + r["tien_thue"] + r["tien_dp"]
        t = o.get("tran_truoc_thue")
        if t is not None and r["truoc_thue"] > t:
            raise LoiDuToan(f"'{o['ten']}': {tien(r['truoc_thue'])} vượt mức trần {tien(t)} đồng (trước thuế)")
        kq.append(r)
    if any(abs(r["thue"] - 0.08) < 1e-9 for r in kq) and ngay > date(2026, 12, 31):
        cb.append("Thuế GTGT 8%: chính sách giảm theo Nghị quyết 204/2025/QH15 chỉ đến hết 31/12/2026; phải có văn bản gia hạn mới được dùng.")
    cb.append("Thuế suất GTGT phải đối chiếu quy định tại thời điểm lập và thời điểm xuất hóa đơn.")
    S = lambda k: sum(r[k] for r in kq)
    out = dict(du_an=d.get("du_an", {}), ngay=ngay, giai_doan=gd, hang_muc=kq, canh_bao=cb,
               truoc_thue=S("truoc_thue"), tien_thue=S("tien_thue"), tien_dp=S("tien_dp"), tong=S("tong"), gia_chao=None)
    g = d.get("gia_chao")
    if g:
        gi = so(g, "ty_le_giam", False, 0)
        if gi >= 1: raise LoiDuToan("ty_le_giam là số thập phân nhỏ hơn 1")
        chao = [r for r in kq if not r.get("chu_dau_tu_chi")]      # khoản chủ đầu tư tự chi không thuộc giá chào
        if not chao: raise LoiDuToan("Không còn hạng mục nào thuộc giá chào")
        for r in chao:
            r["chao_truoc"] = lam_tron(r["truoc_thue"] * (1 - gi)); r["chao_thue"] = lam_tron(r["chao_truoc"] * r["thue"])
        tc = sum(r["chao_truoc"] + r["chao_thue"] for r in chao)
        tran = so(g, "gia_goi_thau", False) or sum(r["tong"] for r in chao)
        out["gia_chao"] = dict(ty_le_giam=gi, tong=tc, tran=tran, co_gia_goi_thau="gia_goi_thau" in g, chenh=tran - tc)
        if tc > tran: cb.append(f"GIÁ CHÀO {tien(tc)} VƯỢT giá gói thầu/dự toán {tien(tran)} đồng.")
        cb.append("Giá chào chưa gồm chi phí dự phòng; đối chiếu yêu cầu của hồ sơ mời thầu và loại hợp đồng.")
    return out
