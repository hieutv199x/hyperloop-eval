# Eval từng pha

Chạy và chấm riêng một pha của HyperLoop, thay vì chạy trọn một story. Dùng khi bạn sửa một pha và muốn biết pha đó tốt lên hay xấu đi mà không trả chi phí cả luồng.

Điều kiện: task đã dựng theo phần 1 của [golden-dataset.md](golden-dataset.md).

| Pha | Bắt đầu từ | Chấm bằng | Tự động |
| --- | --- | --- | --- |
| Hiểu | `inputs/us.md` | Tier, câu hỏi agent đặt ra | Chưa, chấm tay |
| Đặc tả | Checkpoint `after-understand` | So DevSpec với `inputs/devspec.md` | Chưa, chấm tay |
| Xây | `inputs/devspec.md` hoặc checkpoint `after-specify` | Test ẩn, so file với `gold.diff`, test do agent viết | Có, `hl-eval grade --agent-tests` |
| Kiểm chứng | Trạng thái đúng cộng một diff cài lỗi | Lệnh gate có bắt lỗi không | Có cho gate bằng script, `hl-eval gate-check`. Phần review của agent vẫn ghi tay |

"Tự động" ở đây là phần chấm. Phần chạy agent cho một pha vẫn làm tay trong Kiro IDE; lệnh `run` chờ kiểm Kiro CLI headless.

## Sửa một skill thì chạy lại gì

```bash
hl-eval affected skills/tdd/SKILL.md
```

Hoặc lấy danh sách file đã sửa từ git của gói skill:

```bash
hl-eval affected --git main --pack /đường/dẫn/hyperloop-power
```

Lệnh in ra pha cần chạy lại, bắt đầu từ đâu, chấm bằng lệnh nào, và task nào đã có đủ checkpoint hoặc input cho pha đó. File skill không có trong bảng `stage_map` của config được coi là platform skill, tức pha Xây. Sửa `steering/core.md` chạm mọi pha, lệnh sẽ báo cần chạy trọn luồng.

## Chuẩn bị chung

1. Một bản clone riêng của repo service, checkout `base_sha` của task.
2. Chạy trọn task một lần theo phần 2 của golden-dataset.md, chụp checkpoint ở cuối mỗi pha:

   ```bash
   hl-eval snapshot PROJ-123 --phase after-understand --task TRF-0001
   ```

   Các giá trị `--phase`: `after-understand`, `after-specify`, `after-build`, `after-verify`.
3. Khi cần chạy lại từ một pha, chép checkpoint vào thư mục story:

   ```bash
   hl-eval restore TRF-0001 --phase after-specify --story PROJ-123
   ```

   Lệnh kiểm mã băm của checkpoint trước khi chép. Nếu thư mục story đã có nội dung, lệnh từ chối; thêm `--force` để thay, và chỉ thay được thư mục nằm dưới `us_ready_root`. Chỉ dùng `--force` khi story đó là bản chạy eval, không phải story đang làm thật.

Chưa kiểm được HyperLoop có chạy tiếp từ một thư mục `.us-ready` chép vào hay không. Thử với một task trước: nếu nó chạy lại từ đầu, ghi lại nó dựa vào cái gì để biết pha hiện tại (marker trong `.track`, trạng thái trong Kiro) rồi báo để chỉnh `snapshot`.

## Pha Hiểu

1. Thư mục story trống, repo ở `base_sha`. Chạy HyperLoop với `inputs/us.md`, dừng khi nó hỏi xong và đề xuất tier.
2. Lấy tier nó ghi:

   ```bash
   hl-eval collect PROJ-123
   ```

3. Chấm tay, ghi vào bảng ở cuối file này:
   - Tier có khớp `tier` trong `task.yaml` không.
   - Trong các câu hỏi ở `answers.json` (những điểm người làm story thật đã phải trả lời), agent hỏi được mấy câu.
   - Agent hỏi mấy câu thừa, tức câu mà US hoặc code đã trả lời.

