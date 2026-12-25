# Cấu trúc JSON đầu vào

Tiền: đồng, trước thuế. Tỷ lệ: số thập phân (5% ghi 0.05).

- `du_an`: ten, chu_dau_tu, dia_diem, don_vi_tu_van, quy_mo, nguoi_lap, nguoi_chu_tri, dai_dien, can_cu_khac[], gia_dinh[]
- `ngay_lap`: "2027-01-05"
- `giai_doan`: `du_toan` (mặc định) hoặc `tong_muc_dau_tu`; quyết định trần dự phòng TT36: 5% hoặc 10%
- `thue_gtgt`: bắt buộc
- `hang_muc[]`: `loai`, `ten`; tùy chọn `thue_gtgt`, `du_phong`, `tran_truoc_thue` (dừng nếu vượt), `chu_dau_tu_chi` (true: khoản chủ đầu tư tự chi, không vào giá chào)
- `gia_chao`: ty_le_giam, gia_goi_thau (đã gồm thuế; bỏ trống thì so với dự toán)

## loai = dinh_muc
bang, hang, và quy mô theo cơ sở của bảng: `gia_tri_xd`, `gia_tri_tb` (xd_tb cần cả hai nếu có), `gia_tri`, hoặc `quy_mo`. QH1 cần thêm `mat_do` (người/km2).
- `he_so`: [{k, ly_do}] nhân với nhau
- `ty_le` + `ly_do_ty_le`: ví dụ thẩm tra báo cáo đề xuất chủ trương đầu tư = 0.4 của bảng 2.17

## loai = thiet_ke_hai_buoc
loai_cong_trinh (dan_dung, cong_nghiep, giao_thong, nong_nghiep_moi_truong, ha_tang_ky_thuat), cap (dac_biet, I, II, III, IV), gia_tri_xd, he_so. Tự tách thành thiết kế kỹ thuật và bản vẽ thi công.

## loai = chuyen_gia
quy_dinh, ly_do_chuyen_gia, ty_le_quan_ly (tùy chọn), du_phong, và một trong hai:
- `chuyen_gia`: [{ten, trinh_do, muc 1–4, so_nguoi, thoi_gian, don_vi: tháng|tuần|ngày|giờ, luong_thang hoặc don_gia_cong, noi_dung}]
- `ngay_cong` (nên dùng khi có đề cương): `nhan_su` [{ma, ten, trinh_do, muc, so_nguoi, luong_thang hoặc don_gia_cong}], `nhom` [{ten, so_nguoi: {ma: n}, viec: [{ten, ngay: {ma: số ngày một người}}]}]

`chi_phi_khac`: [{ten, don_vi, khoi_luong, so_lan, don_gia, co_so}]. Bỏ trống lương thì lấy mức tối đa và có cảnh báo.

Quy hoạch tỉnh/vùng: `quy_hoach` {cap: tinh|vung, dan_so_nghin, dien_tich_km2, grdp_ty, k1, thanh_pho_truc_thuoc_tw, them[], bo[]}.

## loai = khoan
khoi_luong, don_gia, can_cu.
