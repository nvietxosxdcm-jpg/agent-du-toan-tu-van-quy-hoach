# Dự toán theo phương pháp chuyên gia

## Lương tối đa: Thông tư 7/2026/TT-BNV, Điều 3 (hiệu lực 01/7/2026)

| Mức | Đồng/tháng | Đại học | Thạc sĩ trở lên | Hoặc |
|---|---|---|---|---|
| 1 | 70.000.000 | từ 15 năm | từ 8 năm | trưởng nhóm, chủ trì |
| 2 | 55.000.000 | 10 đến dưới 15 | 5 đến dưới 8 | chủ trì hạng mục |
| 3 | 40.000.000 | 5 đến dưới 10 | 3 đến dưới 5 | |
| 4 | 30.000.000 | dưới 5 | dưới 3 | |

Tuần = tháng × 12/52; ngày = tháng/26; giờ = tháng/26/8. Cao hơn, tối đa 1,5 lần, phải do người có thẩm quyền quyết định. Lương đã gồm bảo hiểm và thuế thu nhập cá nhân của người lao động; chưa gồm bảo hiểm phần người sử dụng lao động, chi phí quản lý, đi lại.

Đây là mức trần. Hồ sơ thực tế thường chọn thấp hơn và phải giải trình được.

## Khoản mục

| | TT36 (xây dựng) | TT17 (quy hoạch đô thị, nông thôn) | TT16 (phát triển, phân loại đô thị) |
|---|---|---|---|
| Quản lý / Ccg | 55% dưới 1 tỷ; 50% từ 1 đến dưới 5 tỷ; 45% từ 5 tỷ | 45–55% | 45–55% |
| Thu nhập chịu thuế tính trước | 6% (Ccg+Cql) | 6% | 6% |
| Dự phòng tối đa | 5% dự toán; 10% tổng mức đầu tư | 10% | 10% |

TT17 và TT16 chỉ cho khoảng 45–55%, không chia bậc. Bộ tính tạm lấy bậc của TT36 khi không nhập `ty_le_quan_ly`; nên nhập và giải trình.

## Thông tư 16/2026/TT-BXD (hiệu lực 29/4/2026)

Áp dụng cho chương trình, kế hoạch phát triển đô thị, đề án công nhận loại đô thị, báo cáo trình độ phát triển đô thị. Không dùng định mức; phải lập dự toán theo đề cương (Điều 3, 7).
- Hội đồng thẩm định: không quá 5% chi phí lập đề án, báo cáo (Điều 5).
- Công bố loại đô thị: không quá 2% chi phí lập đề án (Điều 6).
- Đã bãi bỏ phần tương ứng của Thông tư 12/2017/TT-BXD (Điều 10). Không viện dẫn Thông tư 12/2017 cho các việc này.

## Cách lập ngày công

1. Lấy đề cương làm khung. Chia ba nhóm: khảo sát, thu thập; tổng hợp, lập nội dung; báo cáo, tiếp thu, hoàn thiện.
2. Mỗi nội dung ghi số ngày của từng chức danh. Dùng khối `ngay_cong`.
3. Chủ nhiệm thường không cần bằng ngày với chuyên viên ở mọi việc. Ngày bằng nhau ở tất cả các dòng dễ bị yêu cầu giải trình.
4. Tổng ngày phải khả thi với tiến độ hợp đồng: một người khoảng 26 ngày/tháng.

## Chi phí khác thường gặp

Thuê xe và công tác phí khảo sát; thuê xe và công tác phí báo cáo; văn phòng phẩm; in hồ sơ theo số trang × số bộ × số cuộc họp; khấu hao thiết bị; mua số liệu, bản đồ; video minh họa. Mỗi khoản cần cơ sở đơn giá.

Không đưa bảo hiểm phần đơn vị, thuê văn phòng, lương bộ phận quản lý vào đây: đã nằm trong chi phí quản lý. Hội nghị do chủ đầu tư tổ chức: tách hạng mục `khoan` với `chu_dau_tu_chi: true`; nếu tư vấn tổ chức thì đưa vào chi phí khác. Chỉ tính một nơi.

## Đề án ngành khác

Chưa tìm thấy định mức chung cho mọi loại đề án. Tìm văn bản chuyên ngành hoặc nghị quyết của HĐND trước. Không có thì dùng `VAN_DUNG`, ghi rõ là vận dụng, để cơ quan duyệt dự toán chấp thuận. Đề án do cơ quan nhà nước tự làm theo chế độ chi ngân sách, không theo phương pháp này.
