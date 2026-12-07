# Báo cáo tổng hợp Lab Ngày 21 — Gán nhãn DMS trên CVAT

## 1. Thông tin chung & Phân vai

- **Nhóm:** `day21-g01` · **Bảo** (trưởng nhóm), **Kiên**, **Khanh**, **Điệp**.
- **Phạm vi:** Gán trạng thái tài xế theo video (state) và điểm mốc khuôn mặt trên ảnh (landmark).
- **Trạng thái báo cáo:** Đã kiểm dữ liệu, có guideline làm việc và nháp overlap riêng của Bảo. Khanh đã bàn giao [hai ZIP Round 1 của g01-c2](../round1/c1-c3/c2.md) cho Kiên kiểm chéo. Đã kiểm lại sáu task chính trên CVAT của Khanh, bàn giao c1/c3 và đo hai lượt landmark c1 trên 150 cặp điểm. IAA Kiên–Bảo còn chờ xác nhận nguồn độc lập. [Kết quả Round 2](../round2/README.md). Phân công chi tiết ở [TEAM.md](TEAM.md).

| Thành viên | Round 1 — Phụ trách | Round 2 — Kiểm chéo / tổng hợp |
|---|---|---|
| **Bảo** *(Trưởng nhóm)* | Dữ liệu và guideline; gán landmark độc lập trên replica 2 của `g01-c1` | Tổng hợp QA, báo cáo và gói nộp |
| **Kiên** | State và landmark `g01-c1`, gồm ảnh `g01-c1r` | Kiểm chéo `g01-c2` |
| **Khanh** | State và landmark `g01-c2`, gồm ảnh `g01-c2r` | Kiểm chéo `g01-c3`; đo IAA trên overlap `g01-c1` |
| **Điệp** | State và landmark `g01-c3`, gồm ảnh `g01-c3r` | Kiểm chéo `g01-c1`; phân xử bất đồng và tổng hợp ca biên |

---

## 2. Dữ liệu & Tiền xử lý

| Clip | Kịch bản / ảnh video | State | Frame nguồn của 3 ảnh landmark tổng hợp | Ảnh LaPa mục tiêu: tâm (x, y), rộng xấp xỉ |
|---|---|---|---|---|
| `g01-c1` | Mệt mỏi · RGB tổng hợp | 480 frame | 24, 143, 292 | `g01-c1r`: (336, 348), 189 px |
| `g01-c2` | Mất tập trung · ảnh xám mô phỏng | 480 frame | 57, 179, 274 | `g01-c2r`: (262, 302), 205 px |
| `g01-c3` | Che khuất · RGB tổng hợp | 480 frame | 95, 170, 217 | `g01-c3r`: (343, 394), 302 px |

