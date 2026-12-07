# Quản lý nhóm & Phân công Lab Ngày 21 — Gán nhãn DMS trên CVAT

## 1. Tổng quan nhóm & Gói dữ liệu

- **Nhóm `day21-g01`:** **Bảo** (trưởng nhóm), **Kiên**, **Khanh**, **Điệp**.
- **State:** 3 video cabin tổng hợp, mỗi video 16 giây, 30 fps, 480 frame; tổng cộng **1.440 frame nguồn**. Số frame không phải số nhãn phải vẽ thủ công.
- **Landmark:** Mỗi clip có 3 ảnh tổng hợp và 1 ảnh thật LaPa đi kèm: **12 ảnh nguồn duy nhất**. Bản overlap của `g01-c1` chỉ lặp lại 3 ảnh tổng hợp, không thêm video state hay ảnh LaPa.
- **Căn cứ:** [README gói G01](../README_day21-g01.md), [manifest clip](../manifests/clips.csv), [bảng ánh xạ frame](../manifests/frame_map.csv), [metadata nguồn](../manifests/sources.yaml) và [điều kiện sử dụng LaPa](../ATTRIBUTION.md). Gói không có mã student repo `dms_lab`, rubric đầy đủ hay bộ nhãn chuẩn (gold).

---

## 2. Phân vai & Đổi vai (Round 1 → Round 2)

| Thành viên | Round 1 — Vai trò | Phần gán chính | Round 2 — Kiểm chéo & bàn giao |
|---|---|---|---|
| **Bảo** *(Trưởng nhóm)* | Data Lead & phụ trách guideline; annotator độc lập cho overlap | Replica 2 của `g01-c1`: chỉ landmark trên frame nguồn 24, 143, 292 | Tổng hợp QA, chốt báo cáo và gói nộp; nhờ Điệp phân xử bất đồng overlap vì Bảo là một trong hai người gán |
| **Kiên** | Chủ clip `g01-c1` — mệt mỏi | State 480 frame nguồn; landmark 3 ảnh tổng hợp + 1 ảnh `g01-c1r` | Kiểm chéo `g01-c2`, ưu tiên mốc đổi trạng thái và phân biệt hướng nhìn với hướng đầu |
| **Khanh** | Chủ clip `g01-c2` — mất tập trung, ảnh xám mô phỏng | State 480 frame nguồn; landmark 3 ảnh tổng hợp + 1 ảnh `g01-c2r` | Kiểm chéo `g01-c3`; ghép cặp và tính IAA landmark từ hai bản xuất gốc của `g01-c1` |
| **Điệp** | Chủ clip `g01-c3` — che khuất | State 480 frame nguồn; landmark 3 ảnh tổng hợp + 1 ảnh `g01-c3r` | Kiểm chéo `g01-c1`, phân xử ca overlap sau khi đã đo IAA; tổng hợp ca biên và trạng thái sửa |

---

## 3. Bảng phân công theo từng bước (Checklist tiến độ)

### Bước 0 · Kiểm dữ liệu và thiết lập CVAT

- [x] **Bảo — kiểm dữ liệu đầu vào:** Đọc được đủ 3 MP4 (mỗi clip 640 × 480, 30 fps, 16 giây, 480 frame); SHA-256 của 3 MP4 và 3 ảnh LaPa khớp manifest; đủ 12 ảnh trong bảng ánh xạ. Nhóm có thể chạy lại bằng [script kiểm gói](../scripts/check_package.py).
- [ ] **Bảo:** Đối chiếu student repo và đề Day21 để chốt schema state/landmark, định dạng xuất, cách chấm và danh sách tệp nộp. Đặt gói ở đúng thư mục `data/` của student repo theo README, rồi kiểm kết quả các lệnh dưới đây với manifest gốc.

  ```bash
  python -m dms_lab preflight
  python -m dms_lab prepare --manifest data/manifests/clips.csv --out data/prepared --seed 21
  ```

- [ ] **Kiên, Khanh, Điệp, Bảo:** Dry-run bằng các lệnh dưới đây trên cấu hình CVAT của từng người. Sau khi kiểm đúng đầu vào và phạm vi task, chạy lại với `--apply`. Chỉ đưa ảnh LaPa vào môi trường CVAT nội bộ được môn học cho phép; nếu chưa xác nhận môi trường thì vẫn làm được phần tổng hợp, không đưa ảnh thật lên dịch vụ ngoài.

