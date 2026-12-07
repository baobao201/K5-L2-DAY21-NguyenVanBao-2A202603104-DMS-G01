# Bàn giao phần việc của Điệp · Day 21 · DMS Nhóm G01

- **Thành viên:** Nguyễn Tuấn Điệp · **Mã học viên:** `2A202603057` · **Lớp:** L2A
- **Ngày hoàn tất kiểm chứng:** 07/12/2026
- **Công cụ kiểm chứng:** Bộ CLI chính thức `dms_lab` (`K5-Track2-Day21-DMS`, guideline `dms-lab-v1.1`), `ffprobe`/`ffmpeg`, `scripts/check_package.py` và 2 bonus extension chỉ đọc trong [bonus/](../bonus/README.md).

---

## 1. Bảng kiểm toán tiến độ toàn bộ phần việc của Điệp

| Đầu việc (theo [TEAM.md](../report/TEAM.md)) | Trạng thái | Sản phẩm đã tạo / kiểm chứng | Điểm phụ thuộc ngoài repo Git |
|---|---|---|---|
| **Round 1 · Chủ clip `g01-c3` (che khuất)** | Đã nghiệm thu state + ảnh PNG gốc; chờ xác nhận nguồn bản gán gốc | Đối chiếu toàn bộ 480 frame `g01-c3.mp4` + zoom 3 ảnh `f00095`, `f00170`, `f00217` (mục 2) | **Cần Điệp xác nhận rõ nguồn bản `c3` Round 1** (bản trong repo xuất từ task 38/39 máy Khanh) và nhận `day21-g01-landmark-g01-c3.zip` qua kênh riêng + ảnh `g01-c3r` từ gói môn học để kiểm XML landmark trực tiếp. |
| **Round 2 · Kiểm chéo `g01-c1` (mệt mỏi)** | Hoàn tất **100% phần video state** (13/18 mục QC pass; 5 mục landmark ghi `n/a` chờ ZIP) | [qc-form-c1.csv](qc-form-c1.csv) (18 dòng chuẩn A/B) | Chưa có `day21-g01-landmark-g01-c1.zip` & ảnh `g01-c1r` trong repo Git; cập nhật 5 dòng `n/a` ngay khi nhận ZIP qua kênh riêng. |
| **Round 2 · Phân xử Overlap `g01-c1` (Kiên–Bảo)** | **Sẵn sàng khung & quy tắc**; bị chặn đầu vào độc lập | Dòng `OV-01`–`OV-04` trong [edge-cases-adjudication.csv](edge-cases-adjudication.csv) | Chưa có cặp bản xuất độc lập đã khóa của Kiên và Bảo (`overlap-c1.csv` hiện là 2 lượt local trên máy Khanh). **Không bịa phân xử.** |
| **Round 2 · Tổng hợp Log Ca biên & QC toàn nhóm** | **Hoàn tất** (tổng hợp đủ `c1`, `c2`, `c3` + 21 ca biên) | [edge-cases-adjudication.csv](edge-cases-adjudication.csv) · [review-log-standard.csv](review-log-standard.csv) · [qc-summary.json](qc-summary.json) | Kiên hoàn tất kiểm chéo `g01-c2` để đóng dòng `EC-15`. |
| **Bonus (+20 điểm rubric: công cụ + thực nghiệm)** | **Hoàn tất** (2 checker chỉ đọc, 14/14 pytest pass) | [bonus/README.md](../bonus/README.md) · `geometry_checker.py` · `temporal_checker.py` | Chạy bổ sung `geometry_checker` trên landmark `c1`/`c3` khi Bảo gom đủ 6 ZIP. |

---

## 2. Xác nhận & nghiệm thu `g01-c3` (Chủ clip: Điệp)

Đã giải mã toàn bộ **480 frame** [g01-c3.mp4](../prepared/g01-c3.mp4), so sánh `annotations.xml` giữa Round 1 (`zip:61cba6781e58`, `xml:2c2b5d0cd3c6`) và Round 2 (`zip:8fea38cb0cfe`, `xml:817f35766f3a`), đồng thời kiểm tra ảnh phóng to 3 anchor tổng hợp:

