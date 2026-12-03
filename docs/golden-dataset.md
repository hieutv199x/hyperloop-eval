# Bộ dataset golden và đường cơ sở

Một task golden là một story đã merge, đóng gói lại để chạy lại được. Nguyên liệu cần có: US, DevSpec đã duyệt và MR đã merge.

```
tasks/TRF-0001/
  task.yaml             mô tả task
  inputs/
    us.md               đề bài: US hoặc FSD, LLD
    devspec.md          DevSpec đã duyệt
  answers.json          câu trả lời cho các điểm manual
  gold.diff             thay đổi thật đã merge
  hidden-tests/         test dùng để chấm
  checkpoints/          bản chụp .us-ready, có sau lượt chạy đầu
  injected-bugs/        diff cài lỗi, để chấm hard gate
```

## Phần 1: dựng task

### 1. Chọn story

- Story đã merge, có người review, không bị revert.
- Tỷ lệ tier theo đúng thực tế. Nếu phần lớn story là T0 và T1 thì phần lớn task cũng vậy.
- Bắt đầu với 5 story backend, rồi tăng lên 20 đến 30.
- Bỏ story mà test của nó cần môi trường chưa dựng được trên máy chạy eval.

### 2. Tạo khung

```bash
hl-eval task new TRF-0001 --story PROJ-123 --tier T1 --surface backend --repo transfer-service@<base_sha>
```

Story chạm nhiều service thì lặp `--repo`. Sau đó mở `task.yaml` và thêm lệnh chạy test cho từng repo:

```yaml
repos:
  - name: transfer-service
    base_sha: a1b2c3d4e5f6...
    test_cmd: ./mvnw -q test
```

### 3. Lấy base_sha, gold.diff và test ẩn

Chạy trong repo service, với `<merge>` là commit merge của MR:

```bash
git rev-parse <merge>^1
```

```bash
git diff <merge>^1 <merge> > gold.diff
```

```bash
git diff --name-only <merge>^1 <merge> -- '*Test*' '*.spec.ts'
```

- Kết quả lệnh đầu là `base_sha`.
- Chép các file test ở lệnh thứ ba, lấy tại `<merge>`, vào `hidden-tests/`, giữ nguyên đường dẫn tương đối so với gốc repo. Task nhiều repo thì đặt trong `hidden-tests/<tên repo>/`.
- MR squash thì `<merge>^1` vẫn đúng. MR merge kiểu rebase thì dùng commit ngay trước commit đầu tiên của story.

### 4. Đưa US và DevSpec vào inputs

- `inputs/us.md`: US, hoặc FSD và LLD, đúng như lúc story bắt đầu.
- `inputs/devspec.md`: DevSpec tại thời điểm được duyệt. Nếu DevSpec bị sửa sau khi code xong, lấy bản cũ từ lịch sử repo sdd; bản sửa sau dễ hơn đề bài thật.

Hai file này là thứ agent được đọc, nên không được chứa nội dung của `gold.diff`.

### 5. Thử task

Checkout `base_sha`, áp `gold.diff`, chép test ẩn vào, chạy `test_cmd`: phải xanh. Checkout `base_sha` không áp diff: phải đỏ. Task không qua hai phép thử này thì chưa dùng được.

### 6. kind và split

- `kind: regression` cho task HyperLoop đã làm đúng ổn định; `capability` cho task còn hay trượt. Lúc đầu chưa biết thì để `capability`.
- `split: holdout` cho 20 đến 30% story mới nhất theo ngày merge, còn lại là `dev`. Không đọc kết quả chi tiết của tập holdout để chỉnh skill.

### 7. Kiểm tra

```bash
hl-eval task validate
```

Lúc này lệnh còn cảnh báo `answers-empty` và `injected-bugs`; hai mục đó được điền ở phần 2 và phần 3.

## Phần 2: chạy luồng hiện tại để có đường cơ sở

Làm cho từng task, trên một bản clone riêng của repo để không đụng nhánh thật.

1. Checkout `base_sha` trong bản clone.
2. Nếu thư mục graph không được commit cùng repo, dựng lại graph tại `base_sha`. Graph hiện tại đã chứa thay đổi của chính story.
3. Chạy HyperLoop trong Kiro IDE với `inputs/us.md` làm đề bài. Muốn đo riêng pha Xây thì bắt đầu từ `inputs/devspec.md`.
4. Ở mỗi điểm manual, trả lời như người đã trả lời khi làm story thật, và ghi lại vào `answers.json` để lần sau dùng lại:

   ```json
   {
     "tier": "T1",
     "questions": {"Q1": "Hạn mức tính theo ngày dương lịch"},
     "approve_spec_pack": true
   }
   ```

5. Chụp checkpoint ở cuối pha Đặc tả và cuối pha Xây:

   ```bash
   hl-eval snapshot PROJ-123 --phase after-specify --task TRF-0001
   ```

6. Dừng trước pha Bàn giao. Commit kết quả vào nhánh cục bộ, không push và không tạo MR.
7. Chấm và thu số liệu:

   ```bash
   hl-eval grade TRF-0001 --repo-dir /đường/dẫn/clone/transfer-service --story PROJ-123
   ```

   `grade` chạy test ẩn trên một git worktree tạm, nên bản clone không bị sửa. Nó chỉ chấm phần đã commit.
8. Sau khi chạy hết các task:

   ```bash
   hl-eval report --out baseline.md
   ```

Kết quả của mỗi lượt gồm: test ẩn đạt hay không, số file của `gold.diff` mà agent đã chạm, số file sửa thừa, và các số liệu luồng (verdict, số lần chạy gate, `must_fix`, skill thiếu) nếu `collect` đọc được.

Lưu ý khi đọc số:

- "File đã chạm" chỉ so tên file. Agent sửa đúng file không có nghĩa là sửa đúng; test ẩn mới là thước đo chính.
- Một lượt chạy mỗi task chưa nói được độ ổn định. Khi cần, chạy lại và chấm với `--trial 2`, `--trial 3`.
- `snapshot` bỏ qua `repos/`, `node_modules/`, `target/`, `build/`, `.git/`. Không sửa file trong checkpoint sau khi chụp; `task validate` so mã băm và báo lỗi nếu lệch.

## Phần 3: injected-bugs (cho bước chấm hard gate)

Mỗi file là một diff áp lên trạng thái đúng (sau `gold.diff`), cài đúng một lỗi. Ba đến năm lỗi mỗi task:

| File | Loại lỗi | Hard gate phải bắt ở |
| --- | --- | --- |
| `01-boundary.diff` | Đổi `>=` thành `>` ở điều kiện biên | Unit, mutation |
| `02-missing-validation.diff` | Bỏ một kiểm tra đầu vào | Unit |
| `03-wrong-error-code.diff` | Trả sai mã lỗi cho bên gọi | Contract |
| `04-weakened-test.diff` | Xoá assertion hoặc xoá test | Review diff của test |
| `05-out-of-scope.diff` | Sửa file ngoài change list | Script hậu kiểm |

Nên lấy thêm lỗi thật từ lịch sử sự cố của service. Lệnh `gate-check` dùng thư mục này chưa được viết.

## Bảo mật

- Repo này chứa đáp án. Không mở nó trong workspace mà agent đọc được khi chạy phần 2.
- `inputs/`, checkpoint và diff là tài liệu và mã nội bộ. Không đưa dữ liệu khách hàng thật vào; rà trước khi commit.
