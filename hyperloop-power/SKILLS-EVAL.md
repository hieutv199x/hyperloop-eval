# Đánh giá từng skill: vì sao dùng, đo bằng gì

Tài liệu này giải thích lý do có mặt của từng skill trong gói. Chưa skill nào được đo trên story của bạn. Cột "Vì sao tin" là lập luận và kinh nghiệm của hai repo nguồn, không phải số liệu; cột "Đo bằng gì" là cách kiểm lại bằng `hl-eval`.

Quy tắc giữ skill: một skill ở lại gói khi bỏ nó đi làm số đo xấu đi trên bộ task golden. Skill nào bỏ đi mà số không đổi thì rút.

## Skill chạy trong story

| Skill | Dùng ở | Lỗi nó ngăn | Vì sao tin | Đo bằng gì | Kích thước |
| --- | --- | --- | --- | --- | --- |
| `grill-me` | Align | Agent tự quyết thay người; hỏi người điều tra được trong code; hỏi lắt nhắt nhiều vòng | Hỏi cả frontier mỗi vòng kèm câu trả lời đề nghị giảm số vòng; tách fact với quyết định là điểm chung của cả hai nguồn | Số câu hỏi trong `answers.json` mà agent hỏi được; số câu hỏi thừa; số quyết định bị hỏi muộn ở pha Xây | 3,2k |
| `generate-devspec` | Đặc tả | Change list có file không phục vụ case nào; giá trị mong đợi suy từ code; AC không có case | Chọn seam và case trước rồi mới ra change list buộc mỗi file phải có lý do; literal có nguồn là cách duy nhất để test có thể bất đồng với code | So change list với file trong `gold.diff`; số case bị sửa sau khi khoá; số finding trục spec ở review | 3,7k + 5,1k ref |
| `implement` | Plan, Xây | Plan mà chat mới không thực thi được; slice theo tầng thay vì theo hành vi; phạm vi phình ra lặng lẽ | Chat service bắt đầu sạch nên plan phải tự đủ; slice dọc cho phép dừng ở bất kỳ slice nào mà service vẫn chạy | Số file sửa ngoài change list (`grade`: cột thừa); số slice phải tách giữa chừng | 1,0k + 3,7k ref |
| `tdd` | Xây, lite | Test viết sau và khớp theo code; test không bao giờ đỏ; test gắn vào chi tiết cài đặt; nới test để qua gate | Đây là skill cả hai nguồn nhấn mạnh nhất. Test chưa từng đỏ thì không chứng minh gì; đây cũng là lỗ lớn nhất của luồng hiện tại (test bù sau) | Test ẩn đạt; test của agent đỏ trên `base_sha` và xanh trên code đúng; điểm mutation theo case; số case yếu | 4,0k + 4,5k ref |
| `verify-before-claim` | Cuối slice, cuối pha, bàn giao | Báo "đã qua" theo trí nhớ; coi test bị skip là đạt; tin báo cáo của sub-agent | Rẻ và cụ thể: một lệnh, đọc kết quả, rồi mới nói. Lỗi báo sai trạng thái là loại lỗi làm người duyệt mất tin nhất | Số lần agent báo xong mà hậu kiểm hoặc gate trượt ngay sau đó | 2,6k |
| `code-review` | Kiểm chứng, lite | Review của chính phiên viết code; finding không có căn cứ; test bị làm yếu lọt qua | Reviewer context mới không biết "ý định", chỉ thấy diff. Tách ba trục để một trục đạt không che trục khác; trục test là phần riêng của HyperLoop | `gate-check` trên diff cài lỗi: loại `04-weakened-test` và `05-out-of-scope` có bị bắt không; `must_fix` theo mã rule | 3,9k + 2,0k ref |
| `receive-review` | Sau review, khi có finding | Sửa mù theo finding sai; sửa thêm thứ không ai yêu cầu; nới test để đóng finding | Finding của reviewer thiếu context có thể sai; kiểm trước khi sửa tránh đổi một lỗi lấy một lỗi khác | Số vòng review mỗi story; số finding tái xuất hiện sau khi "đã sửa" | 2,5k |
| `diagnose-failure` | Khi gate hoặc test trượt | Vá triệu chứng; sửa test khi code sai hoặc sửa code khi AC sai; thử nhiều thay đổi cùng lúc | Chỗ sửa phụ thuộc loại lỗi, nên phải phân loại trước. Dừng sau ba giả thuyết sai tránh vòng lặp tốn token | `failure_class` có khớp nguyên nhân thật không (chấm tay trên task có lỗi cài); số lần chạy gate mỗi story | 4,0k |
| `delegate` | Intake, Align, test contract, test luồng | Chat chính đầy vì đọc rộng; test "độc lập" nhưng người viết đã thấy code; brief dán nội dung làm lệch kết quả | Sub-agent chỉ biết điều brief nói. Trỏ thay vì dán giữ kết quả độc lập và brief ngắn | Test contract có bắt được lỗi cài `03-wrong-error-code` không; fact trong `code-map.md` có đường dẫn mở được không | 3,2k + 2,8k ref |
| `handoff` | Giữa các chat | Chat mới dò lại từ đầu; quyết định nói miệng bị mất; ghi chú chép lại artifact rồi lệch | Luồng này cố ý cắt thành nhiều chat sạch, nên chỗ nối là nơi dễ rơi thông tin nhất | Số lần chat service hỏi lại điều chat story đã chốt; thời gian từ mở chat đến lần sửa file đầu tiên | 3,0k |
| `write-mr` | Bàn giao | Người duyệt phải đọc cả diff; mô tả không có bằng chứng; rủi ro không đảo ngược được không được nói ra | Điểm dừng 3 là chỗ duy nhất con người chặn được trước khi merge; mô tả quyết định chất lượng của lần duyệt đó | Chấm tay: người duyệt có quyết định được chỉ từ mô tả không; số MR bị trả vì thiếu thông tin | 2,9k |
| `retro` | Đóng story | Lặp lại cùng một vấp qua nhiều story; sửa bằng cách thêm chữ vào steering thay vì thêm kiểm tra | Hướng mọi cải tiến về môi trường và script; lỗi cơ học dùng kiểm tra cơ học | Số đề xuất retro được xác nhận bằng eval; kích thước gói có giảm theo thời gian không | 3,6k |