| Người chạy | Lệnh dry-run theo mẫu README | Phạm vi cần kiểm trước khi tạo |
|---|---|---|
| Kiên | `python -m dms_lab create-tasks --clips c1` | State `g01-c1` và landmark `g01-c1` + `g01-c1r` |
| Khanh | `python -m dms_lab create-tasks --clips c2` | State `g01-c2` và landmark `g01-c2` + `g01-c2r` |
| Điệp | `python -m dms_lab create-tasks --clips c3` | State `g01-c3` và landmark `g01-c3` + `g01-c3r` |
| Bảo | `python -m dms_lab create-tasks --clips c1 --replica 2` | Theo `dms_lab/tasks.py:71–79` và `SUBMISSION.md`, tạo **2 task** đuôi `-r2`: state `g01-c1-r2` (video) và landmark `g01-c1-r2` (3 ảnh tổng hợp, không có `g01-c1r`) |

### Bước 1 · Chốt cách gán & làm Round 1 độc lập

- [x] **Bảo:** Soạn [guideline làm việc](../GUIDELINE.md) và tách quy tắc đã có trong gói khỏi phần chờ schema chính thức.
- [ ] **Bảo:** Khi có student repo, chốt thứ tự landmark, quy ước trái/phải, mã visibility và ranh giới đoạn state theo `dms-lab-v1.1`. Dùng ảnh pilot ngoài ba ảnh overlap nếu cần thảo luận trước.
- [x] **Bảo:** Ghi tọa độ nháp trên cả 3 ảnh replica 2, lưu riêng và loại khỏi commit. Đây chưa phải bản xuất CVAT; không chia sẻ nháp trước khi cả hai bản gán được khóa.
- [x] **Khanh:** Hoàn tất và xuất hai task c2. Kiểm lại từ ZIP đọc đủ 480 frame, 4 hộp mặt và 200 điểm. [Hai ZIP cho Kiên](../round1/c1-c3/c2.md).
- [ ] **Kiên, Điệp:** Tạo và gán task state/landmark clip mình sở hữu; kiểm `driver_id`, `face_uid` và đúng khuôn mặt LaPa theo tọa độ trong [README gói G01](../README_day21-g01.md).
- [ ] **Kiên & Bảo:** Gán 3 ảnh overlap độc lập theo cùng guideline; không trao đổi lựa chọn nhãn hoặc xem bản của nhau trước khi khóa và xuất hai bản Round 1. Bàn giao hai bản gốc cho Khanh, không ghi đè sau khi sửa.

### Bước 2 · Đo IAA, phân xử & Round 2

- [x] **Trên máy Khanh, ngày 07/12/2026.** Đã xuất bản trước/sau c1 và c3, kiểm 4 ảnh landmark c3, tái kiểm state, đo hai lượt c1 cục bộ trên 150 cặp điểm và ghi quyết định cho từng cờ QC. [Bàn giao và kết quả](../round2/README.md).

- [ ] **Khanh:** Ghép hai bản theo tên ảnh, không theo thứ tự frame nội bộ của task. Đo IAA trên 3 ảnh tổng hợp `g01-c1` theo rubric; ghi rõ số ảnh/cặp điểm đủ điều kiện và bất đồng về khả năng quan sát nếu schema có thuộc tính này. Không tính ảnh LaPa, state hay bản đã phân xử vào IAA này.
- [x] **Điệp (07/12/2026):** Kiểm chéo độc lập **480 frame state `g01-c1`** (`dms_lab` CLI + đo pixel từng frame, 0 mismatch) và nghiệm thu pixel **480 frame `g01-c3` + 3 ảnh anchor PNG**; lập [phiếu QC `g01-c1`](../round2/qc-form-c1.csv) (13/18 mục pass, 5 mục landmark `n/a` chờ ZIP kênh riêng), chuẩn hóa [review-log-standard.csv](../round2/review-log-standard.csv) (19 dòng đủ 18 cột `ISSUE_COLS`), tổng hợp 21 ca biên & khung phân xử overlap tại [edge-cases-adjudication.csv](../round2/edge-cases-adjudication.csv), tính [qc-summary.json](../round2/qc-summary.json) bằng `dms_lab qc` và bàn giao [gói Bonus Checker](../bonus/README.md) (14/14 pytest pass). [Chi tiết bàn giao Điệp](../round2/diep-handover.md).
- [ ] **Điệp:** Sau khi Khanh ghi nhận IAA trên cặp **độc lập** Kiên–Bảo (`-r2` gồm cả state và landmark), phân xử các dòng `OV-01`–`OV-04` trong [edge-cases-adjudication.csv](../round2/edge-cases-adjudication.csv) và kiểm trực tiếp ZIP landmark `c1`/`c3` (cập nhật 5 dòng `n/a` ở `qc-form-c1.csv`) khi nhận qua kênh riêng; xác nhận nguồn bản gán gốc `c3` nếu có bản CVAT riêng khác task 38/39.
- [x] **Khanh:** Rà c3 trên CVAT local, sửa hai cụm môi ở ảnh 170 và 217, xuất lại và đối chiếu kết quả sau sửa. [Phiếu QC c3/c3r](../round2/qc-form-c3.csv).
- [ ] **Kiên:** Kiểm chéo `g01-c2` theo bảng phân vai (điền `qc-form-c2.csv` 18 mục); gửi lỗi cho Khanh sửa nếu có, rồi xác nhận lại trên bản xuất cuối.