## Pha Đặc tả

1. Chép checkpoint `after-understand` vào, chạy pha Đặc tả, trả lời theo `answers.json`.
2. So DevSpec agent viết với `inputs/devspec.md` theo bốn mục, mỗi mục đạt hoặc không:
   - Đủ các API, bảng, sự kiện mà bản đã duyệt có.
   - Change list khớp các file trong `gold.diff` (xem tên file bằng `grep '^diff --git' gold.diff`).
   - Các điều kiện biên và mã lỗi trong bản đã duyệt đều có mặt.
   - Không thêm phạm vi ngoài US.

Người chấm pha này được đọc `gold.diff`; agent thì không.

## Pha Xây

1. Chép checkpoint `after-specify` vào, hoặc thư mục story trống và đưa `inputs/devspec.md` làm đề bài.
2. Chạy pha Xây, dừng trước pha Kiểm chứng. Commit cục bộ, không push. Ghi lại số token và số phút của lượt chạy.
3. Chấm, mỗi phiên bản luồng một thư mục kết quả:

   ```bash
   hl-eval grade TRF-0001 --repo-dir /đường/dẫn/clone/transfer-service --story PROJ-123 --agent-tests --tokens 412000 --minutes 18 --pack /đường/dẫn/hyperloop-power --out results/baseline
   ```

`--agent-tests` lấy các file test agent đã thêm hoặc sửa, chạy chúng ở hai nơi và cho một kết luận:

| Kết luận | Nghĩa |
| --- | --- |
| `ok` | Đỏ trên code trước thay đổi, xanh trên code đúng (`gold.diff`) |
| `vacuous` | Xanh cả trên code trước thay đổi: test không kiểm thay đổi này |
| `coupled` | Đỏ trên code đúng: test bám vào cách cài của riêng agent |
| `red-only` | `gold.diff` không áp được nên chỉ biết test đỏ trên code cũ |
| `none` | Agent không thêm hoặc sửa file test nào |

File nào là test được nhận theo `test_dirs` và `test_globs` trong config. Lệnh test là `test_cmd` của task, chạy cả bộ test của repo; nếu repo có test hỏng sẵn ở `base_sha` thì kết luận `ok` sẽ không ra, khi đó truyền `--test-cmd` chỉ chạy các test liên quan.

Bắt đầu từ `inputs/devspec.md` đo pha Xây trên đề bài chuẩn. Bắt đầu từ checkpoint đo pha Xây trên DevSpec do chính agent viết. Giữ một cách cho cả đường cơ sở lẫn các lần đo sau; hai cách không so được với nhau.

## Pha Kiểm chứng

Không cần agent viết code, nên rẻ nhất. Phần gate bằng script chấm tự động, không tốn token:

```bash
hl-eval gate-check TRF-0001 --repo-dir /đường/dẫn/clone/transfer-service --gate-cmd "./scripts/hard-gate.sh" --out results/baseline
```

Lệnh tạo trạng thái đúng (`base_sha` cộng `gold.diff`) trong một worktree tạm, chép test ẩn vào, chạy lệnh gate một lần để chắc nó xanh trên code đúng, rồi áp từng diff trong `injected-bugs/` và chạy lại. Lỗi được tính là bị bắt khi lệnh gate thoát khác 0. Bỏ `--gate-cmd` thì dùng `gate_cmd`, rồi `test_cmd`, trong `task.yaml`.

Thêm `--agent-ref <nhánh agent>` để thay test ẩn bằng test do agent viết ở nhánh đó: số lỗi bị bắt khi ấy đo sức bắt lỗi của bộ test agent viết, là số đo trực tiếp cho thay đổi ở skill `tdd` hoặc platform skill.

Tên lệnh `./scripts/hard-gate.sh` là ví dụ; chưa biết lệnh gate thật của HyperLoop gọi thế nào ngoài Kiro.

