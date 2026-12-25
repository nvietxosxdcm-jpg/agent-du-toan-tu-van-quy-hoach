# Bàn giao: agent lập dự toán chi phí tư vấn

Lập ngày 25/12/2026 (giờ UTC).

## Yêu cầu của bạn

- Xây dựng agent chuyên lập dự toán công tác tư vấn (quy hoạch, đề án, dự án, thiết kế...) theo quy định hiện hành, gồm phương pháp định mức và phương pháp chuyên gia.
- Đứng ở vai đơn vị tư vấn. Vì vậy có thêm giá chào và so sánh với giá gói thầu.
- Tham khảo dự toán chuyên gia do bạn cung cấp (một kế hoạch phát triển đô thị; file gốc không lưu trong kho này).

## Hiện trạng

Bản đầu tiên đã xong và đã gửi bạn dưới dạng `lap-du-toan-tu-van.zip`. Agent chưa được cài vào tài khoản Claude của bạn và chưa chạy thử trọn một yêu cầu thực tế.

Bản làm việc chính là kho này. File zip đã gửi trước đó còn chứa số liệu của file mẫu, không nên công khai.

| Thành phần | Nội dung |
|---|---|
| `SKILL.md`, `agents/` | Quy trình làm việc của agent |
| `scripts/tinh.py` | Bộ tính |
| `scripts/xuat_excel.py`, `xuat_word.py`, `du_toan.py` | Xuất Excel, Word; lệnh chạy |
| `data/` | 40 bảng định mức; ngày công quy hoạch tỉnh (116 dòng), vùng (97 dòng) |
| `references/` | Tóm tắt quy định, cấu trúc dữ liệu vào, trích nguyên văn Phụ lục VIII TT 38/2026/TT-BXD |
| `examples/` | 3 ví dụ: giao thông, quy hoạch, kế hoạch phát triển đô thị |
| `tests/` | 52 kiểm thử |
| `vi-du-ket-qua/` | Excel, Word xuất ra; không lưu trong kho, chạy lệnh dưới để tạo lại |

Chạy lại: `pip install openpyxl python-docx pytest`, rồi `python3 -m pytest tests` và
`python3 scripts/du_toan.py tinh examples/ke-hoach-phat-trien-do-thi.json --ra ket-qua`.
Kiểm thử đối chiếu Excel cần LibreOffice; không có thì phần đó tự bỏ qua.

## Căn cứ đã dùng

| Văn bản | Dùng cho |
|---|---|
| TT 38/2026/TT-BXD, Phụ lục VIII | Định mức tư vấn xây dựng |
| TT 36/2026/TT-BXD, Phụ lục VI | Chuyên gia, tư vấn xây dựng |
| TT 17/2025/TT-BXD | Quy hoạch đô thị và nông thôn |
| TT 16/2026/TT-BXD | Kế hoạch, chương trình phát triển đô thị; đề án công nhận loại đô thị |
| TT 36/2026/TT-BTC | Quy hoạch tỉnh, vùng |
| TT 7/2026/TT-BNV | Lương chuyên gia tối đa 70/55/40/30 triệu đồng/tháng |

Đường dẫn văn bản: `references/can-cu.md`.

## Kết quả kiểm tra

- 52/52 kiểm thử đạt. Excel tính lại bằng LibreOffice khớp bộ tính ở cả 3 ví dụ.
- Phương pháp chuyên gia đã đối chiếu khớp với một dự toán thực tế (số liệu không lưu trong kho). Ví dụ kế hoạch phát triển đô thị trong kho dùng số giả định.
- Ngày công quy hoạch tỉnh, vùng và các bảng TT 17/2025 đã soát lần hai với bản scan, không thấy sai lệch.
- Bảng TT 38/2026 được trích tự động từ PDF; đã kiểm tra thứ tự quy mô và chiều giảm của định mức, chưa soát từng ô bằng mắt.
- Các hệ số tóm tắt trong `references/dinh-muc-xay-dung.md` chưa được soát lại toàn bộ; agent được dặn tra nguyên văn trước khi dùng.
- Chưa mở thử file bằng Microsoft Excel và Word.

## Điều đã biết, ảnh hưởng đến kết quả

- Thuế GTGT 8% hết hạn ngày 31/12/2026; chưa tìm thấy văn bản gia hạn. Bộ tính bắt buộc nhập thuế suất và cảnh báo nếu dùng 8% sau ngày này.
- TT 16/2026 và TT 17/2025 chỉ cho chi phí quản lý trong khoảng 45–55%. Khi không nhập tỷ lệ, bộ tính lấy bậc 55/50/45% của TT 36/2026/TT-BXD.
- TT 36/2026/TT-BTC không cho tỷ lệ chi phí quản lý và thu nhập chịu thuế tính trước; các khoản này đang bằng 0, khoản khác kê ở chi phí khác.
- Đề án ngành khác: chưa tìm thấy định mức chung; agent ghi là "vận dụng" và cần cơ quan duyệt dự toán chấp thuận.
- Giá chào không gồm dự phòng và các khoản chủ đầu tư tự chi.

## Việc còn lại

1. Chạy agent trọn một yêu cầu thực tế, tốt nhất đối chiếu với một dự toán đã được duyệt.
2. Mở file bằng Microsoft Excel, Word; chỉnh biểu mẫu theo mẫu của đơn vị bạn nếu cần (file mẫu có trang bìa, hiện agent chưa xuất trang bìa).
3. Phần chưa số hóa: quy hoạch quốc gia, quy hoạch ngành, nội dung đề xuất điều chỉnh và thẩm định quy hoạch (Phụ lục I–IV, IX–XI TT 36/2026/TT-BTC); khảo sát xây dựng; định mức chuyên ngành của bộ khác.