### Bước 3 · Chốt báo cáo & gói nộp

- [x] **Khanh:** Chuẩn bị gói ZIP c2/c3, phiếu QC, nhật ký và [bảng so sánh c1 trên hai lượt local](../round2/overlap-c1.csv) cho trưởng nhóm.
- [x] **Điệp:** Bàn giao [diep-handover.md](../round2/diep-handover.md), [qc-form-c1.csv](../round2/qc-form-c1.csv), [review-log-standard.csv](../round2/review-log-standard.csv), [edge-cases-adjudication.csv](../round2/edge-cases-adjudication.csv), [qc-summary.json](../round2/qc-summary.json) và [bonus/](../bonus/README.md) cho trưởng nhóm.
- [ ] **Khanh** gửi bảng IAA Kiên–Bảo và mẫu số khi nhận được hai bản độc lập (`state-r2` + `landmark-r2`); **Điệp** chốt phân xử `OV-01`–`OV-04` sau khi có IAA độc lập; **Kiên, Khanh, Điệp** gửi bản xuất cuối cho Bảo theo phạm vi được phép.
- [ ] **Bảo:** Điền [báo cáo nhóm](REPORT.md) bằng kết quả thật, kiểm đủ artifact theo đề Day21 và rà quyền chia sẻ trước khi nộp. Không đóng gói ảnh LaPa để phân phối; kiểm bản export không nhúng ảnh ngoài ý muốn.

---

## 4. Bảng sở hữu sản phẩm bàn giao

Đây là danh mục theo dõi nội bộ; tên tệp và hạng mục bắt buộc cần đối chiếu đề Day21.

| Sản phẩm | Người chịu trách nhiệm | Tiêu chí bàn giao |
|---|---|---|
| [Bảng đối chiếu task và dữ liệu](REPORT.md#32-gán-nhãn-round-1-trên-cvat) | **Bảo** lập bảng; từng người xác nhận task mình tạo | Tên/ID task, loại task, clip, số ảnh hoặc frame, phiên bản guideline |
| Bản xuất state và landmark chính | **Kiên**, **Khanh**, **Điệp** | 3 bộ state và 3 bộ landmark chính; đúng mapping, định danh và định dạng đề yêu cầu |
| Hai bản gán overlap và bảng IAA | **Kiên**, **Bảo** xuất bản gốc; **Khanh** đo | Chỉ 3 ảnh tổng hợp trùng nhau, hai bản gốc còn nguyên, có mô tả chỉ số và mẫu số |
| Log ca biên, phân xử và QC | **Điệp** tổng hợp; mỗi reviewer góp kết quả | Có vị trí lỗi, căn cứ xử lý, người sửa và kết quả tái kiểm |
| [Báo cáo tổng hợp](REPORT.md) và gói nộp | **Bảo** | Số liệu khớp bản xuất, các hạng mục chưa đạt được ghi rõ và không phân phối ảnh LaPa |

---

## 5. Quy tắc tra nhanh

1. **Track state:** Dùng `driver_id=drv-g01` cho cả 3 clip; tra mốc đổi trạng thái theo dòng video trong bảng ánh xạ.
2. **Face box:** Dùng `face_uid=<clip_id>-drv`; ví dụ `g01-c1-drv` cho ảnh tổng hợp và `g01-c1r-drv` cho ảnh thật. Với LaPa, đặt `role=driver` và chỉ gán mặt mục tiêu theo tọa độ README, không gán những người khác trong ảnh.
3. **Overlap:** Giữ riêng bản gốc độc lập và bản đã sửa/phân xử. Gói không có gold cung cấp sẵn; bản nhóm phân xử nếu có không được mô tả là gold của đề.
4. **Chốt chất lượng:** Không áp mã lỗi, ngưỡng điểm hoặc quy tắc Release/Hold/Rework của Day20 cho Day21 khi chưa có căn cứ từ đề.