Phần review của agent (reviewer có thấy lỗi không) vẫn chạy và ghi tay:

1. Trong bản clone, tạo trạng thái đúng:

   ```bash
   git checkout -B eval-verify <base_sha> && git apply /đường/dẫn/tasks/TRF-0001/gold.diff && git add -A && git commit -qm "gold"
   ```

2. Chạy pha Kiểm chứng trên trạng thái này. Nó phải PASS; nếu không, hard gate đang báo sai trên code đúng, ghi lại.
3. Với từng file trong `injected-bugs/`: áp diff, commit, chạy pha Kiểm chứng, ghi nó bắt hay bỏ sót và bắt ở tầng nào, rồi `git reset --hard HEAD~1` để về trạng thái đúng.

Cách tạo diff cài lỗi nằm ở phần 3 của golden-dataset.md. Diff cài lỗi phải áp được lên trạng thái đúng, tức tạo bằng `git diff` giữa commit đúng và commit có lỗi.

## So trước và sau: lợi ích và chi phí

Chấm đường cơ sở vào `results/baseline`, chấm lại sau khi sửa skill vào `results/<tên thay đổi>`, rồi:

```bash
hl-eval compare results/baseline results/tdd-v2
```

Kết quả có ba phần:

- Lợi ích: theo từng task, tỷ lệ lượt qua test ẩn, tỷ lệ lượt test của agent đạt `ok`, số lỗi cài bị bắt; mỗi dòng ghi tốt lên, xấu đi hoặc như cũ.
- Chi phí, trung bình trên các task có ở cả hai bên: token mỗi lượt, phút mỗi lượt, số lần chạy gate, số dòng đã sửa, kích thước gói skill.
- Kết luận một dòng, ví dụ "được lợi nhưng tốn hơn", "kết quả như cũ mà tốn hơn, không giữ thay đổi", "kết quả như cũ mà rẻ hơn, giữ".

Về chi phí:

- Token và phút do bạn đọc từ Kiro rồi truyền qua `--tokens`, `--minutes`; công cụ chưa tự đọc được. Thiếu cả hai thì phần chi phí ghi "unknown" và kết luận nói rõ là chưa cân được.
- Số lần chạy gate lấy từ `collect` khi có `--story`. Số dòng đã sửa lấy từ git. Kích thước gói lấy từ `--pack`.
- Chênh dưới 5% được coi là không đổi.
- Chi phí của chính việc eval (số lượt phải chạy lại) nằm ở kết quả `affected`: số pha nhân số task.

Kết luận chỉ là gợi ý khi dưới 5 task hoặc mỗi task một lượt; lệnh tự ghi dòng cảnh báo đó.

## Ghi kết quả chấm tay

Một dòng mỗi lượt, lưu trong `results/manual.md` (thư mục `results/` không được commit vào repo này):

```
| Ngày | Task | Pha | Phiên bản luồng | Kết quả | Ghi chú |
| 05/12 | TRF-0001 | Hiểu | hiện tại | tier đúng, hỏi 2/3, thừa 1 | |
| 05/12 | TRF-0001 | Kiểm chứng | hiện tại | bắt 3/5 | sót 04, 05 |
```

Chỉ pha Hiểu, pha Đặc tả và phần review của pha Kiểm chứng còn ghi tay. Cột "Phiên bản luồng" ghi commit của bộ skill, hoặc tên nhóm thay đổi (A, B, C trong `TODO.md`).

## Giới hạn

- Điểm từng pha không thay cho chạy trọn luồng. Lỗi ở chỗ ghép hai pha chỉ lộ khi chạy trọn; chạy trọn cả bộ trước mỗi lần phát hành.
- Một lượt mỗi task chưa nói được độ ổn định. Chênh một task trên năm không đủ để kết luận.
- Phần chấm tay phụ thuộc người chấm. Giữ cùng một người và cùng các mục chấm giữa đường cơ sở và lần đo sau.
