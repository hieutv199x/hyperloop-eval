# hyperloop-power

Bản nháp gói Kiro Power cho chuỗi HyperLoop: steering của chain và các general skill. Platform skill và steering platform không nằm trong gói này; chỗ cần nạp chúng được liệt kê ở [TODO-PLATFORM.md](TODO-PLATFORM.md), và ranh giới nội dung giữa hai bên ở [PLATFORM-CONTRACT.md](PLATFORM-CONTRACT.md).

Trạng thái: bản nháp 0.1.0, chưa chạy thử trong Kiro, viết khi chưa đọc mã nguồn HyperLoop hiện tại.

## Cấu trúc

```
plugin.json                    manifest theo chuẩn Agent Plugins
dev.kiro/
  INSTRUCTIONS.md              bảng định tuyến: pha nào đọc steering nào, nạp skill nào
  steering/
    core.md                    luật chung, có mã HL-CORE-xx
    chain-triage.md            pha 0, Intake, Triage
    chain-align.md             Align, Design, điểm dừng 1
    chain-devspec-gitprep.md   Git prep, DevSpec, TestSpec, Plan, điểm dừng 2
    chain-run.md               mở session cho một service
    chain-code-test.md         vòng test đỏ, code xanh theo slice
    chain-review.md            hard gate, review, bàn giao, điểm dừng 3
    chain-lite.md              đường T0, T1
skills/
  grill-me/                    hỏi cho đến khi hết quyết định còn treo
  generate-devspec/            DevSpec và TestSpec viết cùng một lượt
  implement/                   chia slice (planning.md), dựng theo slice (building.md)
  tdd/                         test trước code, từng case một
  code-review/                 review ba trục: spec, standards, tests
  receive-review/              kiểm finding trước khi sửa
  verify-before-claim/         chạy lệnh và đọc kết quả trước khi báo xong
  diagnose-failure/            tìm nguyên nhân, phân loại theo ba hướng lỗi
  delegate/                    giao việc cho sub-agent: tìm fact, sinh test contract và test luồng
  handoff/                     ghi chú chuyển giữa các chat
  write-mr/                    mô tả MR cho người duyệt
  retro/                       rút kinh nghiệm sau story
  write-skill/                 cách viết skill và steering, dùng khi điền các điểm platform
```

Tên steering và tên bốn skill `grill-me`, `generate-devspec`, `implement`, `code-review` giữ theo HyperLoop hiện tại để hook đang đòi các tên này vẫn khớp. Chín skill còn lại là mới. Lý do dùng từng skill, cách đo và những skill nguồn không đưa vào nằm ở [SKILLS-EVAL.md](SKILLS-EVAL.md).

## Cài thử

Trong Kiro IDE: bảng Powers, Add Custom Power, Import power from a folder, chọn thư mục này. Skill cũng dùng riêng được bằng cách chép `skills/*` vào `.kiro/skills/`.

## Kiểm tĩnh

Chạy từ thư mục gốc của repo `hyperloop-eval`:

```bash
python3 -m hl_eval lint hyperloop-power
```

Để danh mục rule gồm cả mã `HL-`, đặt trong `hl-eval.config.json`:

```json
{"lint": {"rule_id_pattern": "\\b(?:GP|PF|HL)-[A-Z0-9]+(?:-[A-Z0-9]+)*\\b"}}
```

## Nguồn tham khảo

Nội dung được viết lại cho luồng HyperLoop, không chép nguyên văn. Hai repo nguồn đều theo giấy phép MIT.

| Skill ở đây | Ý lấy từ `mattpocock/skills` | Ý lấy từ `obra/superpowers` |
| --- | --- | --- |
| `grill-me` | `grilling`: cây quyết định, hỏi cả frontier mỗi vòng, kèm câu trả lời đề nghị, tự tra fact | `brainstorming`: nêu lựa chọn kèm khuyến nghị |
| `generate-devspec` | `to-spec`: chọn seam trước, ít seam, không viết code trong spec | `writing-plans`: người đọc bắt đầu với context trống |
| `implement` | `implement`, `implement-spec`: dựng theo spec, dùng `tdd` ở seam đã chốt | `writing-plans`, `executing-plans`: bước nhỏ kiểm được, tự rà plan |
| `tdd` | `tdd`: seam, lát dọc, test tautology, refactor thuộc về review | `test-driven-development`: phải thấy test đỏ đúng lý do, code viết trước thì bỏ |
| `code-review` | `code-review`: tách trục Spec và Standards, sub-agent context mới | `requesting-code-review`: brief cho reviewer, phân mức finding |
| `receive-review` | | `receiving-code-review`: kiểm trước khi sửa, phản biện bằng bằng chứng |
| `verify-before-claim` | | `verification-before-completion`: bằng chứng trước khi khẳng định |
| `delegate` | `research`, `writing-for-agents`: sub-agent context mới, trỏ thay vì dán | `dispatching-parallel-agents`, `implementer-prompt`: tự dựng đúng context cần |
| `handoff` | `handoff`: trỏ tới artifact, không chép | |
| `write-mr` | `pr`: tóm tắt bằng hình, bằng chứng, độ rủi ro khi merge | `finishing-a-development-branch` |
| `retro` | `retro`: sửa môi trường, lỗi cơ học thì dùng script | |
| `write-skill` | `writing-for-agents`: description là điểm kích hoạt, đẩy chi tiết xuống ref | `writing-skills` |
| `generate-devspec/references/seams.md` | `codebase-design`: module sâu, seam | |
| `diagnose-failure` | `diagnosing-bugs` | `systematic-debugging`: nguyên nhân gốc trước, một giả thuyết mỗi lần, dừng sau ba lần |

Phần riêng của HyperLoop, không có trong hai nguồn: TestSpec khoá mã băm với giá trị mong đợi là literal có nguồn, case ID gắn vào test, trục review thứ ba cho diff của test, ba hướng lỗi, bằng chứng đỏ rồi xanh do script ghi, đường lite, và các điểm nạp platform.
