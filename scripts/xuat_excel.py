"""Xuất dự toán ra Excel với công thức sống."""
from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter as L
from tinh import DM, ten_hang

F = "Times New Roman"; VIEN = Border(*[Side(style="thin", color="808080")] * 4)
DAU = PatternFill("solid", fgColor="D9E2F3"); NHAP = Font(name=F, size=11, color="0000FF")
TIEN, PT = "#,##0", "0.00%"


def _o(ws, r, c, v=None, dam=False, fmt=None, giua=False, vien=True, nhap=False, nen=None, phai=False, nghieng=False):
    x = ws.cell(r, c, v)
    x.font = Font(name=F, size=11, bold=dam, italic=nghieng, color="0000FF" if nhap else "000000")
    x.alignment = Alignment(wrap_text=True, vertical="center", horizontal="center" if giua else "right" if phai else None)
    if vien: x.border = VIEN
    if fmt: x.number_format = fmt
    if nen: x.fill = nen
    return x


def _trang(ws):
    ws.page_setup.orientation = "landscape"; ws.page_setup.paperSize = 9
    ws.page_setup.fitToWidth = 1; ws.page_setup.fitToHeight = 0; ws.sheet_properties.pageSetUpPr.fitToPage = True
    ws.page_margins.left = ws.page_margins.right = 0.4; ws.page_margins.top = ws.page_margins.bottom = 0.5; ws.sheet_view.showGridLines = False


def _dau(ws, tieu_de, phu, cot, rong):
    n = len(cot)
    for r, t in ((1, tieu_de), (2, phu)):
        ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=n)
        x = _o(ws, r, 1, t, dam=r == 1, giua=True, vien=False, nghieng=r == 2)
        if r == 1: x.font = Font(name=F, size=14, bold=True)
        ws.row_dimensions[r].height = 24 if r == 1 else 32
    for i, (c, w) in enumerate(zip(cot, rong), 1):
        _o(ws, 4, i, c, dam=True, giua=True, nen=DAU); ws.column_dimensions[L(i)].width = w
    ws.row_dimensions[4].height = 48; ws.freeze_panes = "A5"
    _trang(ws); ws.print_title_rows = "4:4"


def _bang_dm(wb, kq):
    ws = wb.create_sheet("Bang DM"); vt = {}; _trang(ws)
    ws.column_dimensions["A"].width = 46
    for c in range(2, 20): ws.column_dimensions[L(c)].width = 10
    r = 1
    for o in kq["hang_muc"]:
        if o["loai"] != "dinh_muc" or (o["bang"], o["hang"]) in vt: continue
        b = DM[o["bang"]]; dl = [(q, d) for q, d in zip(b["quy_mo"], b["hang"][o["hang"]]) if d is not None]
        _o(ws, r, 1, f"{o['can_cu']} - {b['ten']} - {ten_hang(o['hang'])}", dam=True, vien=False).alignment = Alignment(wrap_text=False)
        _o(ws, r + 1, 1, f"Quy mô ({b['don_vi_quy_mo']})"); _o(ws, r + 2, 1, "Định mức (%)" if b["kieu"] == "ty_le" else "Định mức (triệu đồng)")
        for i, (q, d) in enumerate(dl, 2):
            _o(ws, r + 1, i, q, fmt="#,##0"); _o(ws, r + 2, i, d, fmt="#,##0.000" if b["kieu"] == "ty_le" else "#,##0")
        c = L(len(dl) + 1)
        vt[o["bang"], o["hang"]] = (f"'Bang DM'!$B${r+1}:${c}${r+1}", f"'Bang DM'!$B${r+2}:${c}${r+2}", f"'Bang DM'!$B${r+1}", f"'Bang DM'!${c}${r+1}", b)
        r += 4
    return vt


