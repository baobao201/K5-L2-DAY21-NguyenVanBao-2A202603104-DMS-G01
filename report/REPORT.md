# Báo cáo tổng hợp Lab Ngày 21 — Gán nhãn DMS trên CVAT

## 1. Thông tin chung & Phân vai

- **Nhóm:** `day21-g01` · **Bảo** (trưởng nhóm), **Kiên**, **Khanh**, **Điệp**.
- **Phạm vi:** Gán trạng thái tài xế theo video (state) và điểm mốc khuôn mặt trên ảnh (landmark).
- **Trạng thái báo cáo:** Đã kiểm dữ liệu, có guideline làm việc và nháp overlap riêng của Bảo. Khanh đã bàn giao [hai ZIP Round 1 của g01-c2](../round1/khanh/README.md) cho Kiên kiểm chéo. IAA và quyết định QA toàn nhóm đang chờ kết quả. Phân công chi tiết ở [TEAM.md](TEAM.md).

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

Từ [README gói G01](../README_day21-g01.md): track state dùng `driver_id=drv-g01`; face box dùng `face_uid=<clip_id>-drv`. Ảnh thật dùng ID clip có hậu tố `r`, đặt `role=driver` và chỉ gán mặt tại vị trí mục tiêu ghi ở mục 2. Thứ tự landmark, quy ước trái/phải, cách xử lý điểm khuất và định dạng xuất sẽ chốt từ student repo. Gói hiện không có mã `dms_lab`, rubric đầy đủ hoặc gold.

**Đã bàn giao:** [Guideline làm việc](../GUIDELINE.md) và [script kiểm gói](../scripts/check_package.py) để nhóm kiểm dữ liệu trước khi tạo task.

**Chờ điền sau khi chạy:** kết quả `preflight` và `prepare` (seed `21`); tên/ID task thực tế; phiên bản schema dùng khi gán. Các bước này chưa được xác minh bằng CLI.

### 3.2. Gán nhãn Round 1 trên CVAT

| Phụ trách | Clip / loại task | Khối lượng | ID task CVAT | Bản xuất / trạng thái |
|---|---|---|---|---|
| Kiên | `g01-c1` · state | 480 frame nguồn | — | Chưa có |
| Kiên | `g01-c1` · landmark chính | 3 ảnh tổng hợp + 1 ảnh LaPa | — | Chưa có |
| Khanh | `g01-c2` · state | 480 frame nguồn | 36 (CVAT của Khanh) | [ZIP Round 1](../round1/khanh/day21-g01-state-g01-c2.zip) · chờ Kiên kiểm chéo |
| Khanh | `g01-c2` · landmark chính | 3 ảnh tổng hợp + 1 ảnh LaPa | 37 (CVAT của Khanh) | [ZIP Round 1](../round1/khanh/day21-g01-landmark-g01-c2.zip) · chờ Kiên kiểm chéo |
| Điệp | `g01-c3` · state | 480 frame nguồn | — | Chưa có |
| Điệp | `g01-c3` · landmark chính | 3 ảnh tổng hợp + 1 ảnh LaPa | — | Chưa có |
| Bảo | `g01-c1` · landmark replica 2 | 3 ảnh tổng hợp | — | Đã có nháp riêng trên 3/3 ảnh; chưa có bản xuất CVAT |

### 3.3. Đồng thuận (IAA) & Phân xử overlap

- **Cặp gán độc lập:** Kiên (bản chính) và Bảo (replica 2) trên ba ảnh `g01-c1` ở frame nguồn **24, 143, 292**. Không đưa ảnh LaPa, video state hoặc bản đã sửa sau phân xử vào cùng phép đo.
- **Cách ghi kết quả:** Khanh ghép ảnh theo tên tệp, báo cáo số ảnh ghép được, chỉ số landmark theo rubric và mẫu số của từng chỉ số. Nếu rubric chưa quy định, có thể ghi khoảng cách pixel giữa các điểm tương ứng mà cả hai đều đánh dấu là thấy được, kèm số cặp hợp lệ và số điểm bất đồng về khả năng quan sát; không tự biến số liệu mô tả thành ngưỡng đạt.
- **Kết quả:** Chưa có hai bản xuất độc lập nên chưa thể tính IAA. Sau khi đo, Điệp sẽ ghi các ca bất đồng, quyết định và căn cứ phân xử.

### 3.4. QA mẫu & Quyết định nộp

| Phần kiểm | Bằng chứng cần ghi khi có bản xuất | Trạng thái |
|---|---|---|
| State | Clip và vị trí bắt đầu/kết thúc đoạn trạng thái; kiểm ID và lỗi tại mốc chuyển trạng thái | Chờ kiểm |
| Landmark | Tên ảnh, mặt mục tiêu, face UID, điểm đặt sai/điểm không nhìn thấy theo guideline | Chờ kiểm |
| Bản sửa sau kiểm chéo | Số lỗi, số đã sửa/tái kiểm, các ca còn mở và lý do | Chờ kiểm |
| Bản nộp | Đủ hạng mục theo đề và không phân phối ảnh LaPa | Chưa chốt |

**Kết luận hiện tại:** Dữ liệu đầu vào khớp manifest trong phạm vi kiểm tra ở mục 2. Chưa đủ căn cứ kết luận về chất lượng nhãn hoặc mức độ sẵn sàng nộp bài.

---

## 4. Bài học & Retro cuối buổi

Các mục dưới đây là điểm cần đối chiếu khi có bản gán, chưa phải lỗi đã phát hiện trong nhãn.

1. **Trạng thái mắt và khả năng quan sát là hai việc khác nhau.** [Frame 170 của c3](../prepared/anchors/g01-c3_f00170.png) cho thấy một mắt bị che. Khi kiểm QA, ghi cách nhóm phân biệt điểm bị che với điểm thay đổi hình dạng do mắt nhắm.
2. **Ảnh xám có thể ảnh hưởng cách đọc tín hiệu hướng nhìn.** Dùng [frame 179 của c2](../prepared/anchors/g01-c2_f00179.png) khi thảo luận QC; đối chiếu với các frame liền kề trước khi chốt mốc state, không suy ra trạng thái của cả đoạn từ một ảnh.
3. **Giới hạn mẫu IAA:** Ba ảnh overlap đều thuộc một clip tổng hợp. Khi viết kết luận, nêu rõ mẫu nhỏ này không đại diện cho ảnh LaPa, các kịch bản còn lại hoặc độ đồng thuận trên state.
