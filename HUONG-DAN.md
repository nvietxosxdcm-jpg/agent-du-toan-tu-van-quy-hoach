# Cài đặt và sử dụng

- Claude (web, máy tính): nén các tệp của kho vào một thư mục tên `lap-du-toan-tu-van`, tạo file zip rồi tải lên phần Skills trong cài đặt. Cần bật chạy mã.
- Claude Code: chép các tệp của kho vào `~/.claude/skills/lap-du-toan-tu-van/`, chép `agents/lap-du-toan-tu-van.md` vào `~/.claude/agents/`.
- Chạy riêng: Python 3.10 trở lên, `pip install openpyxl python-docx`, rồi
  `python3 scripts/du_toan.py tinh examples/ke-hoach-phat-trien-do-thi.json --ra ket-qua`

Ví dụ câu lệnh: "Lập dự toán thiết kế hai bước đường cấp III, chi phí xây dựng 80 tỷ trước thuế, thuế 10%, chào giảm 5%."