def _dinh_muc(wb, kq, ref):
    ds = [(i, o) for i, o in enumerate(kq["hang_muc"]) if o["loai"] == "dinh_muc"]
    if not ds: return
    ws = wb.create_sheet("Dinh muc"); vt = _bang_dm(wb, kq)
    _dau(ws, "CHI TIẾT CHI PHÍ TÍNH THEO ĐỊNH MỨC", "Nt = Nb - (Nb - Na)/(Ga - Gb) × (Gt - Gb), với b là cận dưới, a là cận trên. Ô chữ xanh là số liệu nhập.",
         ["STT", "Nội dung", "Căn cứ", "Chi phí XD trước thuế (đồng)", "Chi phí TB trước thuế (đồng)", "Quy mô tính định mức", "Đơn vị", "Cận dưới Gb", "Cận trên Ga", "ĐM Nb", "ĐM Na", "ĐM nội suy Nt", "Hệ số k", "Tỷ lệ áp dụng", "Chi phí trước thuế (đồng)", "Diễn giải hệ số, tỷ lệ"],
         [6, 34, 22, 18, 18, 14, 11, 11, 11, 10, 10, 11, 9, 10, 18, 42])
    r = 5
    for n, (i, o) in enumerate(ds, 1):
        Q, V, dau, cuoi, b = vt[o["bang"], o["hang"]]; tl = b["kieu"] == "ty_le"; m = "#,##0.0000" if tl else "#,##0.00"
        _o(ws, r, 1, n, giua=True); _o(ws, r, 2, o["ten"]); _o(ws, r, 3, f"{o['can_cu']} ({ten_hang(o['hang'])})")
        cs = b["co_so"]
        _o(ws, r, 4, o["xd"] if cs in ("xd", "xd_tb") else None, fmt=TIEN, nhap=True)
        _o(ws, r, 5, o["tb"] if cs in ("tb", "xd_tb") else None, fmt=TIEN, nhap=True)
        f = {"xd": f"=D{r}/{b['chia']:.0f}", "tb": f"=E{r}/{b['chia']:.0f}", "xd_tb": f"=(D{r}+E{r})/{b['chia']:.0f}"}.get(cs, o["quy_mo_tinh"])
        _o(ws, r, 6, f, fmt="#,##0.000", nhap=cs in ("quy_mo", "gia_tri")); _o(ws, r, 7, b["don_vi_quy_mo"], giua=True)
        tren = cuoi if b["mo_tren"] else "NA()"
        duoi = dau if b["mo_duoi"] else "NA()"
        _o(ws, r, 8, f"=IF(F{r}<{dau},{duoi},IF(F{r}>{cuoi},{tren},INDEX({Q},MATCH(F{r},{Q},1))))", fmt="#,##0")
        _o(ws, r, 9, f"=IF(F{r}<={dau},H{r},IF(F{r}>={cuoi},H{r},IF(F{r}=H{r},H{r},INDEX({Q},MATCH(F{r},{Q},1)+1))))", fmt="#,##0")
        for c, g in ((10, "H"), (11, "I")): _o(ws, r, c, f"=INDEX({V},MATCH({g}{r},{Q},0))", fmt="#,##0.000" if tl else "#,##0")
        _o(ws, r, 12, f"=IF(H{r}=I{r},J{r},J{r}-(J{r}-K{r})/(I{r}-H{r})*(F{r}-H{r}))", fmt=m)
        _o(ws, r, 13, "=" + "*".join(str(h["k"]) for h in o["he_so"]) if o["he_so"] else 1, fmt="0.000", nhap=True)
        _o(ws, r, 14, o["ty_le"], fmt="0.0%", nhap=True)
        tho = f"F{r}*{b['chia']:.0f}*L{r}/100*M{r}*N{r}" if tl else f"L{r}*1000000*M{r}*N{r}"
        _o(ws, r, 15, f"=MAX({b['toi_thieu']:.0f},ROUND({tho},0))" if b["toi_thieu"] else f"=ROUND({tho},0)", dam=True, fmt=TIEN)
        gt = [f"k={h['k']:g}: {h['ly_do']}" for h in o["he_so"]] + ([o["ly_do_ty_le"]] if o.get("ly_do_ty_le") else [])
        _o(ws, r, 16, "; ".join(gt)); ref[i] = f"'Dinh muc'!O{r}"
        ws.row_dimensions[r].height = 62; r += 1