| Mốc frame / ảnh | Bằng chứng pixel đo trực tiếp | Trạng thái Round 2 | Kết luận của Điệp |
|---|---|---|---|
| `14`, `15–29`, `30–32` | Sclera (mắt trái/phải): `f13=53/48` → `f14=5/5` (half) → `f15..29=0/0` (**15f closed**) → `f30..32=5/5` (half) → `f33=53/48` | `eye=closed` 15–29, `eyes_closed_event=false` (15f = 0,500 s, ngưỡng strict `> 0,5 s` = `≥ 16f`) | **Đồng thuận** sửa `EVENT_DURATION-1958daf239` |
| `70–99` & `349–381` | Pixel khẩu trang xanh (`B−R > 25`): `70–99` ~`12.766 px` (`f69/100=0`); `349–381` ~`12.192 px` (`f348/382=0`) | `mouth=occluded`, `yawn_event=unknown`, `review_reason=occlusion`, `can_review=true` | **Đồng thuận** |
| `127–135` | Độ nét Laplacian giảm `5.56 (f126) → 5.17 (f127) → 3.06–3.94 (f128..135) → 7.77 (f136)` | `eye/gaze/eyes_closed_event/phone_event=unknown`, `blur`, `can_review=true`; giữ `mouth=closed`, `head=front` | **Đồng thuận** |
| `164–177` | Cột da cánh tay (`y=400..470`): `2.094 px` (`f163/178=374 px`), mắt phải ảnh mở rõ | `eye_left=occluded`, `eye=occluded`, `eyes_closed_event=unknown`, `gaze=unknown` | Đồng thuận `eye`; **mở mục EC-16** chốt `gaze` với `c1:140–147` |
| `217–246` | Kính tối (`gray < 35`): `5.692 px` (`f216=1.451`, `f247=1.448`), đủ 30 frame | `eye_left/eye_right/eye=occluded`, `gaze/eyes_closed_event/phone_event=unknown`, `occlusion` | **Đồng thuận** |
| `282–311` | Pixel tối trong miệng: `f281=159 → f282..311=1.173–1.174 (30f) → f312=155` | `mouth=yawn`, `yawn_event=true` (**confirmed**, đủ `≥ 30f`) | **Đồng thuận** |
| Box `face_state` `0–479` | Biên da mặt `f0`: `x=[212,428], y_top=189` | Nới từ `(236.4,187.6,415.7,360.5)` → `(211,188,430,387)` | **Đồng thuận** |
| Anchor `f00095.png` | Khẩu trang che `p12–p13`, `p30–p41`, `p42–p49` (**22 điểm**); `p10–p11` thấy rõ (`min_visible=2`) | Khanh báo `22 outside/mask`, `28 visible` | Khớp hình học ảnh PNG; chờ ZIP kiểm XML |
| Anchor `f00170.png` | So `f170` vs `f217`: tay dọc `x=[261,287]` **che** khóe môi ngoài `p30 (x=283)` nhưng **không che** khóe môi trong `p42 (x=294`, cách 7 px); bàn tay che kín `mattrai (p14–p21)` | `8 mattrai + p30 = 9 occluded/hand`; `p42` đổi sang `visible`; sửa `p42–p49` | **Đồng thuận 100%** (khớp `demo/expected/adjudication.yaml`); chờ ZIP kiểm tọa độ |
| Anchor `f00217.png` | Kính râm che kín 16 điểm mắt (`p14–p29`); môi mở khép `x_out=[283,357]`, `x_in=[294,346]` | `16 outside/sunglasses`; sửa `p42–p49` | Khớp hình học ảnh PNG; chờ ZIP kiểm tọa độ |

> **Xác nhận nguồn cần Điệp điền khi nộp:** Hiện tại cả `round1/c1-c3/day21-g01-state-g01-c3.zip` (commit `19a150d`) và `round2/state/day21-g01-state-g01-c3.zip` (task 38 máy Khanh) đều đã được kiểm chứng khớp pixel video 480/480 frame. Nếu Điệp có bản xuất gốc từ CVAT máy cá nhân khác task 38/39, gửi ZIP đó cho Bảo đối chiếu SHA-256 trước khi gắn tag `day21-submission`.

---

## 3. Kết quả kiểm chéo độc lập `g01-c1` (Reviewer: Điệp)

