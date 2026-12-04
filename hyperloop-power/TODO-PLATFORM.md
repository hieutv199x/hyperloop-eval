# Chỗ cần nạp platform skill và steering platform

Gói này chỉ chứa quy trình. Mỗi chỗ cần nội dung platform được đánh dấu `<!-- TODO(platform): ... -->` ngay tại vị trí nạp. Lệnh sau cho file và số dòng hiện tại:

```bash
grep -rn "TODO(platform)\|TODO(script)\|ASSUMED:" dev.kiro skills
```

## Theo pha

| Pha | File | Cần nạp hoặc cần điền |
| --- | --- | --- |
| Mọi pha | `dev.kiro/steering/core.md` | Thứ tự ưu tiên khi chuẩn mâu thuẫn: thay tên lớp bằng file hoặc gói thật (stack rules, EPS/SEC, system card) |
| Mọi pha | `dev.kiro/steering/core.md` | `HL-CORE-10`: chuẩn platform có bắt buộc tài liệu API trong code không, và cú pháp directive của từng stack để script hậu kiểm bỏ qua |
| 1 Triage | `dev.kiro/steering/chain-triage.md` | Bộ dò platform theo `gates/stage-gates.json`, ghi platform và surface vào `complexity.json` |
| 1 Align | `dev.kiro/steering/chain-align.md` | Nạp golden path (`platform-index`) |
| 1 Design | `dev.kiro/steering/chain-align.md` | Skill `ui-design`, công cụ Figma, gói mobile, sub-agent trích design |
| 2 DevSpec | `dev.kiro/steering/chain-devspec-gitprep.md` | Nạp golden path cho các quyết định platform (PD-xx) |
| 2 DevSpec | `skills/generate-devspec/references/seams.md` | Seam chuẩn của platform và tầng mà quy ước của nó đặt test |
| 2 DevSpec | `skills/generate-devspec/SKILL.md` | Luật golden path nào áp dụng, ngoại lệ nào đã được duyệt |
| 2 Plan | `dev.kiro/steering/chain-devspec-gitprep.md` | Chọn skill stack (general, platform, add-on), định tuyến ref theo từ khoá, viết `platform-brief.md` |
| 2 Plan | `skills/implement/references/planning.md` | Điền `skills` và `refs` trong `plan.json` |
| 3 Mở session | `dev.kiro/steering/chain-run.md` | Nạp skill stack theo `plan.json`, kiểm mã băm từng skill |
| 3 Mở session | `dev.kiro/steering/chain-run.md` | Đọc `platform-brief.md` |
| 3 Mở session | `dev.kiro/steering/chain-run.md` | Skill giao diện cho web và mobile |
| 3 Xây | `dev.kiro/steering/chain-code-test.md` | Cách viết test của stack, lệnh chạy bộ test nhanh, lệnh mutation |
| 3 Xây | `skills/tdd/SKILL.md` | Test runner, cách gắn case ID, fixture, test ở seam HTTP và message |
| 3 Xây | `skills/tdd/references/mocking.md` | Công cụ stub, container cho broker và database, quy định của đội |
| 3 Xây, 4 | `skills/delegate/references/test-gen-brief.md` | Agent `test-gen-*` nào cho platform nào, Authority files, công cụ test contract và test luồng |
| 4 Hard gate | `dev.kiro/steering/chain-review.md` | Công cụ từng tầng theo stack, ngưỡng, tầng nào chặn và tầng nào chỉ cảnh báo |
| 4 Review | `dev.kiro/steering/chain-review.md` | Nạp golden path cho trục Standards |
| 4 Review | `skills/code-review/SKILL.md` | Nguồn chuẩn có mã rule `GP-`, `PF-` |
| 5 Bàn giao | `dev.kiro/steering/chain-review.md` | Nhánh đích của MR, mẫu MR, tích hợp `mr-record` |
| 5 Bàn giao | `skills/write-mr/SKILL.md` | Trường bắt buộc của mẫu MR, quy tắc nhánh đích, tích hợp `mr-record` |
| Lite | `dev.kiro/steering/chain-lite.md` | Đúng một platform skill và lite brief |
| Lite | `dev.kiro/steering/chain-lite.md` | Cùng công cụ như pha 4 và 5 |

## Script cần viết

Đánh dấu `TODO(script)`, cả hai ở `dev.kiro/steering/chain-code-test.md`.

| Script | Việc |
| --- | --- |
| Runner ghi bằng chứng | Bọc lệnh test, ghi `$STORY/run/{service}/evidence.jsonl`: slice, case, đỏ hay xanh, lệnh, mã thoát, thời điểm |
| Hậu kiểm sau pha Xây | Diff trong change list; skill bắt buộc đã nạp; TestSpec không đổi mã băm, không xoá test, không giảm assertion; mỗi slice và mỗi case ID có test; mỗi case có lượt đỏ trước lượt xanh; diff không thêm dòng comment ngoài ba ngoại lệ của `HL-CORE-10` |

## Chỗ đang giả định

Đánh dấu `ASSUMED`.

| File | Giả định |
| --- | --- |
| `dev.kiro/steering/chain-triage.md` | Tiêu chí xếp tier T0, T1, T2 và ba nhãn rủi ro |
| `skills/implement/references/planning.md` | Cấu trúc `plan.json` |

Tên script (`git-prep.sh`, `spec_check.py`, `hyperloop_quality.py`, `platform.py mr-record`, `story run`) và tên file trong vùng tạm lấy từ tài liệu luồng, chưa đối chiếu với mã nguồn HyperLoop.
