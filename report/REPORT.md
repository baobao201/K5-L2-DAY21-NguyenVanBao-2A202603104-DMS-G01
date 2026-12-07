# Báo cáo tổng hợp Lab Ngày 21 — Gán nhãn DMS trên CVAT

## 1. Thông tin chung & Phân vai

- **Nhóm:** `day21-g01` · **Bảo** (trưởng nhóm), **Kiên**, **Khanh**, **Điệp**.
- **Phạm vi:** Gán trạng thái tài xế theo video (state) và điểm mốc khuôn mặt trên ảnh (landmark).
- **Trạng thái báo cáo:** Đã kiểm dữ liệu, đối chiếu repo đề `K5-Track2-Day21-DMS` (`dms_lab 1.1.0`), có guideline làm việc và nháp overlap riêng của Bảo. Khanh đã bàn giao [hai ZIP Round 1 của g01-c2](../round1/c1-c3/c2.md) cho Kiên kiểm chéo và hoàn tất rà 6 task chính trên CVAT ([Round 2](../round2/README.md)). Điệp đã hoàn tất kiểm chéo độc lập **480 frame state `g01-c1`**, nghiệm thu pixel **`g01-c3` + 3 ảnh anchor PNG**, lập phiếu QC `c1`, chuẩn hóa log review 18 cột, tổng hợp 21 ca biên & khung phân xử, chạy `dms_lab qc` (`Hold` trung thực) và hoàn thiện 2 Bonus Checker chỉ đọc ([bàn giao của Điệp](../round2/diep-handover.md) · [bonus](../bonus/README.md)). Còn chờ: cặp overlap **độc lập** Kiên–Bảo (`-r2`), kiểm chéo `c2` của Kiên và đối chiếu ZIP landmark `c1`/`c3` qua kênh riêng. Phân công chi tiết ở [TEAM.md](TEAM.md).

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

Student repo ghi Codex thực hiện cả hai lượt local. IAA độc lập cần hai bản khóa riêng của Kiên và Bảo. Lưu ý đối chiếu từ `dms_lab/tasks.py` (dòng 71–79) và `SUBMISSION.md`: lệnh `create-tasks --clips c1 --replica 2` tạo **2 task đuôi `-r2`** (cả `state-g01-c1-r2` và `landmark-g01-c1-r2`, tương ứng 2 ZIP trong `submission/exports/overlap/`). Điệp đã lập sẵn khung phân xử (`OV-01`–`OV-04`) tại [edge-cases-adjudication.csv](../round2/edge-cases-adjudication.csv) và sẽ phân xử ngay sau khi Khanh đo `compare --intersect` trên cặp độc lập.

### 3.4. QA và bàn giao

| Phần kiểm | Kết quả trên CVAT của Khanh |
|---|---|
| State | Đủ 1.440 frame. Trên c1/c3, toàn bộ 960 frame và hộp mặt khớp bản đã rà. Ba sự kiện đạt ngưỡng và một đoạn c1 ở biên còn pending. |
| Landmark | Đủ 12 box và 600 điểm, mỗi ảnh 7 cụm cùng group. Đã bổ sung 21 điểm bị che ở c1/c3 và hiệu chỉnh hai cụm môi trong ở c3 frame 170, 217. C2 khớp bản đã giao. [Phiếu QC c3 của Khanh](../round2/qc-form-c3.csv). |
| QC trước → sau | Sáu task chính từ 3 error và 1 review xuống 0 error và 4 review. Ba cờ sau sửa thuộc các cụm bị che đã có điểm ước lượng. Cờ còn lại là c1 frame 468–479. Cả hai lượt có 0 blocker. |
| Bàn giao | [Vị trí ZIP trên máy Khanh](../round1/c1-c3/README.md) · [Các quyết định QC](../round2/qc-live.csv) · [Nhật ký rà video](../round2/review-log.csv). |
| Chốt nhóm | Điệp đã kiểm chéo state `c1` ([qc-form-c1.csv](../round2/qc-form-c1.csv), 13/18 `pass`, 5 mục landmark `n/a` chờ ZIP), nghiệm thu pixel `c3`, chuẩn hóa [review-log-standard.csv](../round2/review-log-standard.csv) và tổng hợp [edge-cases-adjudication.csv](../round2/edge-cases-adjudication.csv). Chờ Kiên kiểm `c2`, nhận cặp độc lập `-r2` Kiên–Bảo để Điệp phân xử `OV-01`–`OV-04`, Điệp xác nhận nguồn gốc `c3` + kiểm ZIP landmark `c1/c3` kênh riêng, và Bảo chốt gói `submission/` trên fork public. |

