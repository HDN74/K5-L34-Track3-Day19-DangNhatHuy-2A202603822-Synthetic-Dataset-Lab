# LAB 19 · Xếp lịch có ràng buộc

Đặng Nhật Huy · 2A202603822 · L3B · làm một mình.
Có dùng AI coding assistant (Claude Code) để viết và chạy code; tôi quyết định task, độ khó và đọc kết quả.

## Task
Xếp N công việc (mỗi việc có thời lượng nguyên) vào một phòng trong khung giờ mở cửa. Model trả một JSON `{"A": giờ_bắt_đầu, ...}`.

- `env.py`: `reset(seed, n_tasks, slack, n_deadlines)` sinh đề từ seed (cùng seed và cấu hình thì cùng đề). Đề được dựng từ một lịch đúng nên luôn giải được.
- `verifier.py`: `verify(task, answer)` trả `(PASS?, lý do)`. Không so với đáp án mẫu, chỉ kiểm ràng buộc: cả câu trả lời là một JSON, đủ và đúng tên việc, giờ là `int`, trong giờ mở cửa, không trùng giờ, đúng thứ tự trước sau, không trễ hạn.
- `generate.py`: sinh, chấm, lọc, bỏ lời giải trùng trong cùng một đề. Model: `qwen2.5:0.5b` chạy local qua Ollama, `temperature=0.8`, gọi với `format: json` (ép model trả JSON, nên lỗi định dạng ít hơn so với để model tự do).

## Đã thử lừa verifier
`python test_exploit.py` chạy 7 câu trả lời "lười", tất cả phải FAIL.

| Ca | Trước khi vá | Sau khi vá |
|---|---|---|
| nhiều JSON, lặp tên, số lẻ, `true` thay số, thêm việc lạ | chặn | chặn |
| JSON đúng rồi thêm chữ "À không, A phải lúc 14 giờ" | **lọt** | chặn |
| JSON đúng bọc trong object lồng nhau | **lọt** | chặn |

