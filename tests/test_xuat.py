"""Mở file Excel bằng LibreOffice, tính lại công thức và so với bộ tính Python."""
import json, shutil, subprocess, sys
from pathlib import Path
G = Path(__file__).resolve().parent.parent; sys.path.insert(0, str(G / "scripts"))
import pytest
from openpyxl import load_workbook
from tinh import tinh
import xuat_excel, xuat_word

@pytest.mark.skipif(not shutil.which("soffice"), reason="cần LibreOffice")
@pytest.mark.parametrize("vd", ["du-an-giao-thong", "quy-hoach", "ke-hoach-phat-trien-do-thi"])
def test_excel_khop(vd, tmp_path):
    kq = tinh(json.loads((G / f"examples/{vd}.json").read_text(encoding="utf8")))
    xuat_excel.xuat(kq, tmp_path / "a.xlsx"); xuat_word.xuat(kq, tmp_path / "a.docx")
    subprocess.run(["soffice", "--headless", "--convert-to", "xlsx", "--outdir", tmp_path / "o", tmp_path / "a.xlsx"], check=True, capture_output=True, timeout=100)
    wb = load_workbook(tmp_path / "o/a.xlsx", data_only=True)
    for ws in wb:
        for h in ws.iter_rows():
            for c in h: assert not (isinstance(c.value, str) and c.value.startswith("#")), (ws.title, c.coordinate, c.value)
    ws = wb["Tong hop"]; n = len(kq["hang_muc"])
    for i, o in enumerate(kq["hang_muc"]): assert (ws.cell(5 + i, 5).value, ws.cell(5 + i, 10).value) == pytest.approx((o["truoc_thue"], o["tong"]), abs=1)
    assert ws.cell(5 + n, 10).value == pytest.approx(kq["tong"], abs=n)
    if kq["gia_chao"]: assert ws.cell(5 + n, 13).value == pytest.approx(kq["gia_chao"]["tong"], abs=n)
