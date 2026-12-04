# Việc cần làm

Ghi ngày 03/12/2026. Thứ tự từ trên xuống; chi tiết từng bước ở [docs/golden-dataset.md](docs/golden-dataset.md).

## 1. Dựng 5 task golden đầu tiên

- [ ] Chọn 5 story backend đã merge, có đủ US, DevSpec và MR
- [ ] Với mỗi story: `hl-eval task new`, điền `base_sha` và `test_cmd` trong `task.yaml`
- [ ] Lấy `gold.diff` và chép test của MR vào `hidden-tests/`
- [ ] Chép US vào `inputs/us.md`, DevSpec bản lúc duyệt vào `inputs/devspec.md`
- [ ] Thử từng task: áp `gold.diff` thì test ẩn xanh, không áp thì đỏ
- [ ] `hl-eval task validate` không còn lỗi

## 2. Đường cơ sở trên luồng hiện tại

- [ ] Tạo bản clone riêng cho mỗi repo, checkout `base_sha`
- [ ] Dựng lại graph tại `base_sha` nếu thư mục graph không được commit cùng repo
- [ ] Chạy HyperLoop trong Kiro IDE từ `inputs/us.md`; ghi câu trả lời vào `answers.json`
- [ ] `hl-eval snapshot` ở cuối pha Đặc tả và cuối pha Xây
- [ ] Dừng trước pha Bàn giao: commit cục bộ, không push, không tạo MR
- [ ] `hl-eval grade <task> --repo-dir <clone> --story <KEY>`
- [ ] `hl-eval report --out baseline.md`, giữ file này để so về sau
- [ ] Sửa `hl-eval.config.json` theo `missing_sources` và các trường `null` trong kết quả `collect`

## 3. Thay đổi an toàn, làm song song với mục 1 và 2

- [ ] `hl-eval lint <kiro-assets> --write-lock`, commit `skills.lock.json`
- [ ] `git-prep.sh --here`: trả `refused` khi đang đứng trên một `feature/*` khác
- [ ] DEGRADED hiện rõ trong report và verdict
- [ ] Chuyển `.us-ready` sang thư mục global `~/.us-ready/{dự án}/{story}`

## 4. Sửa luồng, mỗi nhóm một lần, đo lại sau mỗi nhóm

Mỗi nhóm chỉ cần đường cơ sở của pha nó chạm, đo theo [docs/stage-eval.md](docs/stage-eval.md). Không cần chờ xong cả mục 2.

- [ ] Đường cơ sở pha Xây: 5 task, chạy từ `inputs/devspec.md`, `hl-eval grade --agent-tests --tokens --minutes --out results/baseline`
- [ ] Sau mỗi nhóm: chấm vào `results/<nhóm>`, `hl-eval compare results/baseline results/<nhóm>` để xem lợi ích so với chi phí
- [ ] Nhóm A: script hậu kiểm sau pha Xây, mini-spec cho đường lite. Đo lại pha Xây
- [ ] Đường cơ sở pha Đặc tả: 5 task, chấm tay theo bốn mục
- [ ] Nhóm B: mẫu TestSpec có case và seam, khoá mã băm, cập nhật `spec_check.py`. Đo lại pha Đặc tả và pha Xây
- [ ] Cài 3 đến 5 lỗi vào `injected-bugs/` của 5 task, đo đường cơ sở pha Kiểm chứng bằng `hl-eval gate-check`
- [ ] Tìm lệnh gọi hard gate ngoài Kiro, ghi vào `gate_cmd` trong `task.yaml`
- [ ] Nhóm C: mutation theo case, bằng chứng đỏ trước xanh, ba hướng lỗi, Review kiểm diff của test. Đo lại pha Kiểm chứng
- [ ] Sau cả ba nhóm: chạy trọn 5 task, so với `baseline.md` của mục 2

## 5. Mở rộng eval

- [ ] Tăng bộ golden lên 20 đến 30 task, 20 đến 30% mới nhất là `holdout`
- [ ] Cài 3 đến 5 lỗi vào `injected-bugs/` của các task còn lại
- [x] Lệnh `gate-check`, `restore`, `affected`, `compare`, `grade --agent-tests` (04/12)
- [ ] Sửa `stage_map` trong config theo tên skill thật của HyperLoop
- [ ] Tìm cách lấy số token của một lượt Kiro để khỏi nhập tay `--tokens`
- [ ] Thử Kiro CLI headless: hook có chạy không, skill có nạp không
- [ ] Viết lệnh `run` khi headless chạy ổn (cần Claude)

## 6. Gói hyperloop-power (bản nháp)

Steering của chain và general skill nằm ở [hyperloop-power/](hyperloop-power/README.md).

- [ ] So từng file với steering và skill HyperLoop đang dùng; giữ phần nào, thay phần nào
- [ ] Sửa hai chỗ `ASSUMED`: tiêu chí tier, cấu trúc `plan.json`
- [ ] Điền các điểm nạp platform theo [hyperloop-power/TODO-PLATFORM.md](hyperloop-power/TODO-PLATFORM.md)
- [ ] Viết hai script `TODO(script)`: runner ghi bằng chứng, hậu kiểm sau pha Xây
- [ ] Cài thử trong Kiro IDE bằng Add Custom Power, chạy một story lite
- [ ] Đo bằng eval từng pha trước khi thay gói đang dùng

## Câu hỏi còn mở

- [ ] `test-gen-*` có đọc code và diff khi bù test không?
- [ ] Tỷ lệ T0, T1, T2 trong các story đã chạy?
- [ ] Graph trong repo được cập nhật lúc nào so với nhánh feature?
- [ ] DevSpec nháp nằm trong vùng tạm hay giữ trong repo sdd?
- [ ] `platform-index` có được đọc ở pha Xây không, hay chỉ qua `platform-brief.md`?