Chạy kiểm chứng trực tiếp bằng `python -m dms_lab normalize/check/compare` và đo pixel trên toàn bộ **480 frame** [g01-c1.mp4](../prepared/g01-c1.mp4):

- **Khớp pixel mắt 480/480 (0 mismatch):**
  - `open`: chiều cao hàng tối `18–20 px` (trái, `n=392`) / `18–21 px` (phải, `n=400`)
  - `half`: `11–12 px` (trái, `n=33`) / `10–12 px` (phải, `n=33`)
  - `closed`: `5–6 px` (trái, `n=55`) / `6 px` (phải, `n=47`)
- **Khớp pixel miệng 480/480 (0 mismatch):**
  - `talk` (`71–109`, 39f): dao động hình sin `154–413 px` (nền `f70=134`, `f110=135 px`).
  - `yawn` (`331–359`, **29f `< 30f`**): nhảy sắc từ `132 px (f330)` → `822–824 px (f331..359)` → `134 px (f360)` ⇒ `yawn_event=false`.
- **Sự kiện trên Round 2 (`zip:78c50614e5dd`, `xml:3448ffa5f8d8`):**
  - `eyes_closed` `18–33` (`16f`, `confirmed` — thu từ `16–35` ở R1, `tIoU = 4/5`, `start_err = 2`, `end_err = 2`)
  - `eyes_closed` `278–293` (`16f`, `confirmed`, `tIoU = 1/1`)
  - `eyes_closed` `468–479` (`12f`, `partial_end=1`, **`pending`** — giữ cờ review `EVENT_DURATION-af1e991e14`, loại khỏi positive)
- **Tổng số frame thay đổi R1 → R2 (9 trường chính):** **231 / 480 frame** (`16–17`: 2f, `18–33`: 16f, `34–35`: 2f, `140–147`: 8f, `193–195`: 3f, `196`: 1f, `278–293`: 16f, `297–467`: 171f lỗi drift `half→open`, `468–479`: 12f).
- **An toàn ZIP:** Đã kiểm toàn bộ 6 ZIP trong repo — chỉ chứa `annotations.xml`, **0 ảnh nhúng, 0 email/PII** trong `<owner>`/`<assignee>`.
- **Chi tiết 18 mục QC:** Xem [qc-form-c1.csv](qc-form-c1.csv).

---

## 4. Phát hiện quan trọng khi đối chiếu với repo đề `K5-Track2-Day21-DMS`

Các phát hiện dưới đây ảnh hưởng trực tiếp đến điểm chấm theo rubric **100 điểm** (`STUDENT_LAB.md §7`):

1. **⚠️ Sai lệch phạm vi `--replica 2` (ảnh hưởng mục *Độc lập + phân xử — 8 điểm*):**
   - Trong `dms_lab/tasks.py` (dòng 71–79) và `SUBMISSION.md` (dòng 23), lệnh `create-tasks --clips c1 --replica 2` tạo **2 task** (`day21-g01-state-g01-c1-r2` **+ video state** và `day21-g01-landmark-g01-c1-r2` **3 ảnh tổng hợp**), và `submission/exports/overlap/` yêu cầu **2 ZIP đuôi `-r2`**.
   - Trước đây nhóm mới dựa vào ghi chú ngắn trong `README_day21-g01.md` nên chỉ phân công Bảo gán 3 ảnh landmark. **Khuyến nghị:** Bảo bổ sung gán độc lập cả video `state-g01-c1-r2` (480 frame) rồi gửi cùng `landmark-g01-c1-r2` cho Khanh chạy `compare --intersect` và chuyển Điệp phân xử.
2. **⚠️ Nhất quán chéo quy ước `gaze` (`EC-16` & `EC-17` — mục *State 10đ* & *Hạn chế 4đ*):**
   - `EC-16`: Khi **1 mắt không thấy, 1 mắt mở rõ (`eye_right=open`)**, `g01-c1` `140–147` đặt `gaze=road`, còn `g01-c3` `164–177` đặt `gaze=unknown`. Nhóm cần chốt 1 luật duy nhất trước khi nộp.
   - `EC-17`: Khi **cả 2 mắt nhắm** (66 frame trên cả 3 clip), nhóm đặt nhất quán `gaze=unknown, phone_event=unknown` (chặt chẽ về bằng chứng), trong khi fixture mẫu `fixtures/public/clean/day21-g00-state-fx01.xml` để `gaze=road, phone_event=false`. Cả hai đều `0 error` với `dms_lab check`, nhưng cần nêu rõ quy ước này trong mục *Hạn chế* của `report.md` (hoặc đồng bộ nếu giảng viên xác nhận theo `fx01`).
