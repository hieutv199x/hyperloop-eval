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

- [ ] Nhóm A: script hậu kiểm sau pha Xây, mini-spec cho đường lite
- [ ] Nhóm B: mẫu TestSpec có case và seam, khoá mã băm, cập nhật `spec_check.py`
- [ ] Nhóm C: mutation theo case, bằng chứng đỏ trước xanh, ba hướng lỗi, Review kiểm diff của test

## 5. Mở rộng eval

- [ ] Tăng bộ golden lên 20 đến 30 task, 20 đến 30% mới nhất là `holdout`
- [ ] Cài 3 đến 5 lỗi vào `injected-bugs/` của mỗi task
- [ ] Viết lệnh `gate-check` (cần Claude)
- [ ] Thử Kiro CLI headless: hook có chạy không, skill có nạp không
- [ ] Viết lệnh `run` khi headless chạy ổn (cần Claude)

## Câu hỏi còn mở

- [ ] `test-gen-*` có đọc code và diff khi bù test không?
- [ ] Tỷ lệ T0, T1, T2 trong các story đã chạy?
- [ ] Graph trong repo được cập nhật lúc nào so với nhánh feature?
- [ ] DevSpec nháp nằm trong vùng tạm hay giữ trong repo sdd?
- [ ] `platform-index` có được đọc ở pha Xây không, hay chỉ qua `platform-brief.md`?
