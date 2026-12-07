# Báo cáo Day 21 · DMS · Nhóm G01

**Bảo** (lead), **Kiên**, **Khanh**, **Điệp** · Guideline `dms-lab-v1.1` · 07/12/2026  
**Trạng thái:** Đã chuyển phần làm hiện có sang repo đề. Chưa đủ file để nộp. [Phân công và danh sách ZIP còn thiếu](README.md).

## 1. Dữ liệu và phạm vi

| Clip | Kịch bản | Frame nguồn của 3 ảnh landmark tổng hợp |
|---|---|---|
| `g01-c1` | Mệt mỏi, RGB tổng hợp | 24, 143, 292 |
| `g01-c2` | Mất tập trung, ảnh xám mô phỏng | 57, 179, 274 |
| `g01-c3` | Che khuất, RGB tổng hợp | 95, 170, 217 |

Ba clip đều 640 × 480, CFR 30 fps, 16 giây, 480 frame/clip. [Bảng ánh xạ](manifest/frame_map.csv) có **1.452 dòng**: 1.440 frame nguồn và 12 dòng ảnh (9 tổng hợp, 3 LaPa). `prepare` với seed 21 giữ nguyên thông tin ánh xạ và không báo lỗi; `preflight --cvat off` đạt **24/24**. Ảnh LaPa dùng cho bài lab nhưng không đưa vào Git hay bài nộp.

## 2. Kết quả QC

| Phạm vi | State | Landmark | Blocker / Error / Review |
|---|---:|---:|---:|
| Before — chạy lại từ 4 ZIP trong repo | 1.440 frame | 4 box / 200 điểm | 0 / 3 / 9 |
| After — chạy lại từ 2 ZIP trong repo | 960 frame | Không có ZIP landmark | 0 / 0 / 1 |
| Trước → sau trên 6 task, ghi nhận tại máy Khanh | 1.440 → 1.440 frame | 12 → 12 box; 579 → 600 điểm | 0 / 3 / 1 → 0 / 0 / 4 |

Hai hàng đầu **khác phạm vi**, không dùng để tính tỷ lệ giảm lỗi toàn nhóm. Riêng 960 frame state c1/c3, các cờ giảm từ 3 error và 9 review xuống 0 error và 1 review. Hàng cuối là bằng chứng của lượt kiểm CVAT trước khi chuyển repo, chưa tái lập từ các ZIP hiện có.

Điệp đã kiểm chéo 480 frame state c1 và nghiệm thu state c3 cùng ba ảnh tổng hợp. [Nhật ký chuẩn hóa](qc/review_log.csv) có **19 quyết định**. Trên hai ZIP c2 đủ ở lượt Before, Bảo chạy lại kiểm kỹ thuật: **480 frame, 4 box, 200 điểm, 0 cờ**; ghi thêm 13 mục vào [phiếu QC](qc/qc_form.csv), nâng tổng số mục có ghi nhận lên **49/54** (42 pass, 7 n/a). Còn 5 mục c2/c2r chờ đối chiếu hình; kết quả kỹ thuật không thay cho duyệt After hoặc xác nhận của Kiên. Bảng dưới là số liệu Điệp dùng cho [quyết định tạm thời](qc/qc_summary.json), không phải số cờ tự động hay kết quả đã tái lập đầy đủ từ repo:

| Tầng | Before | After (tạm thời) |
|---|---:|---:|
| Frame state quan sát được | 299 / 1.432 | 0 / 1.432 |
| Điểm landmark | 37 / 600 | 0 / 600 |
| Sự kiện | 2 / 5 | 0 / 4 |

Số liệu After còn phụ thuộc xác nhận kiểm chéo c2 và ZIP landmark c1/c3; không dùng các giá trị 0 này để kết luận cả lô đã đạt.

## 3. Ca khó và xử lý

1. **Biên sự kiện c1.** Hai đoạn khép mắt 18–33 và 278–293 đều đủ 16 frame. Đoạn 468–479 chỉ quan sát được 12 frame trước khi clip kết thúc, giữ `pending`. Đoạn ngáp 331–359 dài 29 frame, chưa đủ ngưỡng 30.
2. **Che khuất c3.** Đoạn khép mắt 15–29 dài 15 frame, không tính sự kiện. Đoạn ngáp 282–311 đủ 30 frame. Trên ảnh 170, bàn tay che mắt trái: 8 điểm mắt giữ `occluded/hand`; không đổi thành `visible` để qua cờ `VISIBILITY_MIN`. Đã rà lại các khóe môi trong trên ảnh 170 và 217. [Bằng chứng theo mốc frame](qc/state-review-log.csv).
3. **Ảnh LaPa c1.** Lượt kiểm trên máy Khanh ghi thiếu 5 điểm lông mày phải và 8 điểm mắt phải. Các điểm đã được ghi nhận là khôi phục ở trạng thái `occluded/pose`. Hiện repo chưa có hai ZIP landmark c1 để chạy lại đối chiếu trước/sau.
4. **Ca chưa chốt.** `EC-15` cần kiểm 16 điểm `outside/sunglasses` trên c2r theo rubric LaPa. `EC-16` cần thống nhất `gaze` khi chỉ một mắt quan sát được; `EC-17` ghi khác biệt với fixture mẫu khi cả hai mắt khép. [Log 21 ca và khung phân xử](qc/edge_cases_adjudication.csv).

## 4. Đồng thuận, giới hạn và quyết định

Hai lượt kiểm thử cục bộ trên máy Khanh khớp **150/150** cặp điểm nhìn thấy trong dung sai ±5 px, NME **0,002055** (chuẩn hóa theo đường chéo box mặt tham chiếu). Chỉ dùng ba ảnh tổng hợp c1; không đo state. [Số liệu theo ảnh](qc/local-overlap-c1.csv).

Đây **không phải IAA độc lập Kiên–Bảo** và không dùng để suy ra độ chính xác. Bảo cần xuất cả state và landmark replica 2, Kiên xác nhận nguồn bản c1, sau đó Khanh chạy `compare --intersect` trên đúng cặp và Điệp phân xử bất đồng.

Bảo đã gán thử ngoại tuyến một bộ c1-r2 từ dữ liệu tổng hợp (480 frame state và 150 điểm landmark) và một bộ 150 điểm cho 3 PNG c3. Bộ c1 được so thử với state c1 After: 472/480 frame khớp trên chín trường, 8 frame khác ở `gaze`/`phone_event`; 2 sự kiện dương khớp. Các bộ gán ngoại tuyến không chứa LaPa, không phải bản xuất CVAT, không thay Before/After lịch sử và không tính vào IAA.

**Chưa phát hành (Hold):** chờ hai bộ export đủ 6 ZIP, Kiên kiểm chéo c2 và cặp overlap độc lập để Điệp phân xử các mục `OV-01`–`OV-04`. Chưa có `agreement.json`; cần chạy lại [QC tổng hợp](qc/qc_summary.json) khi có đủ dữ liệu.
