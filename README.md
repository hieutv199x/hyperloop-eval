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
| `hl-eval grade <task> --repo-dir <repo>` | Có | Chấm nhánh agent viết: chạy test ẩn, so file đã sửa với `gold.diff` |
| `hl-eval collect <story>` | Có | Đọc một thư mục story trong `.us-ready`, ghi `results/live/{story}.json` |
| `hl-eval snapshot <story> --phase <pha> --task <id>` | Có | Chụp checkpoint kèm manifest mã băm |
| `hl-eval report` | Có | Bảng kết quả chấm và bảng số liệu story |
| `hl-eval lint <assets_dir>` | Có | Kích thước, trùng tên skill, lệch mã băm, danh mục mã rule |
| `hl-eval gate-check` | Chưa | Chấm hard gate trên diff cài lỗi |
| `hl-eval run` | Chưa | Replay một pha bằng Kiro headless |

Cách dùng theo thứ tự nằm ở [docs/golden-dataset.md](docs/golden-dataset.md).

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

`grade` và `task` không phụ thuộc các giả định này: chúng chỉ dùng git, `task.yaml` và lệnh test của repo.

`lint` chưa kiểm rule mâu thuẫn và bộ dò platform.

## Test

```bash
python3 -m pytest -q
```
