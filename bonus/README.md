# Bonus QC Checkers (Chỉ đọc) — Day 21 · DMS · Nhóm G01

Tác giả: **Nguyễn Tuấn Điệp (`2A202603057`)** · Nhóm **`day21-g01`**  
Tuân thủ giao diện `dms_lab.student_extensions.protocol.Extension` ([STUDENT_LAB.md §8](https://github.com/VinUni-AI20k/K5-Track2-Day21-DMS)): **chỉ đọc (read-only)**, **không tự sửa nhãn**, tiền tố rule `X_*`, chạy trực tiếp qua `python -m dms_lab.student_extensions.run`.

Chọn **2 hướng (tối đa theo đề):**
1. **Hướng A — Geometry** ([geometry_checker.py](geometry_checker.py)): kiểm tra hình học & topology 50 điểm landmark bất biến theo tỷ lệ (không dùng ngưỡng pixel cố định).
2. **Hướng B — Temporal** ([temporal_checker.py](temporal_checker.py)): phát hiện nhảy nhãn 1–2 frame, sự kiện bị ngắt, đoạn sát ngưỡng sự kiện, lỗi quên keyframe (`half` kéo dài) và mâu thuẫn `gaze` khi nhắm mắt.

---

## 1. Tài liệu kỹ thuật tham khảo đã đọc

1. **de Berg, M., Cheong, O., van Kreveld, M., & Overmars, M. (2008).** *Computational Geometry: Algorithms and Applications* (3rd ed.), Ch. 2 — thuật toán kiểm tra cắt đoạn thẳng thực sự (*proper segment intersection*) bằng tích có hướng có dấu (*signed orientation*) và kiểm tra điểm trong đa giác (*even-odd ray casting*).
2. **CVAT Documentation — Skeletons & CVAT 1.1 formats:** <https://docs.cvat.ai/docs/annotation/manual-annotation/shapes/skeletons/> và <https://docs.cvat.ai/docs/dataset_management/formats/> — quy ước `outside` / `occluded`, thứ tự đỉnh trong cụm kín (`closed=true`) và track interpolation.
3. **Soukupová, T., & Čech, J. (2016).** *Real-Time Eye Blink Detection using Facial Landmarks* (CVWW 2016) — đặc trưng thời lượng chớp mắt (~100–333 ms ≈ 3–10 frame @ 30 fps) làm cơ sở chọn ngưỡng phát hiện flicker (`≤ 2 frame` = 67 ms) và drift `eye=half` kéo dài (`≥ 2,0 s` = 60 frame).

---

## 2. Danh sách luật (`X_*`) & nguyên lý

### 2.1. Hướng A — `g01-geometry-checker` ([geometry_checker.py](geometry_checker.py))

| Rule ID | Severity | Đối tượng | Ngưỡng chuẩn hóa (không fix px) | Ghi chú |
|---|---|---|---|---|
| `X_GEO_SELF_INTERSECT` | `error` | 4 cụm kín (`mattrai`, `matphai`, `moingoai`, `moitrong`) | `eps = 1e-6 × span²` | Chỉ bắt **cắt thực sự** giữa 2 cạnh không kề; điểm chạm nhau hoặc **cộng tuyến** khi mắt nhắm / môi khép **không** báo nhầm (đạt **T06**, bắt **T07**). |
| `X_GEO_INNER_OUTSIDE_OUTER` | `error` | `moitrong` (`p42..p49`) trong `moingoai` (`p30..p41`) | `tol = 0,02 × span(moingoai)` | Ray-casting + khoảng cách tới cạnh; xử lý riêng môi khép phẳng (`area ≤ 1e-4 × span²`). Bắt **T08** bất biến cỡ mặt (`0,25×` đến `5,0×`). |
| `X_GEO_ORDER_REVERSAL` | `review` | `longmaytrai/phai`, `songmui`, cực góc mắt/môi, đảo trái–phải | `tol = 0,03 × span`, roll `≤ 35°` | Bắt đảo thứ tự trên polyline hở (`p1↔p3`, `p10↔p13`) và lỗi nhầm trái/phải theo người thay vì theo ảnh (`p14.x > p26.x`). |
| `X_GEO_VISIBLE_OUTSIDE_BOX` | `review` | Điểm `visibility=visible` so với `face` box cùng group | `margin = 0,05 × diag(face_box)` | Bổ sung cho baseline `OUT_OF_FRAME_VISIBLE` (chỉ kiểm khung ảnh `W×H`). |

### 2.2. Hướng B — `g01-temporal-checker` ([temporal_checker.py](temporal_checker.py))

| Rule ID | Severity | Đối tượng | Ngưỡng theo `fps` | Giá trị thực tế |
|---|---|---|---|---|
| `X_TMP_FLICKER` | `review` | 6 trường state (`eye_left/right/eye/mouth/head/gaze`) | Chuỗi `A → B (≤2f) → A` | **Không** báo nhầm chuyển tiếp đơn điệu `open → half (1f) → closed` (vì `A ≠ C`). |
| `X_TMP_BROKEN_EVENT` | `review` | `eyes_closed`, `yawn`, `phone` | Khe hở quan sát được `1–2f`, gộp lại `≥ ngưỡng` | Không bắc cầu qua `unknown`/`occluded`/`outside` (đúng guideline §4.2). |
| `X_TMP_NEAR_THRESHOLD` | `review` | Đoạn bằng chứng không chạm biên clip | Thiếu `1–2f` (`eyes_closed`: `14–15f`) hoặc `1–3f` (`yawn/phone`: `27–29f`) | Tạo hàng đợi ưu tiên rà biên cho reviewer vì lệch ±1 frame đổi hẳn TP/FP. |
| `X_TMP_LONG_HALF_EYE` | `review` | `eye=half` liên tục | `≥ 2,0 s` (`≥ 60f` @ 30 fps) | **Bắt trúng lỗi quên keyframe `g01-c1` `294–467` (174f, chứa đoạn lỗi 171f `297–467`) ở Round 1** mà baseline `dms_lab check` bỏ sót hoàn toàn. |
| `X_TMP_GAZE_WHILE_CLOSED` | `review` | `eye_left=closed & eye_right=closed & gaze≠unknown` | Mọi đoạn liên tục `≥ 1f` | Kiểm nhất quán quy ước nội bộ (severity `review`, không ép `error`). |

---

## 3. Lệnh chạy lại (tái lập)

Chạy từ thư mục gốc repo (trỏ `PYTHONPATH` tới repo `K5-Track2-Day21-DMS` và thư mục chứa `bonus/`):

```powershell
$env:PYTHONPATH = "D:\2026\VinUni_Lv2\K5-Track2-Day21-DMS;."

# 1. Chạy toàn bộ 14 unit test (valid + seeded faults + scale invariance + read-only)
python -m pytest bonus/test_extensions.py -v

# 2. Chạy riêng từng extension qua CLI chính thức của dms_lab
python -m dms_lab.student_extensions.run --module bonus.geometry_checker --input work/after --out reports/x_geo
python -m dms_lab.student_extensions.run --module bonus.temporal_checker --input work/after --out reports/x_tmp

# 3. Chạy trọn bộ thực nghiệm đối chứng (benchmark + fixtures + G01 before/after)
python bonus/run_experiments.py --dms-repo D:\2026\VinUni_Lv2\K5-Track2-Day21-DMS
```

*(Khi gom vào fork nộp bài `submission/bonus/`, chép nguyên thư mục `bonus/` này sang `submission/bonus/` và thêm `submission` vào `PYTHONPATH`.)*

---

## 4. Kết quả thực nghiệm

Nguồn JSON đầy đủ: [results/experiment_summary.json](results/experiment_summary.json).

### 4.1. Unit test (`pytest`)
- **14 / 14 PASSED** (`0.17 s`): kiểm tra `Extension` Protocol, tiền tố `X_*`, tính **chỉ đọc** (deep-copy bất biến), **T06** (mắt nhắm + môi khép = 0 cờ), **T07** (đảo `p16↔p20`), **T08** (`p44` ra ngoài `moingoai`), bất biến tỷ lệ `0.25×`–`5.0×`, `outside` rỗng tọa độ, chuyển tiếp `open→half(1f)→closed`, flicker, broken event (không bắc cầu qua `unknown`), near-threshold `15f`/`29f` (loại `partial_end`), `long_half_eye` và `gaze_while_closed`.

### 4.2. Benchmark đối chứng có nhãn lỗi cấy (valid + invalid)

| Checker | Tổng ca | TP | FP | FN | TN | Precision | Recall | F1 | Thời gian |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `g01-geometry-checker` (Option A) | 21 | 10 | 0 | 1 | 10 | **1.0000** | **0.9091** | **0.9524** | 7.86 ms |
| `g01-temporal-checker` (Option B) | 16 | 8 | 2 | 0 | 6 | **0.8000** | **1.0000** | **0.8889** | 10.11 ms |

### 4.3. Kết quả chạy trên dữ liệu thật nhóm G01 (1.440 frame + 200 điểm `c2`) & `fixtures/public`

| Tập dữ liệu | Geometry flags | Temporal flags | Chi tiết theo rule |
|---|---:|---:|---|
| **G01 Round 1 (`before`)** | 0 | **9** | `X_TMP_LONG_HALF_EYE`: **1** (`c1:294–467`, 174f); `X_TMP_GAZE_WHILE_CLOSED`: **5** (`c1`: 4 đoạn, `c3`: 1 đoạn); `X_TMP_NEAR_THRESHOLD`: **3** (`c1` yawn 29f, `c2` phone 29f, `c3` eyes_closed 15f) |
| **G01 Round 2 (`after`)** | 0 | **3** | Giảm 6/9 cờ (hết toàn bộ `LONG_HALF_EYE` & `GAZE_WHILE_CLOSED`); còn đúng **3** cờ ưu tiên kiểm biên `X_TMP_NEAR_THRESHOLD` (`c1:331–359`, `c2:267–295`, `c3:15–29`) đã được xác minh từng pixel |
| `fixtures/public/clean` | 0 | 2 | `X_TMP_GAZE_WHILE_CLOSED`: 2 (do fixture mẫu đặt `gaze=road` khi `eye=closed`) |
| `fixtures/public/corrupt` | 0 | 2 | `X_TMP_GAZE_WHILE_CLOSED`: 2 (các lỗi của `corrupt` là enum/schema đã thuộc baseline `dms_lab check`) |

Báo cáo CSV/JSON/HTML sinh trực tiếp từ `dms_lab.student_extensions.run` lưu trong:
- [results/g01_before_tmp/issues.csv](results/g01_before_tmp/issues.csv) · [results/g01_before_tmp/report.html](results/g01_before_tmp/report.html)
- [results/g01_after_tmp/issues.csv](results/g01_after_tmp/issues.csv) · [results/g01_after_tmp/report.html](results/g01_after_tmp/report.html)
- [results/g01_after_geo/summary.json](results/g01_after_geo/summary.json)

---

## 5. Phân tích False Positive (FP) / False Negative (FN) & Hạn chế

1. **FN thật trên Geometry (`fault_collinear_closed_eye_swap`, `Recall = 0.9091`):** Khi mắt khép hoàn toàn thành đường ngang phẳng (`dy = 0`) và người gán đảo `p15 ↔ p17`, mọi định thức hướng `orient(...) = 0`, nên phép kiểm cắt đoạn thực sự (*proper crossing*) **cố ý không nổ cờ** để đảm bảo 0 FP trên ca hợp lệ **T06**. *Hướng cải tiến:* bổ sung kiểm tra đơn điệu 1D hình chiếu dọc trục `p14→p18` cho mi trên (`p14 ≤ p15 ≤ p16 ≤ p17 ≤ p18`) và mi dưới (`p18 ≥ p19 ≥ p20 ≥ p21 ≥ p14`).
2. **FP thật trên Temporal (`Precision = 0.8000`, 2 ca):**
   - `valid_unknown_gap_no_bridge`: khe `unknown` 1 frame (chớp mờ thoáng qua) giữa hai đoạn `closed` được `X_TMP_BROKEN_EVENT` bỏ qua đúng quy tắc, nhưng bị `X_TMP_FLICKER` gắn cờ `review` (`closed → unknown(1f) → closed`). *Hướng cải tiến:* thêm tùy chọn bỏ qua `mval in UNOBSERVABLE` khi đã có `review_reason ∈ {blur, occlusion}`.
   - `valid_fast_mirror_glance_2f`: liếc gương siêu nhanh 2 frame (67 ms) có dạng giống hệt flicker `road → mirror(2f) → road`. Vì checker chỉ phát cờ `review` (không tự sửa), reviewer vẫn là người chốt sau khi xem video.
3. **FP phụ thuộc quy ước trên `X_TMP_GAZE_WHILE_CLOSED`:** Trên `fixtures/public/clean` (2 cờ), tác giả mẫu giữ `gaze=road` khi `eye=closed`, khác quy ước bảo thủ `gaze=unknown` của nhóm G01. Do đó rule này giữ mức `review` để nhóm kiểm soát tính nhất quán nội bộ thay vì coi là lỗi schema.
4. **Phạm vi dữ liệu landmark đã kiểm:** Trong repo Git chỉ có ZIP landmark của `g01-c2` (4 ảnh, 200 điểm, 0 cờ); hai ZIP landmark `g01-c1` và `g01-c3` (8 ảnh, 400 điểm) cần chạy lại `g01-geometry-checker` ngay khi gom đủ 6 ZIP tại máy nhóm trưởng.