3. **⚠️ Ảnh LaPa `g01-c2r` có 16 điểm `outside/sunglasses` (`EC-15` — mục *LaPa 2 điểm*):**
   - Theo `STUDENT_LAB.md §4.4`: *"Chấm: chỉ chấm vị trí điểm, so với nhãn gốc của LaPa... Điểm `outside` hoặc thiếu tính là sai vị trí."* Khanh & Kiên cân nhắc kiểm tra lại ảnh `g01-c2r` (ước lượng `occluded` nếu muốn tối ưu điểm vị trí LaPa, hoặc giữ `outside/sunglasses` đúng quy tắc ảnh tổng hợp §4.3 và giải thích rõ trade-off trong báo cáo).
4. **✅ Chuẩn hóa cột `review_log.csv` (mục *Review/fix có bằng chứng — 9 điểm*):**
   - `STUDENT_LAB.md §5` yêu cầu `review_log.csv` phải có `status` (`confirmed`/`fixed`/`false_positive`/`unresolved`), `decision` và `evidence_ref`. Điệp đã tạo sẵn [review-log-standard.csv](review-log-standard.csv) đủ **18 cột `ISSUE_COLS`** (19 dòng, không xóa [review-log.csv](review-log.csv) của Khanh) để copy thẳng vào `submission/qc/review_log.csv`.

---

## 5. Quyết định QC trước / sau (`dms_lab qc` — tách riêng mẫu số theo tầng)

Sinh tự động từ [qc-input-before.yaml](qc-input-before.yaml) và [qc-input-after.yaml](qc-input-after.yaml) bằng `python -m dms_lab qc` → [qc-summary.json](qc-summary.json):

| Tầng (mẫu số tách riêng) | Before (R1) | Tỷ lệ R1 | After (R2) | Tỷ lệ R2 | Ghi chú |
|---|---:|---:|---:|---:|---|
| `A_state_frames` (visible) | 299 / 1.432 | **20,88%** | 0 / 1.432 | **0,00%** | `299` khớp `dms_lab compare` trên 9 trường chính (`c1=231, c3=68, c2=0`; riêng lỗi mắt thuần túy là `215/1.432 = 15,01%`). `c2` (`472f`) chờ Kiên xác nhận. |
| `A_landmark_points` | 37 / 600 | **6,17%** | 0 / 600 | **0,00%** | `21` điểm thiếu (`qc-live.csv`) + `16` điểm `p42–p49` dời lại trên `c3:170, 217` (khóe lệch 7–8 px). 400 điểm `c1/c3` chờ kiểm ZIP trực tiếp. |
| `B_events` | 2 / 5 | **40,00%** | 0 / 4 | **0,00%** | R1: 3 TP + 2 FP (`c1` yawn 29f, `c3` eyes_closed 14f) + sót partial `c1:468–479`. R2: 3 confirmed + 1 pending (`c1:468–479`). |
| **Quyết định `dms_lab qc`** | **Hold** *(tỷ lệ thuộc Rework toàn lô)* | — | **Hold** *(đạt ngưỡng Release khi đủ điều kiện)* | — | Priority `Hold > Rework > Release`: giữ **Hold** do `reference_ok=false` (chờ overlap độc lập Kiên–Bảo + Kiên review `c2`). |

---

## 6. Khung phân xử Overlap `g01-c1` (sẵn sàng khi nhận cặp độc lập Kiên–Bảo)