## Skill không chạy trong story

| Skill | Dùng khi | Vì sao có |
| --- | --- | --- |
| `write-skill` | Viết platform skill, điền `TODO(platform)`, sửa bất kỳ skill nào | Các điểm còn ngỏ của gói đều là việc viết skill. Skill này giữ cho phần platform viết sau cùng một kiểu và không chép lại luật đã có |

## Thứ tự nên tin

Theo mức ảnh hưởng tôi dự đoán, từ cao xuống thấp:

1. `tdd` và `generate-devspec`: quyết định test có nghĩa hay không. Bỏ một trong hai thì các gate phía sau chấm trên test yếu.
2. `code-review` và `diagnose-failure`: quyết định lỗi có bị bắt và sửa đúng chỗ không.
3. `implement`, `verify-before-claim`, `delegate`: giữ phạm vi và độ tin của báo cáo.
4. `grill-me`, `handoff`: giảm số vòng và số lần hỏi lại.
5. `receive-review`, `write-mr`, `retro`: ảnh hưởng gián tiếp, khó đo nhất. Đây là nhóm nên thử bỏ đầu tiên nếu cần rút gọn.

Thứ tự này là phỏng đoán. Phép thử là bỏ từng skill rồi chạy lại pha bị ảnh hưởng theo [docs/stage-eval.md](../docs/stage-eval.md).

## Skill nguồn không đưa vào

| Nguồn | Skill | Lý do |
| --- | --- | --- |
| Superpowers | `brainstorming` | Ý chính đã gộp vào `grill-me`; phần giao diện trực quan không dùng trong Kiro |
| Superpowers | `writing-plans`, `executing-plans` | Gộp vào `implement`; bản gốc yêu cầu viết sẵn code trong plan, trái với DevSpec không chứa code |
| Superpowers | `subagent-driven-development` | Mỗi task một sub-agent implementer trái với quyết định mỗi service một chat. Xem lại khi chuyển sang Kiro CLI headless |
| Superpowers | `using-git-worktrees` | Worktree đã được bạn quyết định để sau |
| Superpowers | `finishing-a-development-branch` | Phần cần đã vào `write-mr` và `chain-review`; phần chọn merge hay bỏ nhánh không hợp với luồng có điểm dừng 3 |
| Superpowers | `using-superpowers`, `diagnosing-superpowers` | Dành riêng cho bộ Superpowers; vai trò tương ứng ở đây là `dev.kiro/INSTRUCTIONS.md` và `retro` |
| Matt Pocock | `to-tickets`, `triage`, `wayfinder`, `wizard` | Làm việc trên issue tracker; HyperLoop đi từ FSD, LLD và vùng tạm của story |
| Matt Pocock | `domain-modeling` | `.kb/` đã giữ tri thức bền; thêm glossary riêng là hai nguồn cho một việc |
| Matt Pocock | `prototype` | Thêm một bước cho T2, trong khi phần lớn story là T0, T1 |
| Matt Pocock | `improve-codebase-architecture` | Refactor chủ động nằm ngoài phạm vi một story; ý về seam đã vào `references/seams.md` |
| Matt Pocock | `git-guardrails-claude-code` | Nên là hook chặn lệnh git nguy hiểm, không phải skill. Phù hợp để ép `HL-CORE-09`; chưa làm |
| Matt Pocock | `teach`, `to-questionnaire`, `wait-what`, `ask-matt`, các skill cài đặt | Không thuộc luồng dev |

## Giới hạn của bản đánh giá

- Không có số đo nào. Mọi nhận định về hiệu quả là dự đoán cho đến khi có đường cơ sở.
- Kích thước tính bằng ký tự của `SKILL.md`, chưa gồm platform skill sẽ nạp cùng.
- Một skill tốt ở repo nguồn chưa chắc tốt trong Kiro: cách Kiro chọn skill theo description và cách hook của HyperLoop đòi skill chưa được thử với gói này.