**Quyết định QC tách riêng mẫu số theo tầng** (chạy `python -m dms_lab qc` từ [qc-input-before.yaml](../round2/qc-input-before.yaml) & [qc-input-after.yaml](../round2/qc-input-after.yaml) → [qc-summary.json](../round2/qc-summary.json)):

| Tầng (không cộng mẫu số) | Round 1 (Before) | Tỷ lệ R1 | Round 2 (After) | Tỷ lệ R2 |
|---|---:|---:|---:|---:|
| `A_state_frames` (visible) | 299 / 1.432 | 20,88% | 0 / 1.432 | 0,00% |
| `A_landmark_points` | 37 / 600 | 6,17% | 0 / 600 | 0,00% |
| `B_events` | 2 / 5 | 40,00% | 0 / 4 | 0,00% |
| **Quyết định `dms_lab qc`** | **Hold** *(tỷ lệ thuộc Rework toàn lô)* | — | **Hold** *(chờ `reference_ok` & review `c2` để chuyển `Release`)* | — |

### 3.5. Bonus Checker chỉ đọc (Hướng A Geometry & Hướng B Temporal)

Điệp xây dựng 2 extension chỉ đọc tuân thủ `dms_lab.student_extensions.protocol.Extension` ([bonus/README.md](../bonus/README.md)), không tự sửa nhãn, chạy qua `python -m dms_lab.student_extensions.run`, đạt **14/14 pytest pass (`0,17 s`)**:

- **Option A — Geometry (`g01-geometry-checker`):** `X_GEO_SELF_INTERSECT`, `X_GEO_INNER_OUTSIDE_OUTER`, `X_GEO_ORDER_REVERSAL`, `X_GEO_VISIBLE_OUTSIDE_BOX` (100% bất biến tỷ lệ, không báo nhầm mắt nhắm/môi khép T06). Benchmark 21 ca: **Precision = 1,0000 · Recall = 0,9091 · F1 = 0,9524** (`7,86 ms`, 1 FN cộng tuyến mắt nhắm). Trên landmark `g01-c2` (200 điểm): `0` cờ.
- **Option B — Temporal (`g01-temporal-checker`):** `X_TMP_FLICKER`, `X_TMP_BROKEN_EVENT`, `X_TMP_NEAR_THRESHOLD`, `X_TMP_LONG_HALF_EYE`, `X_TMP_GAZE_WHILE_CLOSED`. Benchmark 16 ca: **Precision = 0,8000 · Recall = 1,0000 · F1 = 0,8889** (`10,11 ms`, 2 FP đã phân tích). Trên dữ liệu thật G01 (1.440 frame): **Round 1 phát 9 cờ → Round 2 còn 3 cờ** (`X_TMP_NEAR_THRESHOLD` tại `c1:331–359`, `c2:267–295`, `c3:15–29`); đặc biệt **bắt trúng lỗi drift quên keyframe `g01-c1` `294–467` (174f)** mà baseline `dms_lab check` bỏ sót hoàn toàn.

---

## 4. Bài học, Hạn chế & Retro cuối buổi