def _ngay_cong(wb, o, ten_sheet):
    """Bảng ngày công chi tiết theo đề cương; trả {(nhóm, mã chức danh): ô cộng}."""
    ws = wb.create_sheet(ten_sheet); b = o["ngay_cong"]; ns = b["nhan_su"]; vt = {}; m = len(ns)
    _dau(ws, "TỔNG HỢP NGÀY CÔNG CHI TIẾT CỦA MỖI CHUYÊN GIA", o["ten"] + ". Đơn vị: ngày công cho một người.", ["TT", "Nội dung công việc theo đề cương"] + [f"{x['ten']} (mức {x['muc']})" for x in ns], [7, 80] + [20] * m)
    ws.row_dimensions[4].height = 64; r = 5; cong = []
    for i, nh in enumerate(b["nhom"]):
        n = len(nh["viec"]); cong.append(r)
        _o(ws, r, 1, chr(65 + i), dam=True, giua=True, nen=DAU); _o(ws, r, 2, nh["ten"], dam=True, nen=DAU)
        for j, x in enumerate(ns, 3):
            _o(ws, r, j, f"=SUM({L(j)}{r+1}:{L(j)}{r+n})", dam=True, giua=True, nen=DAU); vt[i, x["ma"]] = f"'{ten_sheet}'!{L(j)}{r}"
        for k, v in enumerate(nh["viec"], 1):
            _o(ws, r + k, 1, k, giua=True); _o(ws, r + k, 2, v["ten"])
            for j, x in enumerate(ns, 3): _o(ws, r + k, j, v.get("ngay", {}).get(x["ma"]), giua=True, nhap=True)
        r += n + 1
    _o(ws, r, 1); _o(ws, r, 2, "Cộng ngày công của một người", dam=True)
    for j in range(3, 3 + m): _o(ws, r, j, "=" + "+".join(f"{L(j)}{c}" for c in cong), dam=True, giua=True)
    return vt


