# hl-eval

Công cụ eval cho việc phát triển HyperLoop. Thiết kế nằm ở phần Eval của tài liệu "HyperLoop: hướng dẫn luồng dev và test".

## Cài đặt

```bash
python3 -m pip install -e .
```

Hoặc chạy thẳng không cần cài: `python3 -m hl_eval <lệnh>`.

## Lệnh

| Lệnh | Trạng thái | Làm gì |
| --- | --- | --- |
| `hl-eval task new` / `task validate` | Có | Tạo khung và kiểm bộ task golden |
| `hl-eval grade <task> --repo-dir <repo>` | Có | Chấm nhánh agent viết: chạy test ẩn, so file đã sửa với `gold.diff`. `--agent-tests` chấm thêm test do agent viết; `--tokens`, `--minutes`, `--pack` ghi chi phí |
| `hl-eval gate-check <task> --repo-dir <repo>` | Có | Áp từng diff trong `injected-bugs/` lên code đúng, chạy lệnh gate, đếm lỗi bị bắt. Không gọi model |
| `hl-eval affected <file...>` | Có | File skill hoặc steering vừa sửa thuộc pha nào, task nào đủ điều kiện chạy lại |
| `hl-eval restore <task> --phase <pha> --story <khoá>` | Có | Chép checkpoint vào thư mục story để chạy lại một pha |
| `hl-eval compare <trước> <sau>` | Có | So hai thư mục kết quả: lợi ích, chi phí, và một dòng kết luận |
| `hl-eval collect <story>` | Có | Đọc một thư mục story trong `.us-ready`, ghi `results/live/{story}.json` |
| `hl-eval snapshot <story> --phase <pha> --task <id>` | Có | Chụp checkpoint kèm manifest mã băm |
| `hl-eval report` | Có | Bảng kết quả chấm và bảng số liệu story |
| `hl-eval lint <assets_dir>` | Có | Kích thước, trùng tên skill, lệch mã băm, danh mục mã rule |
| `hl-eval run` | Chưa | Replay một pha bằng Kiro headless; chờ kiểm Kiro CLI headless |

Cách dùng theo thứ tự nằm ở [docs/golden-dataset.md](docs/golden-dataset.md). Cách chạy và chấm riêng một pha nằm ở [docs/stage-eval.md](docs/stage-eval.md).

## Thư mục `.us-ready` global

`collect`, `snapshot` và `grade --story` nhận đường dẫn, hoặc một khoá story. Khoá được tìm dưới `us_ready_root`, mặc định `~/.us-ready`:

```bash
hl-eval collect PROJ-123
```

```bash
hl-eval collect myproject/PROJ-123
```

Đổi thư mục gốc trong `hl-eval.config.json`: `{"us_ready_root": "/đường/dẫn/khác"}`.

## Định dạng đang giả định

Khung này được viết khi chưa đọc mã nguồn HyperLoop. Mọi giả định về tên file, tên marker và tên trường trong `.us-ready` nằm trong [hl_eval/config.py](hl_eval/config.py), các chỗ đoán có ghi `ASSUMED`. Sửa bằng cách tạo `hl-eval.config.json` ở thư mục chạy lệnh, chỉ cần ghi phần khác mặc định:

```json
{
  "phase_markers": {"build": ["at-code-done-transfer-service"]},
  "files": {"review": "review-result.json"},
  "fields": {"attempts": "runs.count"}
}
```

`collect` không dừng khi thiếu nguồn: trường tương ứng là `null` và tên file được liệt kê trong `missing_sources`.

`grade`, `gate-check`, `compare` và `task` không phụ thuộc các giả định này: chúng chỉ dùng git, `task.yaml` và lệnh test của repo. `affected` dùng bảng `stage_map` trong config; bảng mặc định theo tên skill của gói `hyperloop-power`, sửa lại nếu tên skill đang dùng khác.

`lint` chưa kiểm rule mâu thuẫn và bộ dò platform.

## Test

```bash
python3 -m pytest -q
```
