# Team

LAB 19 · Dataset từ environment của bạn. Nhóm 1–3 người · 105 phút trong buổi · nộp 12:45–13:00.

Hai phần: **environment** (task + verifier) và **dataset** (sinh → chấm → lọc). Nộp ba thứ: code, dataset, README một trang. Cách chấm: [RUBRIC.md](RUBRIC.md).

## Thông tin nhóm

- Tên nhóm (không dấu, không khoảng trắng): `3guys`
- Lớp: `L3B`
- Nơi nộp (repo, notebook hoặc thư mục; hình thức tự do, miễn người khác mở ra và hiểu được): https://github.com/TrnhThnh/K5-L3B-Track3-DAY19-3guys-SyntheticDatasetLab
- Task nhóm chọn: Xếp lịch học theo khung giờ cho phép và thứ tự tiên quyết.

## Thành viên

Họ tên đầy đủ và MSSV của mọi thành viên. Nhóm một người chỉ điền dòng 1; nhóm hai người để trống dòng 3.

Vai do nhóm tự chia theo hai phần của lab:

- **Environment:** task, `reset` / action / `step`, chỗ model làm việc.
- **Verifier:** code trả PASS hoặc FAIL kèm lý do, và một ca đã thử lừa verifier (kết quả, và cách vá nếu lách được).
- **Dataset và README:** số lượt sinh, số giữ, vài mẫu bị loại kèm lý do, giới hạn còn thiếu.

| STT | Họ và tên | MSSV | Vai |
| --: | --------- | ---- | --- |
|   1 |Trịnh Hưng Thịnh|2A202603907| Environment |
|   2 |Trần Đức Trung|2A202603938| Verifier |
|   3 | Dương Minh Chiến | 2A202603921 | Dataset và README |

## Cá nhân

Thay tiêu đề của mỗi mục bằng họ tên không dấu và MSSV (ví dụ `## NguyenVanAn-20241234`).

## TrinhHungThinh-2A202603907

Sinh đề từ seed và tạo lịch tham chiếu hợp lệ. Prompt chứa các buổi học, khung giờ cho phép và cặp tiên quyết. Environment nhận một lần nộp sau mỗi lần reset. Dùng Codex để hỗ trợ viết và kiểm tra environment.

Bằng chứng ở [env.py](env.py), commit `69f5196`. Dùng `python env.py 19` để xem đề và `python env.py 19 --reference` để xem lịch tham chiếu. Các seed 0, 19 và 42 đã được chấm bằng lịch tham chiếu trong bộ kiểm thử.

## TranDucTrung-2A202603938

Chấm định dạng JSON, ID buổi học, khung giờ cho phép, trùng giờ và thứ tự tiên quyết. Ca kiểm thử có hai khóa `A` bị chấm FAIL với lý do `invalid JSON: duplicate JSON key: A`.

Bằng chứng ở [verifier.py](verifier.py) và [tests/test_verifier.py](tests/test_verifier.py), commit `b4e2316`. Chạy `python -m unittest discover -s tests -v` để kiểm lại.

## DuongMinhChien-2A202603921

Tích hợp Ollama với environment và verifier, lưu log theo lượt và lọc mẫu PASS. Batch thực tế gọi model 12 lần, sinh 12 output, giữ 5 mẫu, loại 7 mẫu và có 0 lỗi gọi model. Các mẫu bị loại có lý do ghi trong log, chẳng hạn trùng giờ hoặc dùng khung giờ ngoài danh sách cho phép. Dùng Codex để hỗ trợ viết runner, kiểm thử và tài liệu.

Bằng chứng ở [generate.py](generate.py), [data/batch-01](data/batch-01) và [README.md](README.md). Chạy `python generate.py filter data/batch-01/raw.jsonl` để đếm lại và xuất bộ dữ liệu từ log.