Lỗi nằm ở bản đầu chỉ lấy khối `{...}` trong cùng và bỏ qua chữ xung quanh. Cách vá: toàn bộ câu trả lời (trừ cặp ``` bao ngoài) phải là đúng một JSON. Kết quả: lọt 2/7 trước vá, 0/7 sau vá. Chỉ thử 7 ca này, không có nghĩa verifier không còn lỗ hổng. Chưa thử, ví dụ, câu trả lời rất dài hoặc JSON có khoá trùng khác chữ hoa thường.

## Chọn độ khó (đo thử, mỗi dòng 10 đề × 4 lượt = 40 lượt)
| Cấu hình | PASS |
|---|---|
| 3 việc, 2 hạn chót, slack 0 | 1/40 |
| 3 việc, 2 hạn chót, slack 3 | 1/40 |
| 2 việc, 2 hạn chót, slack 2 | 0/40 |
| 2 việc, 1 hạn chót, slack 3 | 0/40 |
| **2 việc, 0 hạn chót, slack 3** | **9/40** |

Ngoài ra tôi thử thêm gợi ý "kết thúc = bắt đầu + thời lượng" và đề tiếng Anh ở hai cấu hình đầu: 0–1/40, không khác biệt đáng kể (script thử không nằm trong repo, chỉ có số ở đây). Các lần đo nằm trong `trials/` (trừ lần A/B nói trên).

## Dataset cuối
Lệnh: `python generate.py --tasks 50 --k 4 --n-tasks 2 --slack 3 --deadlines 0 --out data`

| Số | Giá trị |
|---|---|
| Lượt sinh (50 đề × 4) | 200 |
| PASS | 33 |
| Giữ (`data/kept.jsonl`) | 31 |
| Bỏ vì trùng lời giải trong cùng đề | 2 |
| Loại (`data/rejected.jsonl`) | 167 |
| Đề có ≥ 1 PASS | 21 / 50 |
| Đề có cả PASS lẫn FAIL | 21 / 50 (không đề nào 4/4 PASS) |

Lý do loại: 142 ngoài giờ mở cửa, 19 trùng giờ, 6 giờ không phải số nguyên. Ví dụ bị loại: đề seed 0 (A, B đều 2 giờ, mở đến 16 giờ), model trả `{"A": 8, "B": 16}` → "B ngoài giờ mở cửa (16-18)". Ví dụ giữ: `{"A": 10, "B": 12}` cho cùng đề. `summary.json` lưu số liệu, và tôi chấm lại toàn bộ 198 mẫu bằng `verify`: khớp nhãn giữ/loại.

Tính lại: chạy lệnh trên. Seed lấy mẫu của Ollama được cố định, nhưng kết quả có thể lệch chút trên máy hoặc phiên bản khác.

## Giới hạn, nói thật
- **Task rất dễ.** Với 2 việc và 0 hạn chót, đề chỉ còn "nằm trong giờ mở cửa và không trùng". Dataset này gần như không dạy được suy luận ràng buộc. Với đề có hạn chót hoặc từ 3 việc, `qwen2.5:0.5b` gần như không giải được (≤ 1/40), nên chưa có dữ liệu cho các đề đó.
- Bộ nhỏ (31 mẫu, 21 đề khác nhau), model yếu, nhiều mẫu PASS có thể do may.
- Chỉ một model, một mức nhiệt độ; chưa so sánh model, chưa train thử.
- `format: json` làm số lỗi định dạng thấp hơn thực tế khi dùng model tự do.
- Chưa chạy `qwen2.5:1.5b`, vốn có thể giải được đề khó hơn.

---

<details>
<summary>Đề bài gốc của lab (giữ lại để tham chiếu)</summary>

# LAB 19 · Dataset từ environment của bạn

**Dựng một environment nhỏ có verifier, rồi dùng nó để sinh và lọc một dataset của riêng bạn.**

Đề tài, công cụ, model, ngôn ngữ, cách làm: bạn chọn. Không có starter pack, không có bước bắt buộc.
Nhóm 1–3 người · 105 phút trong buổi · nộp 12:45–13:00.

![Task, environment, model, verifier, dataset; thử lừa verifier trước](assets/lab19-loop.svg)

## Hai phần

1. **Environment.** Một chỗ để model làm việc, và code biết thế nào là đúng.
   Tự hỏi: code chấm được không? Model có lúc đúng lúc sai không? Lừa được verifier không?
2. **Dataset.** Cho model chạy trong đó nhiều lần, giữ những gì verifier chấp nhận.

![Nhiều lượt chạy qua verifier; giữ một phần, phần bị loại có lý do](assets/lab19-funnel.svg)

### Vì sao chọn độ khó ở giữa

Task mà model luôn đúng hoặc luôn sai cho cùng một kết quả ở mọi lượt, nên verifier không phân biệt được gì.
Hình dưới tính tỉ lệ task có cả PASS lẫn FAIL theo pass rate *p* và số lượt *k*: `1 − pᵏ − (1 − p)ᵏ`.

![Tỉ lệ task có cả PASS lẫn FAIL theo pass rate và số lượt](assets/lab19-passrate.svg)

## Nộp ba thứ, kể cả những gì không chạy

![Ba thứ cần nộp: code, dataset, README](assets/lab19-deliverables.svg)

Miễn phí, máy chấm được, đo trung thực. Không cộng điểm cho dataset lớn. Cách chấm: [RUBRIC.md](RUBRIC.md).

## Guide tương tác

Mở [`guide/index.html`](guide/index.html) trong trình duyệt (chạy offline): định hướng hai phần, vài trang
"hiểu thêm" có tương tác, công cụ, cách nộp, **24 tài liệu đọc thêm** và hỏi đáp.

[![Guide tương tác LAB 19](assets/guide-preview.png)](guide/index.html)

</details>
