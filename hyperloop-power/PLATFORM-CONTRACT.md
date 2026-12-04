# Ranh giới giữa gói này và các gói platform

Để cùng một luật không xuất hiện hai lần trong một session. Người viết platform skill, steering platform và `platform-brief.md` theo các quy ước dưới đây.

## Ai giữ cái gì

| Nội dung | Chủ | Mã rule | Nạp ở |
| --- | --- | --- | --- |
| Quy trình: thứ tự pha, gate, điểm dừng, vòng test trước code, review, phân loại lỗi | Gói này | `HL-` | Theo bảng trong `dev.kiro/INSTRUCTIONS.md` |
| Chuẩn kiến trúc dùng chung (golden path, EA) | `platform-index` | `GP-` | Align, DevSpec, Plan, Review |
| Luật golden path áp dụng cho một story | `platform-brief.md`, sinh ở bước Plan | trích `GP-` | Pha Xây |
| Cách làm trên một stack hoặc platform cụ thể | Platform skill | `PF-` | Pha Xây, theo `plan.json` |
| Lệnh build, test, mutation của một repo | `test-recipe.yaml` | không | Pha Xây, pha Kiểm chứng |

## Platform skill được viết gì

- Cách làm trên stack đó: cấu trúc module, thư viện bắt buộc, cách khai báo endpoint, transaction, messaging, cấu hình.
- Cách viết test trên stack đó: test runner, cách gắn case ID vào tên hoặc tag, fixture, test ở seam HTTP và message, công cụ stub, công cụ mutation.
- Mỗi luật một mã `PF-`, một câu, kèm ví dụ ngắn nếu cần.
- Ngoại lệ của `HL-CORE-10` (không viết comment): nếu chuẩn của platform bắt buộc tài liệu API trong code, ví dụ Javadoc cho interface công khai, ghi rõ áp dụng cho loại khai báo nào. Không nới rộng hơn thế.

## Platform skill không viết gì

- Không nhắc lại nguyên tắc đã có ở skill `tdd`: test trước code, test qua interface công khai, giá trị mong đợi là literal, chỉ mock ở ranh giới hệ thống. Chỉ viết cách thực hiện chúng trên stack.
- Không nhắc lại thứ tự pha, gate, điểm dừng, cách review.
- Không chép luật `GP-`. Nếu platform cụ thể hoá một luật golden path, ghi `PF-xxx (thực hiện GP-yyy)` và chỉ viết phần cụ thể hoá.
- Không ghi lệnh chạy test của repo; lệnh nằm ở `test-recipe.yaml`.

## `platform-brief.md` chứa gì

- Chỉ các luật `GP-` áp dụng cho story này, mỗi luật một dòng: mã, một câu, change row nào bị ảnh hưởng.
- Ngoại lệ đã được duyệt ở DevSpec, kèm mã quyết định `PD-`.
- Không chứa luật `PF-`; chúng đã có trong platform skill mà session Xây nạp.
- Không dài quá một trang. Dài hơn nghĩa là story đang kéo cả index vào pha Xây.

## Thứ tự trong skill stack

General, rồi platform, rồi add-on. Skill sau chỉ viết phần khác với skill trước; khi cùng nói về một việc thì skill nạp sau thắng, trừ khi trái với thứ tự ưu tiên trong `dev.kiro/steering/core.md`.

## Kiểm

- `hl-eval lint` liệt kê mỗi mã rule xuất hiện ở những file nào. Một mã `GP-` hoặc `PF-` có mặt trong hai gói là dấu hiệu chép luật.
- Chưa có phép kiểm tự động cho việc platform skill nhắc lại nguyên tắc của `tdd`; phải đọc khi review skill.