- **Video:** `ffprobe` đọc được 3 clip, mỗi clip **640 × 480**, **30 fps**, **16 giây** và **480 frame**; tổng cộng **1.440 frame / 48 giây**. [Manifest clip](../manifests/clips.csv) ghi phiên bản guideline `dms-lab-v1.1`.
- **Ánh xạ:** [Bảng ánh xạ frame](../manifests/frame_map.csv) có **1.452 dòng dữ liệu**: 1.440 dòng video (frame nguồn 0–479 mỗi clip) và 12 dòng ảnh (9 ảnh tổng hợp + 3 ảnh LaPa). Các ảnh tổng hợp được trích từ video, không phải 9 frame video bổ sung. `task_id` hiện trống; khi đối chiếu landmark giữa hai task, dùng tên ảnh trong bản xuất thay vì giả định cùng số frame nội bộ.
- **Toàn vẹn:** SHA-256 khớp trên **6/6** tệp có hash trong manifest (3 MP4 + 3 JPG LaPa); đủ **12/12** ảnh được tham chiếu trong bảng ánh xạ. Các ảnh PNG không có hash riêng trong manifest này. Xem [cách chạy lại phép kiểm](../README.md#bắt-đầu).
- **Nguồn & quyền sử dụng:** Video tổng hợp có nguồn `synth-v1`, `CC0-synthetic`, có thể phân phối theo [metadata nguồn](../manifests/sources.yaml). Ảnh LaPa chỉ dùng trong phạm vi học tập được cho phép; không đính kèm ảnh vào báo cáo, không phân phối hay tải lên dịch vụ ngoài ([ATTRIBUTION.md](../ATTRIBUTION.md)).

---

## 3. Kết quả theo từng giai đoạn

### 3.1. Guideline & chuẩn bị task

Từ [README gói G01](../README_day21-g01.md): track state dùng `driver_id=drv-g01`; face box dùng `face_uid=<clip_id>-drv`. Ảnh thật dùng ID clip có hậu tố `r`, đặt `role=driver` và chỉ gán mặt tại vị trí mục tiêu ghi ở mục 2. Lượt kiểm chéo dùng schema v1.1 trong student repo: 50 điểm theo p0–p49, trái/phải theo ảnh và ba mức visible/occluded/outside. Dung sai vị trí theo trục là 5 px với visible và 20 px với occluded. Gói hiện không có mã `dms_lab`, rubric đầy đủ hoặc gold.

**Đã bàn giao:** [Guideline làm việc](../GUIDELINE.md) và [script kiểm gói](../scripts/check_package.py) để nhóm kiểm dữ liệu trước khi tạo task.

Ngày 07/12/2026, preflight trên máy Khanh đạt 28/29 kiểm tra và có một cảnh báo phiên bản. Máy chạy CVAT 2.83.0, còn toolkit đã thử trên nhánh 2.75. Cả hai định dạng xuất CVAT 1.1 đều hoạt động. Chạy lại `prepare --seed 21` trên bản sao cho đúng 1.452 dòng ánh xạ và 0 lỗi manifest.

### 3.2. Gán nhãn Round 1 trên CVAT

| Phụ trách | Clip / loại task | Khối lượng | ID task CVAT | Bản xuất / trạng thái |
|---|---|---|---|---|
| Kiên | `g01-c1` · state | 480 frame nguồn | 34 (máy Khanh) | [ZIP Round 1](../round1/c1-c3/day21-g01-state-g01-c1.zip) |
| Kiên | `g01-c1` · landmark chính | 3 ảnh tổng hợp + 1 ảnh LaPa | 35 (máy Khanh) | Bản local đủ 200 điểm. [Thư mục export](../round1/c1-c3/README.md) |
| Khanh | `g01-c2` · state | 480 frame nguồn | 36 (CVAT của Khanh) | [ZIP Round 1](../round1/c1-c3/day21-g01-state-g01-c2.zip) · chờ Kiên kiểm chéo |
| Khanh | `g01-c2` · landmark chính | 3 ảnh tổng hợp + 1 ảnh LaPa | 37 (CVAT của Khanh) | [ZIP Round 1](../round1/c1-c3/day21-g01-landmark-g01-c2.zip) · chờ Kiên kiểm chéo |
| Điệp | `g01-c3` · state | 480 frame nguồn | 38 (máy Khanh) | [ZIP Round 1](../round1/c1-c3/day21-g01-state-g01-c3.zip) |
| Điệp | `g01-c3` · landmark chính | 3 ảnh tổng hợp + 1 ảnh LaPa | 39 (máy Khanh) | Bản local đủ 200 điểm. [Thư mục export](../round1/c1-c3/README.md) |
| Bảo | `g01-c1` · landmark replica 2 | 3 ảnh tổng hợp | 41 (máy Khanh) | Bản xuất local đủ 150 điểm. Nguồn độc lập của Bảo chờ xác nhận |

### 3.3. Đồng thuận (IAA) & Phân xử overlap

Bản chính và replica trên máy Khanh ghép đủ ba ảnh c1 ở frame 24, 143 và 292. Trên hai bản trước sửa, cả 150/150 cặp điểm đều visible, nằm trong dung sai ±5 px mỗi trục và có NME gộp 0,002055. Mẫu số NME là 150 cặp, chuẩn hóa bằng đường chéo box mặt của từng ảnh tham chiếu. [Kết quả từng ảnh](../round2/overlap-c1.csv).

Student repo ghi Codex thực hiện cả hai lượt local. IAA độc lập cần hai bản khóa riêng của Kiên và Bảo. Sau khi xác minh nguồn, Khanh đo lại trên đúng cặp và Điệp phân xử nếu có bất đồng.

### 3.4. QA và bàn giao

| Phần kiểm | Kết quả trên CVAT của Khanh |
|---|---|
| State | Đủ 1.440 frame. Trên c1/c3, toàn bộ 960 frame và hộp mặt khớp bản đã rà. Ba sự kiện đạt ngưỡng và một đoạn c1 ở biên còn pending. |
| Landmark | Đủ 12 box và 600 điểm, mỗi ảnh 7 cụm cùng group. Đã bổ sung 21 điểm bị che ở c1/c3 và hiệu chỉnh hai cụm môi trong ở c3 frame 170, 217. C2 khớp bản đã giao. [Phiếu QC c3 của Khanh](../round2/qc-form-c3.csv). |
| QC trước → sau | Sáu task chính từ 3 error và 1 review xuống 0 error và 4 review. Ba cờ sau sửa thuộc các cụm bị che đã có điểm ước lượng. Cờ còn lại là c1 frame 468–479. Cả hai lượt có 0 blocker. |
| Bàn giao | [Vị trí ZIP trên máy Khanh](../round1/c1-c3/README.md) · [Các quyết định QC](../round2/qc-live.csv) · [Nhật ký rà video](../round2/review-log.csv). |
| Chốt nhóm | Kiên xác nhận c2, Điệp xác nhận nguồn c3 và phân xử khi có cặp độc lập. Bảo xác nhận quyết định QA và nộp bài. |

---

## 4. Bài học & Retro cuối buổi

Các mục dưới đây là điểm cần đối chiếu khi có bản gán, chưa phải lỗi đã phát hiện trong nhãn.

1. **Trạng thái mắt và khả năng quan sát là hai việc khác nhau.** [Frame 170 của c3](../prepared/anchors/g01-c3_f00170.png) cho thấy một mắt bị che. Khi kiểm QA, ghi cách nhóm phân biệt điểm bị che với điểm thay đổi hình dạng do mắt nhắm.
2. **Ảnh xám có thể ảnh hưởng cách đọc tín hiệu hướng nhìn.** Dùng [frame 179 của c2](../prepared/anchors/g01-c2_f00179.png) khi thảo luận QC; đối chiếu với các frame liền kề trước khi chốt mốc state, không suy ra trạng thái của cả đoạn từ một ảnh.
3. **Giới hạn mẫu IAA:** Ba ảnh overlap đều thuộc một clip tổng hợp. Khi viết kết luận, nêu rõ mẫu nhỏ này không đại diện cho ảnh LaPa, các kịch bản còn lại hoặc độ đồng thuận trên state.
