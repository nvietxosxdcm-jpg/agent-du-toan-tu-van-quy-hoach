"""Xuất thuyết minh dự toán ra Word."""
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH as A
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt
from tinh import doc_so, tien, DM

CAN_CU = {
    "xd": ["Luật Xây dựng số 135/2025/QH15;", "Nghị định số 206/2026/NĐ-CP quy định chi tiết về quản lý chi phí đầu tư xây dựng;"],
    "TT38": ["Thông tư số 38/2026/TT-BXD ngày 26/6/2026 của Bộ trưởng Bộ Xây dựng ban hành định mức xây dựng (Phụ lục VIII);"],
    "TT36": ["Thông tư số 36/2026/TT-BXD ngày 26/6/2026 của Bộ trưởng Bộ Xây dựng (Phụ lục VI), được đính chính tại Quyết định số 1538/QĐ-BXD ngày 28/8/2026;"],
    "TT16": ["Nghị quyết số 111/2025/UBTVQH15 ngày 24/12/2025 của Ủy ban Thường vụ Quốc hội về phân loại đô thị;", "Nghị định số 35/2026/NĐ-CP ngày 22/01/2026 của Chính phủ quy định chi tiết một số điều của Nghị quyết về phân loại đô thị;", "Thông tư số 16/2026/TT-BXD ngày 29/4/2026 của Bộ trưởng Bộ Xây dựng hướng dẫn xác định và quản lý các chi phí liên quan đến việc xây dựng, điều chỉnh chương trình, kế hoạch phát triển đô thị; tổ chức lập, thẩm định đề án công nhận loại đô thị, báo cáo đánh giá trình độ phát triển đô thị và công bố loại đô thị;"],
    "TT17": ["Luật Quy hoạch đô thị và nông thôn số 47/2024/QH15;", "Thông tư số 17/2025/TT-BXD ngày 30/6/2025 của Bộ trưởng Bộ Xây dựng về định mức, phương pháp lập và quản lý chi phí cho hoạt động quy hoạch đô thị và nông thôn;"],
    "BTC": ["Luật Quy hoạch số 112/2025/QH15;", "Nghị định số 70/2026/NĐ-CP ngày 09/3/2026 quy định chi tiết một số điều của Luật Quy hoạch;", "Thông tư số 36/2026/TT-BTC ngày 31/3/2026 của Bộ trưởng Bộ Tài chính về quản lý, sử dụng chi phí và định mức cho hoạt động quy hoạch;"],
    "BNV": ["Thông tư số 7/2026/TT-BNV ngày 05/5/2026 của Bộ trưởng Bộ Nội vụ quy định mức lương của chuyên gia tư vấn trong nước làm cơ sở cho việc xác định giá gói thầu;"],
}


def _bang(doc, dau, dong, rong, cuoi_dam=False):
    t = doc.add_table(rows=1, cols=len(dau)); t.style = "Table Grid"; t.autofit = False
    def ghi(o, v, dam=False, phai=False):
        p = o.paragraphs[0]; p.paragraph_format.space_after = Pt(2); p.paragraph_format.first_line_indent = Cm(0); p.alignment = A.RIGHT if phai else A.LEFT
        x = p.add_run(str(v)); x.bold = dam; x.font.size = Pt(11)
    for o, v in zip(t.rows[0].cells, dau): ghi(o, v, True); o.paragraphs[0].alignment = A.CENTER
    h = OxmlElement("w:tblHeader"); h.set(qn("w:val"), "true"); t.rows[0]._tr.get_or_add_trPr().append(h)
    for n, d in enumerate(dong):
        r = t.add_row(); cs = OxmlElement("w:cantSplit"); r._tr.get_or_add_trPr().append(cs)
        for o, v in zip(r.cells, d): ghi(o, v, cuoi_dam and n == len(dong) - 1, str(v).replace(".", "").replace(",", "").isdigit() and (len(str(v)) > 3 or v == "0"))
    for c, w in zip(t.columns, rong): c.width = Cm(w)
    for r in t.rows:
        for o, w in zip(r.cells, rong): o.width = Cm(w)
    doc.add_paragraph()


def vn(x, n=4): return (f"{x:,.{n}f}".rstrip("0").rstrip(".") if n else f"{x:,.0f}").replace(",", "_").replace(".", ",").replace("_", ".")
def pt(x): return f"{x * 100:g}".replace(".", ",") + "%"


