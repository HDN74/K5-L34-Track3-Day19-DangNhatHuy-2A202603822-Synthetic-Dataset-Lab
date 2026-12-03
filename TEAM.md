# Team

LAB 19 · Dataset từ environment của bạn. Nhóm 1–3 người · 105 phút trong buổi · nộp 12:45–13:00.

Hai phần: **environment** (task + verifier) và **dataset** (sinh → chấm → lọc). Nộp ba thứ: code, dataset, README một trang. Cách chấm: [RUBRIC.md](RUBRIC.md).

## Thông tin nhóm

- Tên nhóm (`TenNhom`, không dấu, không khoảng trắng): DangNhatHuy
- Lớp: `L3B`
- Nơi nộp (repo, notebook hoặc thư mục; hình thức tự do, miễn người khác mở ra và hiểu được): thư mục bài lab này
- Task nhóm chọn: xếp lịch có ràng buộc (một phòng, giờ nguyên)

## Thành viên

Họ tên đầy đủ và MSSV của mọi thành viên. Nhóm một người chỉ điền dòng 1; nhóm hai người để trống dòng 3.

Vai do nhóm tự chia theo hai phần của lab:

- **Environment:** task, `reset` / action / `step`, chỗ model làm việc.
- **Verifier:** code trả PASS hoặc FAIL kèm lý do, và một ca đã thử lừa verifier (kết quả, và cách vá nếu lách được).
- **Dataset và README:** số lượt sinh, số giữ, vài mẫu bị loại kèm lý do, giới hạn còn thiếu.

| STT | Họ và tên | MSSV | Vai |
| --: | --------- | ---- | --- |
|   1 | Đặng Nhật Huy | 2A202603822 | Environment, Verifier, Dataset và README |
|   2 |           |      |     |
|   3 |           |      |     |

## Cá nhân

Mỗi thành viên tự viết một mục bên dưới (chép mẫu, đổi tiêu đề thành họ tên không dấu và MSSV, ví dụ `## NguyenVanAn-20241234`).

## DangNhatHuy-2A202603822

### Phần việc phụ trách
Cả hai phần: `env.py`, `verifier.py`, `test_exploit.py` (phần 1) và `generate.py`, `data/` (phần 2). README bài làm: `README.md`.

### Đóng góp cụ thể
Task xếp lịch có ràng buộc; verifier kiểm định dạng, đủ việc, giờ nguyên, trong giờ mở cửa, không trùng giờ, thứ tự trước sau, hạn chót. Ca thử lừa: 7 câu trả lời, 2 ca lọt trước khi vá (chữ thừa sau JSON, JSON lồng nhau), 0 ca lọt sau khi vá bằng cách bắt cả câu trả lời là một JSON. Dataset: 200 lượt sinh, 33 PASS, 31 giữ, 2 trùng, 167 loại, với model `qwen2.5:0.5b` ở cấu hình dễ (2 việc, không hạn chót). Cấu hình khó hơn gần như 0 PASS, ghi trong README.md. Có dùng Claude Code để viết và chạy code.

### Bằng chứng
Các file trong thư mục này; `data/summary.json`; lệnh: `python generate.py --tasks 50 --k 4 --n-tasks 2 --slack 3 --deadlines 0 --out data`; `python test_exploit.py`.
