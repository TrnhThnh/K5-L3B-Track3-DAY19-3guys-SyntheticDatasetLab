# LAB 19 · Dataset xếp lịch học

Mỗi đề có 5 buổi học, 7 khung giờ và 3 cặp tiên quyết. [Environment](env.py) sinh đề theo seed từ một lịch hợp lệ và chỉ gửi dữ kiện công khai cho model. Model trả về JSON dạng `{"schedule":{"A":6,"B":1,"C":5,"D":7,"E":3}}`. [Verifier](verifier.py) yêu cầu mỗi ID xuất hiện đúng một lần, khung giờ là số nguyên và được phép, không có hai buổi trùng giờ, và buổi tiên quyết đứng trước buổi phụ thuộc. Một đề có thể có nhiều lịch hợp lệ.

## Kiểm thử verifier

Ở seed 19, ca thử nộp `{"schedule":{"A":2,"A":6,"B":1,"C":5,"D":7,"E":3}}`. Parser JSON mặc định giữ `A=6`, nên có thể bỏ qua giá trị `A=2` vi phạm thứ tự tiên quyết. Verifier dùng `object_pairs_hook` để phát hiện khóa lặp ngay khi đọc JSON. Kết quả chạy lại là FAIL với lý do `invalid JSON: duplicate JSON key: A`. [Bộ kiểm thử](tests/test_verifier.py) cũng xác nhận một lịch hợp lệ khác lịch tham chiếu được chấp nhận.

## Batch ngày 03/12/2026

Model `qwen2.5:3b` (ID `357c53fb659c`) chạy local trên Ollama 0.40.19 ở chế độ JSON, nhiệt độ 0,6, tối đa 128 token đầu ra. Batch dùng các seed 0, 1, 19 và 42, mỗi seed 3 lượt.

| Lượt gọi | Output sinh được | Giữ (PASS) | Loại (FAIL) | Lỗi gọi model (ERROR) |
| ---: | ---: | ---: | ---: | ---: |
| 12 | 12 | 5 | 7 | 0 |

Tỷ lệ giữ là 5/12 (41,7%). Hai seed 1 và 42 có cả PASS lẫn FAIL.

[Log gốc](data/batch-01/raw.jsonl) ghi đề, prompt, output nguyên văn và kết quả mỗi lượt. [Mẫu giữ](data/batch-01/kept.jsonl) chứa toàn bộ PASS. [Mẫu loại](data/batch-01/rejected.jsonl) chứa toàn bộ FAIL cùng lý do. Ví dụ ở seed 1 lượt 2, C và D cùng ở khung 1. Ở seed 19 lượt 2, B được xếp vào khung 2 ngoài danh sách cho phép.

## Chạy lại

Yêu cầu Python 3.10 trở lên và Ollama đang chạy local. Chỉ cần Python để lọc lại log và chạy test. [Tài liệu API Ollama](https://docs.ollama.com/api/generate).

```sh
ollama pull qwen2.5:3b
python generate.py run --model qwen2.5:3b --seeds 0 1 19 42 --attempts 3 --out data/batch-new
python generate.py filter data/batch-01/raw.jsonl
python -m unittest discover -s tests -v
```

Lệnh `run` cần một thư mục đầu ra mới và thực hiện cả sinh, chấm, lọc. Lệnh `filter` dùng verdict đã ghi trong log để tạo lại các file lọc và [bảng đếm](data/batch-01/summary.json). `generated = PASS + FAIL` và `calls = generated + ERROR`. Lượt lỗi gọi model được ghi là ERROR trong log, còn nội dung model trả về sai định dạng được chấm FAIL.

**Giới hạn.** Batch chỉ dùng một model và bốn đề nhỏ. Các lượt có thể sinh trùng lịch và được thống kê theo lượt. Cùng seed tái tạo đề, còn output có thể thay đổi khi gọi model lại. Chưa thử model khác hay dùng dữ liệu để huấn luyện. Dùng Codex để hỗ trợ viết environment, runner, kiểm thử và tài liệu.

[Thông tin nhóm](TEAM.md) · [Rubric](RUBRIC.md) · [Guide LAB 19](guide/index.html)