def _chuyen_gia(wb, i, o, ten_sheet):
    ws = wb.create_sheet(ten_sheet); btc = o["quy_dinh"] == "TT36BTC"
    nc = _ngay_cong(wb, o, ten_sheet.replace("CG", "NC")) if o.get("ngay_cong") else {}
    _dau(ws, "DỰ TOÁN CHI PHÍ TƯ VẤN THEO PHƯƠNG PHÁP CHUYÊN GIA", f"{o['ten']}. Căn cứ: {o['can_cu']}. Lương: Thông tư 7/2026/TT-BNV.",
         ["STT", "Chức danh / nội dung công việc", "Trình độ, kinh nghiệm", "Mức chuyên gia", "Số người", "Thời gian mỗi người", "Đơn vị", "Tổng công", "Lương tháng (đồng)", "Đơn giá công (đồng)", "Thành tiền (đồng)"],
         [7, 52, 28, 10, 9, 11, 9, 11, 16, 16, 18])
    r = 5
    kref = "1"
    if o["qh"]:
        q = o["qh"]
        for t, v, cs in (("Dân số (nghìn người)", q["dan_so_nghin"], q["p"]), ("Diện tích (km2)", q["dien_tich_km2"], q["s"]), ("GRDP (tỷ đồng, giá hiện hành)", q["grdp_ty"], q["g"])):
            _o(ws, r, 2, t); _o(ws, r, 5, v, fmt=TIEN, nhap=True); _o(ws, r, 6, cs, fmt=TIEN); _o(ws, r, 7, "cơ sở", giua=True)
            _o(ws, r, 8, f"=LN(E{r})/LN(F{r})", fmt="0.0000"); r += 1
        _o(ws, r, 2, "Hệ số địa bàn K1"); _o(ws, r, 8, q["k1"], fmt="0.00", nhap=True); r += 1
        _o(ws, r, 2, "Hệ số K = H1 × H2 × H3 × K1", dam=True); _o(ws, r, 8, f"=H{r-4}*H{r-3}*H{r-2}*H{r-1}", dam=True, fmt="0.0000"); kref = f"$H${r}"; r += 2
    _o(ws, r, 1, "I", dam=True, giua=True); _o(ws, r, 2, "CHI PHÍ CHUYÊN GIA", dam=True); r += 1; d = r; nhom = None
    for n, x in enumerate(o["chuyen_gia"], 1):
        if x.get("noi_dung") and x["noi_dung"] != nhom:
            nhom = x["noi_dung"]; _o(ws, r, 1); _o(ws, r, 2, nhom, dam=True)
            for c in range(3, 12): _o(ws, r, c)
            r += 1
        _o(ws, r, 1, n, giua=True); _o(ws, r, 2, x["ten"]); _o(ws, r, 3, x.get("trinh_do")); _o(ws, r, 4, x["muc"], giua=True)
        _o(ws, r, 5, x["so_nguoi"], nhap=True, giua=True); _o(ws, r, 6, "=" + nc[x["_nc"]] if nc else x["thoi_gian"], nhap=not nc, fmt="#,##0.0"); _o(ws, r, 7, x["don_vi"], giua=True)
        _o(ws, r, 8, f"=E{r}*F{r}*{kref}", fmt="#,##0.00"); dg = x.get("don_gia_cong"); _o(ws, r, 9, x["luong_thang"] if dg is None else None, fmt=TIEN, nhap=True)
        dv = {"tháng": f"=ROUND(I{r},0)", "tuần": f"=ROUND(I{r}*12/52,0)", "ngày": f"=ROUND(I{r}/26,0)", "giờ": f"=ROUND(I{r}/26/8,0)"}[x["don_vi"]]
        _o(ws, r, 10, dv if dg is None else dg, fmt=TIEN, nhap=dg is not None); _o(ws, r, 11, f"=ROUND(H{r}*J{r},0)", fmt=TIEN); r += 1
    tcg = r; _o(ws, r, 1); _o(ws, r, 2, "Cộng chi phí chuyên gia", dam=True); _o(ws, r, 11, f"=SUM(K{d}:K{r-1})", dam=True, fmt=TIEN); r += 2
    _o(ws, r, 1, "II", dam=True, giua=True); _o(ws, r, 2, "CHI PHÍ KHÁC" if not btc else "CHI PHÍ GIÁN TIẾP, CHI PHÍ KHÁC", dam=True); _o(ws, r, 3, "Cơ sở đơn giá", dam=True)
    for c, t in ((7, "Đơn vị"), (8, "Khối lượng"), (9, "Số lần"), (10, "Đơn giá"), (11, "Thành tiền")): _o(ws, r, c, t, dam=True, giua=True)
    r += 1; dk = r
    for n, x in enumerate(o["chi_phi_khac"], 1):
        _o(ws, r, 1, n, giua=True); _o(ws, r, 2, x["ten"]); _o(ws, r, 3, x.get("co_so")); _o(ws, r, 7, x.get("don_vi"), giua=True)
        _o(ws, r, 8, x["khoi_luong"], fmt="#,##0.0", nhap=True); _o(ws, r, 9, x["so_lan"], fmt="#,##0", nhap=True); _o(ws, r, 10, x["don_gia"], fmt=TIEN, nhap=True); _o(ws, r, 11, f"=ROUND(H{r}*I{r}*J{r},0)", fmt=TIEN); r += 1
    tk = r; _o(ws, r, 1); _o(ws, r, 2, "Cộng chi phí khác", dam=True); _o(ws, r, 11, f"=SUM(K{dk}:K{r-1})" if r > dk else 0, dam=True, fmt=TIEN); r += 2
    _o(ws, r, 1, "III", dam=True, giua=True); _o(ws, r, 2, "TỔNG HỢP DỰ TOÁN", dam=True); _o(ws, r, 3, "Cách tính", dam=True)
    for c, t in ((8, "Ký hiệu"), (10, "Tỷ lệ"), (11, "Giá trị (đồng)")): _o(ws, r, c, t, dam=True, giua=True)
    b = r + 1
    if btc: tl = 0
    elif o["quy_dinh"] in ("TT17", "TT16") or o.get("ty_le_quan_ly") is not None: tl = o["tlql"]
    else: tl = f"=IF(K{b}<1000000000,0.55,IF(K{b}<5000000000,0.5,0.45))"
    hang = [("Chi phí chuyên gia", "", "Ccg", None, f"=K{tcg}"), ("Chi phí quản lý", "Ccg × tỷ lệ", "Cql", tl, f"=ROUND(K{b}*J{b+1},0)"),
            ("Chi phí khác", "", "Ck", None, f"=K{tk}"), ("Thu nhập chịu thuế tính trước", "(Ccg + Cql) × tỷ lệ", "TL", o["tltl"], f"=ROUND((K{b}+K{b+1})*J{b+3},0)"),
            ("Cộng trước thuế", "Ccg + Cql + Ck + TL", "", None, f"=SUM(K{b}:K{b+3})"),
            ("Thuế giá trị gia tăng", "Trước thuế × thuế suất", "T", o["thue"], f"=ROUND(K{b+4}*J{b+5},0)"),
            ("Chi phí dự phòng", "(Trước thuế + T) × tỷ lệ", "Cdp", o["ty_le_dp"], f"=ROUND((K{b+4}+K{b+5})*J{b+6},0)"),
            ("TỔNG CỘNG", "", "CTV", None, f"=K{b+4}+K{b+5}+K{b+6}")]
    for n, (t, c, kh, ty, v) in enumerate(hang):
        q = b + n; dam = n in (4, 7)
        _o(ws, q, 1, n + 1, giua=True); _o(ws, q, 2, t, dam=dam); _o(ws, q, 3, c); _o(ws, q, 8, kh, giua=True)
        _o(ws, q, 10, ty, fmt=PT, nhap=n in (5, 6)); _o(ws, q, 11, v, dam=dam, fmt=TIEN)
    for h in ws.iter_rows(min_row=5, max_row=b + 7, max_col=11):       # kẻ kín các dòng có nội dung
        if any(x.value is not None for x in h):
            for x in h: x.border = VIEN
    return {"truoc": f"'{ten_sheet}'!K{b+4}", "thue": f"'{ten_sheet}'!J{b+5}", "dp": f"'{ten_sheet}'!J{b+6}"}