def xuat(kq, duong_dan):
    doc = Document(); s = doc.sections[0]; s.page_width, s.page_height = Cm(21), Cm(29.7)
    s.left_margin, s.right_margin, s.top_margin, s.bottom_margin = Cm(3), Cm(2), Cm(2), Cm(2)
    for k in ("Normal", "Heading 1", "Heading 2"):
        st = doc.styles[k]; st.font.name = "Times New Roman"; rf = st.element.get_or_add_rPr().get_or_add_rFonts()
        for a in ("w:ascii", "w:hAnsi", "w:eastAsia", "w:cs"): rf.set(qn(a), "Times New Roman")
        for a in ("w:asciiTheme", "w:hAnsiTheme", "w:eastAsiaTheme", "w:cstheme"): rf.attrib.pop(qn(a), None)
        st.font.size = Pt(13)
        if k != "Normal": st.font.bold = True; st.font.color.rgb = None; st.paragraph_format.space_before = Pt(10); st.paragraph_format.space_after = Pt(4)
    doc.styles["Normal"].paragraph_format.space_after = Pt(5)
    def P(t, dam=False, giua=False):
        p = doc.add_paragraph(); r = p.add_run(t); r.bold = dam; p.alignment = A.CENTER if giua else A.JUSTIFY; return p
    da, hm, g = kq["du_an"], kq["hang_muc"], kq["gia_chao"]
    p = P("THUYẾT MINH DỰ TOÁN CHI PHÍ TƯ VẤN", True, True); p.runs[0].font.size = Pt(15)
    if da.get("ten"): P(da["ten"], True, True)
    doc.add_heading("1. Thông tin chung", 1)
    for n, k in (("Chủ đầu tư", "chu_dau_tu"), ("Địa điểm", "dia_diem"), ("Đơn vị tư vấn", "don_vi_tu_van"), ("Quy mô, phạm vi", "quy_mo")):
        if da.get(k): P(f"{n}: {da[k]}.")
    P(f"Ngày lập dự toán: {kq['ngay']:%d/%m/%Y}. Đơn vị tính: đồng Việt Nam.")
    doc.add_heading("2. Căn cứ lập dự toán", 1)
    ma = []
    for o in hm:
        if o["loai"] == "dinh_muc": ma += ["xd", "TT38"] if DM[o["bang"]]["van_ban"] == "TT38" else ["TT17"]
        elif o["loai"] == "chuyen_gia": ma += {"TT36": ["xd", "TT36"], "TT17": ["TT17"], "TT16": ["TT16"], "TT36BTC": ["BTC"], "VAN_DUNG": ["TT36"]}[o["quy_dinh"]] + ["BNV"]
    for m in CAN_CU:
        if m in ma:
            for t in CAN_CU[m]: P("- " + t)
    for t in da.get("can_cu_khac", []): P("- " + t.rstrip(";.") + ";")
    doc.add_heading("3. Phương pháp và kết quả tính", 1)
    for n, o in enumerate(hm, 1):
        doc.add_heading(f"3.{n}. {o['ten']}", 2)
        if o["loai"] == "dinh_muc":
            b = DM[o["bang"]]; dv = "%" if b["kieu"] == "ty_le" else " triệu đồng"; a, c, na, nc = o["can"]
            P(f"Chi phí xác định theo {o['can_cu']} ({b['ten']}). Quy mô tính định mức: {vn(o['quy_mo_tinh'], 3)} {b['don_vi_quy_mo']}.")
            if a == c: P(f"Định mức áp dụng trực tiếp từ bảng: {vn(o['nt'])}{dv}.")
            else: P(f"Nội suy giữa {vn(a, 0)} (định mức {vn(na, 3)}{dv}) và {vn(c, 0)} {b['don_vi_quy_mo']} (định mức {vn(nc, 3)}{dv}), được Nt = {vn(o['nt'])}{dv}.")
            for h in o["he_so"]: P(f"Hệ số điều chỉnh k = {str(h['k']).replace('.', ',')}: {h['ly_do']}.")
            if o["ty_le"] != 1: P(f"Tỷ lệ áp dụng {pt(o['ty_le'])}: {o['ly_do_ty_le']}.")
        elif o["loai"] == "chuyen_gia":
            if o.get("ly_do_chuyen_gia"): P(f"Lý do lập dự toán theo chuyên gia: {o['ly_do_chuyen_gia'].rstrip('.')}.")
            P(f"Áp dụng {o['can_cu']}; tiền lương theo Thông tư số 7/2026/TT-BNV.")
            if o["qh"]:
                q = o["qh"]; P(f"Hệ số K = {vn(o['kqh'])}, tính từ dân số {vn(q['dan_so_nghin'], 0)} nghìn người, diện tích {vn(q['dien_tich_km2'], 0)} km2, GRDP {vn(q['grdp_ty'], 0)} tỷ đồng, hệ số địa bàn K1 = {str(q['k1']).replace('.', ',')} ({q['pl']} Thông tư 36/2026/TT-BTC). Chi tiết ngày công từng nội dung nêu tại bảng tính kèm theo.")
                nh = {}
                for x in o["chuyen_gia"]: v = nh.setdefault((x["muc"], x["luong_thang"]), [0, 0]); v[0] += x["cong"]; v[1] += x["tien"]
                _bang(doc, ["Mức chuyên gia", "Lương tháng", "Tổng ngày công", "Thành tiền"], [(m, tien(l), vn(c, 1), tien(t)) for (m, l), (c, t) in sorted(nh.items())], [3.5, 4, 4, 4.5])
            else:
                if o.get("ngay_cong"):
                    P("Ngày công được xác định theo từng nội dung của đề cương (bảng tính kèm theo), tổng hợp theo nhóm việc như sau:")
                    for nh in o["ngay_cong"]["nhom"]:
                        P(f"- {nh['ten']}: {len(nh['viec'])} nội dung; {vn(sum(x['cong'] for x in o['chuyen_gia'] if x['noi_dung'] == nh['ten']), 0)} ngày công; {tien(sum(x['tien'] for x in o['chuyen_gia'] if x['noi_dung'] == nh['ten']))} đồng.")
                _bang(doc, ["Chức danh", "Mức", "Số người", "Thời gian", "Đơn giá", "Thành tiền"], [(x["ten"], x["muc"], f"{x['so_nguoi']:g}", f"{x['thoi_gian']:g} {x['don_vi']}".replace(".", ","), tien(x["don_gia"]), tien(x["tien"])) for x in o["chuyen_gia"]], [5.6, 1.2, 1.6, 2.2, 2.6, 2.8])
            ds = [("Chi phí chuyên gia (Ccg)", "", tien(o["ccg"]))]
            if o["cql"]: ds.append(("Chi phí quản lý (Cql)", f"Ccg × {pt(o['tlql'])}", tien(o["cql"])))
            ds.append(("Chi phí khác (Ck)", "Theo bảng chi tiết", tien(o["ck"])))
            if o["tl"]: ds.append(("Thu nhập chịu thuế tính trước (TL)", "(Ccg + Cql) × 6%", tien(o["tl"])))
            ds += [("Thuế GTGT (T)", f"Trước thuế × {pt(o['thue'])}", tien(o["tien_thue"])), ("Chi phí dự phòng (Cdp)", f"(Trước thuế + T) × {pt(o['ty_le_dp'])}", tien(o["tien_dp"])), ("Tổng cộng", "", tien(o["tong"]))]
            _bang(doc, ["Khoản mục", "Cách tính", "Giá trị (đồng)"], ds, [6.5, 5.5, 4], True)
        else: P(f"Xác định trực tiếp theo: {o['can_cu']}.")
        P(f"Chi phí trước thuế: {tien(o['truoc_thue'])} đồng.", True)
    doc.add_heading("4. Tổng hợp dự toán", 1)
    _bang(doc, ["TT", "Nội dung", "Trước thuế", "Thuế GTGT", "Dự phòng", "Tổng"], [(i, o["ten"], tien(o["truoc_thue"]), tien(o["tien_thue"]), tien(o["tien_dp"]), tien(o["tong"])) for i, o in enumerate(hm, 1)] + [("", "Tổng cộng", tien(kq["truoc_thue"]), tien(kq["tien_thue"]), tien(kq["tien_dp"]), tien(kq["tong"]))], [1.1, 3.9, 2.9, 2.9, 2.3, 2.9], True)
    P(f"Bằng chữ: {doc_so(kq['tong'])}./.")
    if g:
        doc.add_heading("5. Giá chào của đơn vị tư vấn", 1)
        P(f"Giá chào sau thuế: {tien(g['tong'])} đồng, tương ứng giảm {pt(g['ty_le_giam'])} so với chi phí trước thuế của dự toán, chưa gồm dự phòng.")
        P(f"{'Giá gói thầu' if g['co_gia_goi_thau'] else 'Dự toán các hạng mục chào giá'}: {tien(g['tran'])} đồng. " + (f"Giá chào thấp hơn {tien(g['chenh'])} đồng." if g["chenh"] >= 0 else f"Giá chào CAO HƠN {tien(-g['chenh'])} đồng."))
    gd = da.get("gia_dinh", [])
    if gd:
        doc.add_heading(f"{6 if g else 5}. Giả định và phạm vi", 1)
        for x in gd: P("- " + x.rstrip(".") + ".")
    doc.add_paragraph(); t = doc.add_table(rows=1, cols=3)
    for o, (n, k) in zip(t.rows[0].cells, (("NGƯỜI LẬP", "nguoi_lap"), ("NGƯỜI CHỦ TRÌ", "nguoi_chu_tri"), ("ĐƠN VỊ TƯ VẤN", "dai_dien"))):
        p = o.paragraphs[0]; p.alignment = A.CENTER; p.add_run(n).bold = True; p.add_run(("\n\n\n\n" + da[k]) if da.get(k) else "")
    doc.save(duong_dan)
