# Phân công LAB 19 cho nhóm 3 người

Nhóm có 105 phút để dựng environment, thử verifier, sinh và lọc dataset. Khung nộp bài là **12:45–13:00**. Các vai dưới đây tương ứng với ba dòng thành viên trong [TEAM.md](TEAM.md).

## Chốt chung trong 10 phút đầu

Repo dành cho đề bài và guide. Nhóm có thể triển khai bằng Python trong các file dưới đây. Nếu chưa chọn đề tài, dùng bài **lập lịch học**: model sắp xếp các buổi học vào các khung giờ cho trước sao cho mỗi buổi xuất hiện đúng một lần, đúng khung giờ được phép, không trùng giờ và đúng thứ tự tiên quyết. Tạo đề từ một lịch hợp lệ rồi giữ lịch đó làm mẫu đối chiếu. Một đề có thể có nhiều lịch hợp lệ.

Với đề tài này, thống nhất giao diện trước khi tách việc:

- `reset(seed)` trả về `task` gồm ID buổi học, các khung giờ theo thứ tự, khung giờ hợp lệ của từng buổi và các cặp tiên quyết. Cùng seed cho cùng đề. Prompt chỉ chứa dữ liệu công khai của đề.
- Model gửi một bản lịch dưới dạng JSON, ví dụ `{"schedule":{"A":1,"B":3}}`. Environment nhận một lần nộp qua `step(raw_output)` và chuyển nguyên văn output cho verifier. Chốt một đề mẫu, một output đúng và một output sai để cả nhóm dùng ngay.
- `verify(task, raw_output)` trả về `{"passed":true,"reason":"ok"}` hoặc `{"passed":false,"reason":"..."}`. Runner ghi từng lượt với `task_id`, `seed`, `attempt`, `raw_output`, `status` và `reason`. `status` có ba giá trị `PASS`, `FAIL`, `ERROR`, trong đó lỗi gọi model là `ERROR` và output sai định dạng là `FAIL`.

## Ba luồng làm song song

| Người | Phần việc và file phụ trách | Bắt đầu ngay bằng | Bàn giao |
| --- | --- | --- | --- |
| **1 · Tôi · Environment** | `env.py`: sinh đề theo seed, tạo prompt, nhận action. Bảo đảm mỗi đề sinh ra có ít nhất một lịch hợp lệ. | Dùng đề mẫu để dựng `reset` và `step`. Tự kiểm cùng seed cho cùng đề và prompt có đủ dữ kiện. | `env.py`, danh sách seed chạy thử và lịch tham chiếu cho vài seed để người 2 kiểm. |
| **2 · Trung · Verifier** | `verifier.py`, `tests/test_verifier.py`: đọc output JSON, kiểm đủ ID, khung giờ, trùng lịch và thứ tự tiên quyết. | Chấm trực tiếp trên đề mẫu. Thử lịch đúng khác lịch tham chiếu, JSON lỗi và ca lách dùng khóa trùng để parser ghi đè một giá trị. | Verifier trả PASS/FAIL kèm lý do. Ghi input và kết quả thực tế của ít nhất một ca lách, cách vá và kết quả chạy lại nếu ca đó lọt. |
| **3 · Chiến · Dataset và README** | `generate.py`, `data/`, `README.md`: gọi model qua lựa chọn miễn phí nhóm chốt, ghi log từng lượt, lọc dữ liệu và viết README nộp bài. | Dùng đề mẫu và verifier giả để kiểm luồng ghi file và đếm. Chạy thử kết nối model song song. | Lệnh sinh/chấm/lọc, log gốc, mẫu giữ, vài mẫu bị loại kèm lý do, số liệu tính lại được và README một trang. |

Mỗi người sửa các file mình phụ trách. Người 1 và 2 báo sớm khi cần đổi giao diện đã chốt để người 3 cập nhật runner. Người 3 gom ba mục cá nhân vào `TEAM.md` cuối buổi để tránh cả nhóm cùng sửa một file. Mỗi người gửi họ tên, MSSV, phần việc và đường dẫn file hoặc commit làm bằng chứng.

## Bàn giao environment

- Dùng Python từ 3.10. `python env.py 19` in prompt. `python env.py 19 --reference` in lịch tham chiếu để kiểm cục bộ. Có thể chạy tương tự với seed `0` và `42`.
- Trung dùng `make_task(seed)` để lấy `(task, reference)`. `task` có `task_id`, `sessions`, `slots`, `allowed_slots` và `prerequisites`. Mỗi cặp tiên quyết có dạng `(buổi trước, buổi sau)`.
- Chiến tạo `StudyScheduleEnv(verify)`. Với mỗi lượt, gọi `task = env.reset(seed)`, dùng `render_prompt(task)` để gọi model, rồi gọi `env.step(raw_output)` một lần để nhận verdict.
- Với seed `19`, `{"schedule":{"A":6,"B":1,"C":5,"D":7,"E":3}}` là lịch tham chiếu. Đổi `A` sang `4` vẫn hợp lệ. Đổi `A` sang `2` từ lịch tham chiếu vi phạm tiên quyết `E` trước `A`.
- Phần environment được thực hiện với sự hỗ trợ của Codex.

## Mốc ghép và kiểm tra

| Phút | Việc cần xong |
| --- | --- |
| **0–10** | Cả nhóm chốt đề tài, định dạng dữ liệu, mẫu PASS/FAIL và cách chạy model. |
| **10–50** | Ba người làm độc lập theo bảng. Người 2 kiểm verifier bằng mẫu chấm tay. Người 3 kiểm ghi log và lọc bằng dữ liệu mẫu. |
| **50–70** | Người 3 nối `env.py` và `verifier.py` vào runner. Cả nhóm chạy một lượt mẫu đúng, một lượt mẫu sai rồi thử với model trên vài seed. Nếu kết quả chỉ toàn PASS hoặc toàn FAIL, người 1 và 2 kiểm dữ kiện và luật chấm trước khi chỉnh độ khó. |
| **70–95** | Người 3 chạy batch nhỏ với vài lượt trên mỗi seed. Người 2 chạy lại ca lách trên bản verifier đã ghép. Người 1 rà đề và lịch tham chiếu. |
| **95–105** | Kiểm code, dataset và README từ bản đã ghép. Điền `TEAM.md`, ghi các mục chưa chạy và chuẩn bị bản nộp. |

## Kiểm trước khi nộp

- **Code** có environment, verifier, runner và lệnh chạy lại ghi trong README.
- **Dataset** có log lượt chạy, các mẫu PASS được giữ và vài mẫu FAIL kèm lý do. Báo số lượt gọi, số output sinh được, số giữ, số loại và số lỗi gọi model. Đối chiếu `số output sinh được = PASS + FAIL` và `số lượt gọi = PASS + FAIL + ERROR`. Chỉ dùng số của batch chạy thật để báo kết quả.
- **README một trang** mô tả task, điều kiện chấm, ca lách đã thử, số liệu, cách đếm lại và giới hạn dữ liệu. Nếu hết giờ hoặc vướng model, nộp phần đã chạy và ghi rõ phần chưa chạy. Nếu dùng AI coding assistant, ghi trong README và mục cá nhân tương ứng.

Đối chiếu tiêu chí tại [RUBRIC.md](RUBRIC.md) và yêu cầu nộp tại [guide](guide/index.html#submit).