1. **Trạng thái mắt và khả năng quan sát là hai việc khác nhau.** [Frame 170 của c3](../prepared/anchors/g01-c3_f00170.png) cho thấy bàn tay che kín `mattrai` (`p14–p21`), còn phần tay dọc `x=[261,287]` che khóe môi ngoài `p30` (`x=283`) nhưng **không** che khóe môi trong `p42` (`x=294`, cách 7 px). Giữ 8 điểm mắt ở `occluded/hand` (chấp nhận `VISIBILITY_MIN` là `false_positive`, khớp `demo/expected/adjudication.yaml`).
2. **Ảnh xám có thể ảnh hưởng cách đọc tín hiệu hướng nhìn.** Dùng [frame 179 của c2](../prepared/anchors/g01-c2_f00179.png) khi thảo luận QC; đối chiếu với các frame liền kề trước khi chốt mốc state, không suy ra trạng thái của cả đoạn từ một ảnh.
3. **Giới hạn mẫu IAA & yêu cầu nguồn độc lập:** Hai lượt `g01-c1` trên máy Khanh không được dùng thay IAA độc lập Kiên–Bảo. Ba ảnh overlap chỉ thuộc 1 clip tổng hợp, không đại diện cho ảnh thật LaPa hay kịch bản che khuất/ảnh xám.
4. **Hạn chế quy ước chéo `gaze` (`EC-16`, `EC-17`):**
   - Khi **1 mắt không thấy, 1 mắt mở rõ (`eye_right=open`)**: `c1:140–147` đặt `gaze=road`, còn `c3:164–177` đặt `gaze=unknown` — nhóm cần chốt 1 luật duy nhất trước khi nộp.
   - Khi **2 mắt khép kín** (66 frame cả 3 clip): nhóm đặt nhất quán `gaze=unknown, phone_event=unknown` (không đoán đồng tử), khác với `fixtures/public/clean/day21-g00-state-fx01.xml` (`gaze=road, phone_event=false`). Cần ghi rõ trong `submission/report.md`.
5. **Trade-off ảnh thật LaPa `g01-c2r` (`EC-15`):** `g01-c2r` hiện có 16 điểm mắt `outside/sunglasses` (hợp lệ §4.3), nhưng `STUDENT_LAB.md §4.4` chấm vị trí 50 điểm trên LaPa (ngưỡng 8% `p14–p26`) và tính điểm `outside`/thiếu là sai vị trí. Kiên và Khanh cần chốt giữ hay ước lượng `occluded`.
6. **Phạm vi dữ liệu trong repo Git:** Hai ZIP landmark `c1`/`c3` chuyển qua kênh riêng và 3 ảnh LaPa nằm ngoài Git (theo [ATTRIBUTION.md](../ATTRIBUTION.md)), nên 5 mục landmark trong [qc-form-c1.csv](../round2/qc-form-c1.csv) đang để `n/a` chờ kiểm cục bộ.

---

## 5. Phiên bản, lệnh tái lập & bảng đóng góp (sẵn sàng cho `submission/README.md`)

- **Phiên bản:** `CVAT 2.83.0` (máy Khanh), `dms_lab 1.1.0`, `guideline dms-lab-v1.1`, `Python 3.12.10`.
- **Lệnh kiểm chứng cốt lõi:**

  ```powershell
  python scripts/check_package.py
  python -m dms_lab normalize --input exports/after --out work/after --manifest manifests
  python -m dms_lab check --input work/after --out reports/after
  python -m dms_lab compare --ref work/after --pred work/before --out qc/compare_before_after.json
  python -m dms_lab qc --before round2/qc-input-before.yaml --input round2/qc-input-after.yaml --out round2/qc-summary.json
  python -m pytest bonus/test_extensions.py -v
  python bonus/run_experiments.py --dms-repo <path-to-K5-Track2-Day21-DMS>
  ```

| Thành viên | Vai trò | Đóng góp |
|---|---|---|
| Bảo (`2A202603104`) | Trưởng nhóm · Overlap `-r2` | Kiểm dữ liệu đầu vào (`check_package.py`), soạn `GUIDELINE.md`, gán độc lập `g01-c1-r2`, tổng hợp QA & chốt fork/tag nộp bài. |
| Kiên | Annotator A (`c1`) · Reviewer `c2` | Phụ trách `g01-c1` (state + landmark `c1/c1r`), kiểm chéo `g01-c2` của Khanh. |
| Khanh | Annotator B (`c2`) · Reviewer `c3` · Data/IAA | Gán `g01-c2` (0 cờ), chạy `preflight`/`normalize`/`check`, kiểm chéo & sửa `c3` (`qc-form-c3.csv`), rà state `c1`, đo IAA `compare --intersect`. |
| Điệp (`2A202603057`) | Annotator C (`c3`) · Reviewer `c1` · Adjudicator · Bonus | Phụ trách & nghiệm thu pixel `g01-c3`, kiểm chéo độc lập `g01-c1` (`qc-form-c1.csv`), chuẩn hóa `review-log-standard.csv`, tổng hợp 21 ca biên & khung phân xử (`edge-cases-adjudication.csv`), chạy `dms_lab qc` (`qc-summary.json`), xây dựng 2 Bonus Checker (`bonus/`: Geometry + Temporal). |