def xuat(kq, duong_dan):
    wb = Workbook(); ws = wb.active; ws.title = "Tong hop"; ref, cgr = {}, {}
    _dinh_muc(wb, kq, ref); n = 0
    for i, o in enumerate(kq["hang_muc"]):
        if o["loai"] == "chuyen_gia":
            n += 1; cgr[i] = _chuyen_gia(wb, i, o, f"CG{n:02d}"); ref[i] = cgr[i]["truoc"]
    da, g = kq["du_an"], kq["gia_chao"]
    cot = ["STT", "Nội dung công việc", "Phương pháp", "Căn cứ", "Chi phí trước thuế", "Thuế suất GTGT", "Thuế GTGT", "Tỷ lệ dự phòng", "Dự phòng", "Tổng dự toán"]
    rong = [6, 44, 14, 34, 19, 10, 17, 10, 16, 19]
    if g: cot += ["Giá chào trước thuế", "Thuế GTGT giá chào", "Tổng giá chào"]; rong += [19, 17, 19]
    phu = " | ".join(x for x in (da.get("ten"), f"Chủ đầu tư: {da['chu_dau_tu']}" if da.get("chu_dau_tu") else "", f"Đơn vị tư vấn: {da['don_vi_tu_van']}" if da.get("don_vi_tu_van") else "", f"Ngày lập: {kq['ngay']:%d/%m/%Y}") if x)
    _dau(ws, "BẢNG TỔNG HỢP DỰ TOÁN CHI PHÍ TƯ VẤN", phu, cot, rong); _o(ws, 3, len(cot), "Đơn vị tính: đồng", vien=False, phai=True, nghieng=True)
    m = len(kq["hang_muc"]); t = 5 + m; rg = t + 2
    for i, o in enumerate(kq["hang_muc"]):
        r = 5 + i; ws.row_dimensions[r].height = 48
        _o(ws, r, 1, i + 1, giua=True); _o(ws, r, 2, o["ten"]); _o(ws, r, 3, {"dinh_muc": "Định mức", "chuyen_gia": "Chuyên gia", "khoan": "Nhập trực tiếp"}[o["loai"]], giua=True); _o(ws, r, 4, o["can_cu"])
        if i in ref: _o(ws, r, 5, "=" + ref[i], fmt=TIEN)
        else: _o(ws, r, 5, f"=ROUND({o.get('khoi_luong', 1)}*{o['don_gia']},0)", fmt=TIEN, nhap=True)
        c = cgr.get(i)
        _o(ws, r, 6, "=" + c["thue"] if c else o["thue"], fmt="0.0%", nhap=not c); _o(ws, r, 7, f"=ROUND(E{r}*F{r},0)", fmt=TIEN)
        _o(ws, r, 8, "=" + c["dp"] if c else o["ty_le_dp"], fmt="0.0%", nhap=not c); _o(ws, r, 9, f"=ROUND((E{r}+G{r})*H{r},0)", fmt=TIEN); _o(ws, r, 10, f"=E{r}+G{r}+I{r}", fmt=TIEN)
        if g and o.get("chu_dau_tu_chi"):
            _o(ws, r, 11, "Chủ đầu tư chi", giua=True); _o(ws, r, 12); _o(ws, r, 13)
        elif g:
            _o(ws, r, 11, f"=ROUND(E{r}*(1-$E${rg}),0)", fmt=TIEN); _o(ws, r, 12, f"=ROUND(K{r}*F{r},0)", fmt=TIEN); _o(ws, r, 13, f"=K{r}+L{r}", fmt=TIEN)
    for c in range(1, len(cot) + 1): _o(ws, t, c, nen=DAU)
    _o(ws, t, 2, "TỔNG CỘNG", dam=True, nen=DAU)
    for c in (5, 7, 9, 10) + ((11, 12, 13) if g else ()): _o(ws, t, c, f"=SUM({L(c)}5:{L(c)}{t-1})", dam=True, fmt=TIEN, nen=DAU)
    r = t + 2
    if g:
        for nhan, v, f, nh in (("Tỷ lệ giảm giá chào", g["ty_le_giam"], PT, True), ("Giá gói thầu" if g["co_gia_goi_thau"] else "Mức so sánh: dự toán các hạng mục chào giá", g["tran"] if g["co_gia_goi_thau"] else "=" + "+".join(f"J{5+i}" for i, o in enumerate(kq["hang_muc"]) if not o.get("chu_dau_tu_chi")), TIEN, g["co_gia_goi_thau"]),
                               ("Chênh lệch (giá so sánh - giá chào)", f"=E{r+1}-M{t}", TIEN, False), ("Kết luận", f'=IF(E{r+2}<0,"VƯỢT MỨC SO SÁNH","Trong mức so sánh")', None, False)):
            _o(ws, r, 2, nhan, dam=True); _o(ws, r, 5, v, fmt=f, nhap=nh); r += 1
        r += 1
    _o(ws, r, 2, "NGƯỜI LẬP", dam=True, giua=True, vien=False); _o(ws, r, 5, "NGƯỜI CHỦ TRÌ", dam=True, giua=True, vien=False); _o(ws, r, 10, "ĐƠN VỊ TƯ VẤN", dam=True, giua=True, vien=False)
    for c, k in ((2, "nguoi_lap"), (5, "nguoi_chu_tri"), (10, "dai_dien")): _o(ws, r + 5, c, da.get(k), giua=True, vien=False)
    wc = wb.create_sheet("Luu y"); _trang(wc); wc.column_dimensions["A"].width = 6; wc.column_dimensions["B"].width = 130
    _o(wc, 1, 2, "CÁC ĐIỂM CẦN KIỂM TRA TRƯỚC KHI KÝ (tài liệu nội bộ, bỏ trang này khi phát hành)", dam=True, vien=False)
    for i, x in enumerate(kq["canh_bao"], 1): _o(wc, i + 2, 1, i, giua=True); _o(wc, i + 2, 2, x)
    wb.save(duong_dan)
