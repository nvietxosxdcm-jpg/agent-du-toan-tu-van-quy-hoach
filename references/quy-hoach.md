# Dự toán quy hoạch

## Quy hoạch đô thị và nông thôn: Thông tư 17/2025/TT-BXD

Định mức chưa gồm thuế GTGT. Dưới quy mô nhỏ nhất: dùng mức nhỏ nhất. Trên quy mô lớn nhất: lập dự toán. Cột: `lap_quy_hoach`, `lap_nhiem_vu`.

| Bảng | Loại | Hệ số đáng chú ý |
|---|---|---|
| QH1 | Quy hoạch chung đô thị | Mật độ (tự tính từ `mat_do`); thành phố trực thuộc trung ương 1,2; đủ điều kiện để lập ngay quy hoạch chi tiết 1,35 (chỉ chi phí lập quy hoạch) |
| QH2 | Quy hoạch chung xã | Làng cổ 1,2; làng nghề 1,3 |
| QH3 | Khu du lịch quốc gia | Khu kinh tế 1,2 |
| QH4, QH5 | Phân khu | Tỷ lệ 1/5.000: 0,9 |
| QH6 | Chi tiết | Tổng mặt bằng: `ty_le` 0,65 |
| QH8 | Quản lý nghiệp vụ lập quy hoạch | |

- Hồ sơ theo cơ sở dữ liệu GIS: 1,1.
- Điều chỉnh cục bộ tối đa 50%; điều chỉnh tổng thể tối đa 80% (tối đa 100% nếu tăng cả diện tích và dân số). Đây là trần: xác định bằng dự toán rồi đặt `tran_truoc_thue`.
- Thiết kế đô thị riêng: tối đa 1,5 lần quy hoạch chi tiết 1/500.
- Quy hoạch chuyên ngành hạ tầng kỹ thuật của thành phố trực thuộc trung ương (Bảng 7, trần theo % quy hoạch chung đô thị, lập/nhiệm vụ): giao thông 50/48; cấp nước 25/25; cao độ nền và thoát nước 46/44; chất thải rắn và nghĩa trang 19/21.
- Mô hình (Bảng 9, triệu đồng/m2): 1/5.000: 27,36; 1/2.000: 52,44; 1/1.000: 62,70; 1/500: 75,24.
- Chưa gồm: bản đồ địa hình, cắm mốc, phản biện, lấy ý kiến, công bố, thẩm tra dự toán. Phí thẩm định theo quy định của Bộ Tài chính.

## Quy hoạch tỉnh, vùng: Thông tư 36/2026/TT-BTC

Ngày công tỉnh/vùng cơ sở × K, với K = lg(P)/lg(P0) × lg(S)/lg(S0) × lg(GRDP)/lg(G0) × K1. Dân số tính theo NGHÌN người, diện tích km2, GRDP tỷ đồng.

| | P0 | S0 | G0 | K1 |
|---|---|---|---|---|
| Tỉnh | 2.980 | 9.750 | 339.660 | 1,5; 1,2; 1,05; 1,0 |
| Vùng | 16.890 | 55.220 | 1.925.000 | 1,5; 1,0 |

Chọn K1 theo Phụ lục V (vùng), VII (tỉnh) của Thông tư; không chắc thì hỏi. Thành phố trực thuộc trung ương: bật `thanh_pho_truc_thuoc_tw`. Nội dung "nếu có" bị bỏ mặc định, thêm bằng `them`. Đây là định mức tối đa.

Thông tư không cho tỷ lệ chi phí quản lý hay thu nhập chịu thuế tính trước. Các khoản ngoài chuyên gia kê ở `chi_phi_khac` theo Thông tư và dự toán được duyệt.