Ngay khi nhận `agreement.json` từ Khanh (`python -m dms_lab compare --ref work/after --pred work/overlap --intersect --out qc/agreement.json`), Điệp sẽ điền `OV-01`–`OV-04` theo đúng 4 quy tắc cố định:
1. **Giữ nguyên bản gốc độc lập:** Không sửa đè ZIP trong `exports/overlap/` hay `exports/before/`.
2. **Video state (`OV-01`):** Đối chiếu từng frame bất đồng với độ mở mí (pixel hàng tối / sclera) và pixel miệng trên `g01-c1.mp4`; ưu tiên 3 frame liền kề trước/sau mốc chuyển; ngưỡng `eyes_closed ≥ 16f`, `yawn/phone ≥ 30f`.
3. **Landmark (`OV-02`–`OV-04`):** Chỉ phân xử các cặp điểm lệch **> ±5 px** (`visible`) / **> ±20 px** (`occluded`) hoặc bất đồng `visibility`. Chọn điểm gần biên nét ảnh gốc PNG nhất; với mắt nhắm (`f00024`, `f00292`, mắt trái `f00143`), mi trên và mi dưới trùng đường là hợp lệ.
4. **Không gọi bản phân xử là gold của đề:** Ghi rõ đây là *adjudicated group reference*.

---

## 7. Checklist gom `submission/` trên fork public (hỗ trợ Bảo chốt bài)

Theo `SUBMISSION.md`, nhóm nộp trên **fork public** của `VinUni-AI20k/K5-Track2-Day21-DMS` kèm tag `day21-submission` (tuyệt đối **không** commit ảnh LaPa, video `.mp4`, `.env`):

- [ ] `submission/README.md` — lệnh chạy lại `python -m dms_lab`, phiên bản (`CVAT 2.83.0, dms_lab 1.1.0, guideline dms-lab-v1.1`), bảng đóng góp có cột **Thành viên | Đóng góp**:

  | Thành viên | Vai trò | Đóng góp |
  |---|---|---|
  | Bảo (`2A202603104`) | Lead · Overlap `-r2` | Kiểm gói đầu vào (`check_package.py`), soạn `GUIDELINE.md`, gán độc lập `g01-c1-r2`, tổng hợp QA & chốt fork/tag nộp bài. |
  | Kiên | Annotator A (`c1`) · Reviewer `c2` | Phụ trách clip `g01-c1` (state + landmark `c1/c1r`), kiểm chéo `g01-c2` của Khanh. |
  | Khanh | Annotator B (`c2`) · Reviewer `c3` · Data/IAA | Gán `g01-c2` (0 cờ), chạy `preflight`/`normalize`/`check` trên CVAT, kiểm chéo & sửa `c3` (`qc-form-c3.csv`), rà state `c1`, đo IAA `compare --intersect`. |
  | Điệp (`2A202603057`) | Annotator C (`c3`) · Reviewer `c1` · Adjudicator · Bonus | Phụ trách & nghiệm thu `g01-c3`, kiểm chéo độc lập `g01-c1` (`qc-form-c1.csv`), chuẩn hóa `review-log-standard.csv`, tổng hợp log ca biên & khung phân xử (`edge-cases-adjudication.csv`), chạy `dms_lab qc` (`qc-summary.json`), xây dựng 2 bonus checker chỉ đọc (`bonus/`: Geometry + Temporal, 14/14 test pass). |

- [ ] `submission/manifest/` — `clips.csv`, `frame_map.csv`
- [ ] `submission/exports/before/` & `after/` — đủ **6 ZIP annotations-only mỗi thư mục** (đã rà sạch email/PII)
- [ ] `submission/exports/overlap/` — **2 ZIP độc lập `-r2`** (`state-g01-c1-r2.zip`, `landmark-g01-c1-r2.zip`)
- [ ] `submission/normalized/` — toàn bộ đầu ra `normalize` từ `exports/after/`
- [ ] `submission/qc/before/` & `after/` — `issues.csv`, `summary.json`, `report.html`
- [ ] `submission/qc/review_log.csv` — dùng [review-log-standard.csv](review-log-standard.csv)
- [ ] `submission/qc/qc_form.csv` — gộp 54 dòng (`qc-form-c1.csv` 18 dòng + `qc-form-c2.csv` của Kiên 18 dòng + `qc-form-c3.csv` 18 dòng)
- [ ] `submission/qc/agreement.json` & `qc_summary.json` — chạy lại từ cặp độc lập cuối cùng
- [ ] `submission/report.md` — tóm tắt 1–2 trang (lấy từ [REPORT.md](../report/REPORT.md) + mục 4 ở trên)
- [ ] `submission/bonus/` — chép toàn bộ thư mục [bonus/](../bonus/README.md) (mã nguồn, `test_extensions.py`, `run_experiments.py`, `results/`, `README.md`)
