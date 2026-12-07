# Day 21 · Nhóm G01 — Bàn giao bài làm

Đã chuyển dữ liệu và các bản làm trước đó sang cấu trúc của [đề Day21](../STUDENT_LAB.md). Đây là bản bàn giao đang hoàn thiện, chưa phải bộ nộp cuối theo [SUBMISSION.md](../SUBMISSION.md). Xem [báo cáo nhóm](report.md) để biết kết quả đã kiểm được.

**Phiên bản:** toolkit `dms-lab 1.1.0`, guideline `dms-lab-v1.1`, định dạng **CVAT 1.1**. Lượt kiểm trước trên máy Khanh ghi nhận **CVAT 2.83.0**. Lượt chuyển repo này chỉ kiểm offline, không tạo/sửa task CVAT.

## Phân công và đóng góp

| Thành viên | Đóng góp / phần việc đang giữ |
|---|---|
| A · Kiên | Phụ trách state và landmark c1. Cần xác nhận nguồn bản c1 và duyệt hình/nhãn c2; phiếu hiện đã có bước kiểm kỹ thuật trên các ZIP c2 Before, chưa thay cho xác nhận của Kiên. |
| B · Khanh | Bàn giao state và landmark c2; rà state c1/c3, ghi [phiếu QC c3](qc/qc_form.csv) và [nhật ký rà video](qc/state-review-log.csv); phụ trách đo đồng thuận khi nhận đủ hai nguồn độc lập. |
| C · Điệp | Kiểm chéo đủ 480 frame state c1; nghiệm thu state c3 và 3 ảnh tổng hợp; bàn giao [nhật ký QC](qc/review_log.csv), [21 ca biên](qc/edge_cases_adjudication.csv), [QC tạm thời](qc/qc_summary.json) và [bonus chỉ đọc](bonus/README.md). Còn xác nhận nguồn bản gán c3, kiểm ZIP landmark c1/c3 và phân xử overlap khi có cặp độc lập. |
| D · Bảo *(lead)* | Kiểm gói G01, điều phối và gom bài. Bảo đã tạo bộ nhãn c1-r2 ngoại tuyến (480 frame state và 150 điểm landmark tổng hợp), lưu riêng để rà; chưa có hai ZIP CVAT độc lập chính thức. Bảo phụ trách replica 2, chốt QA và nộp. |

Không dùng tên người phụ trách để suy ra người đã gán một ZIP. Bản c1/c3 gom được từ máy Khanh vẫn cần Kiên/Điệp xác nhận nguồn. Bộ nhãn gán ngoại tuyến từ pixel tổng hợp lưu ở ngoài Git, không phải bản xuất CVAT hay bằng chứng gán độc lập của Kiên–Bảo.

## Dữ liệu và bản xuất

- Gói lớp ở `data/` (ngoài Git), gồm 3 video tổng hợp, 9 ảnh anchor tổng hợp và 3 ảnh LaPa. Clone mới cần gói do lớp phát để chạy `prepare` hoặc tạo task. Không đưa ảnh/video hoặc thông tin tài khoản vào bài nộp.
- [`clips.csv`](manifest/clips.csv) và [`frame_map.csv`](manifest/frame_map.csv) là bản từ gói nhóm, không ghi ID task nội bộ. Các ZIP bên dưới chỉ chứa `annotations.xml`; đã bỏ metadata định danh máy chủ/tài khoản, giữ nguyên nhãn và dải frame. Bản gốc không bị sửa.

| Lượt | Đã có | Còn thiếu để đủ đề |
|---|---|---|
| Before · **4/6** | State [c1](exports/before/day21-g01-state-g01-c1.zip), [c2](exports/before/day21-g01-state-g01-c2.zip), [c3](exports/before/day21-g01-state-g01-c3.zip); landmark [c2](exports/before/day21-g01-landmark-g01-c2.zip) | Landmark c1 và c3 đúng lượt Before |
| After · **2/6** | State [c1](exports/after/day21-g01-state-g01-c1.zip), [c3](exports/after/day21-g01-state-g01-c3.zip) | State c2; landmark c1, c2, c3 đúng lượt After |
| Overlap · **0/2** | Chưa có ZIP độc lập để nộp | `day21-g01-state-g01-c1-r2.zip` và `day21-g01-landmark-g01-c1-r2.zip` của Bảo. Sau đó đối chiếu với bản c1 của Kiên đã xác minh. |

## Chạy lại

**Thư mục nộp là `submission/` (số ít).** [`submissions/`](../submissions/) chỉ giữ file `.gitkeep` có sẵn của giáo viên. `work/` và `reports/` là đầu ra cục bộ được Git bỏ qua, tự tạo lại khi chạy `normalize` và `check`; chỉ chuyển kết quả của bộ ZIP đầy đủ vào bài nộp.

Từ gốc repo, sau khi cài [requirements](../requirements.txt) và có gói lớp ở `data/`:

```sh
python -m dms_lab prepare --manifest data/manifests/clips.csv --out data/prepared --seed 21
python -m dms_lab preflight --cvat off
python -m dms_lab create-tasks --prefix day21-g01 --clips c1 --dry-run
python -m dms_lab create-tasks --prefix day21-g01 --clips c2 --dry-run
python -m dms_lab create-tasks --prefix day21-g01 --clips c3 --dry-run
python -m dms_lab create-tasks --prefix day21-g01 --clips c1 --replica 2 --dry-run
```

Dry-run kiểm đúng hai task mẫu cho mỗi người. Replica 2 có **video c1 (480 frame)** và **3 ảnh tổng hợp c1**, không có LaPa. Dùng [schema chính thức](../STUDENT_LAB.md#4-guideline-nhãn-schema-lab-v11) thay cho guideline nháp cũ.

Các lệnh kiểm bộ ZIP **hiện có**, không cần media:

```sh
python -m dms_lab normalize --manifest submission/manifest --input submission/exports/before --out work/migration/before
python -m dms_lab check --input work/migration/before --out reports/migration/before
python -m dms_lab normalize --manifest submission/manifest --input submission/exports/after --out work/migration/after
python -m dms_lab check --input work/migration/after --out reports/migration/after
python -m dms_lab compare --ref work/migration/before --pred work/migration/after --intersect --out reports/migration/before-after-shared.json
```

Kết quả subset không thay cho `submission/normalized/`, `qc/before/` hay `qc/after/` của bộ đủ 6 ZIP mỗi lượt. [Nhật ký QC](qc/review_log.csv) có 19 quyết định theo schema chính thức. [Phiếu QC](qc/qc_form.csv) có ghi nhận ở **49/54 mục**: 42 `pass`, 7 `n/a`, 5 còn trống. Trong đó, Bảo kiểm thêm 13 mục kỹ thuật trên **c2 Before** (480 frame, 4 box, 200 điểm, 0 cờ); chưa duyệt vị trí landmark, độ mở mí, xử lý che khuất hay kiểm sự kiện bỏ sót trên hình. Không quy phần kiểm này cho Kiên và không tính là xác nhận c2 After. Mã băm trong các dòng c2 mới tham chiếu các ZIP đã làm sạch đang có trong bài; các dòng lịch sử có thể tham chiếu ZIP gốc.

Chạy lại **quyết định tạm thời Hold** từ số liệu Điệp bàn giao:

```sh
python -m dms_lab qc --before submission/qc/qc-input-before.yaml --input submission/qc/qc-input-after.yaml --out submission/qc/qc_summary.json
```

[So sánh hai lượt local](qc/local-overlap-c1.json) chỉ là bằng chứng tham khảo, không phải `qc/agreement.json`.

Khi nhận đủ export, làm tiếp [quy trình chính thức](../STUDENT_LAB.md#5-quy-trình-bắt-buộc): chuẩn hóa lại hai lượt và overlap, chạy `compare --intersect`, điền các mục QC trống và tính `qc_summary.json` theo mẫu số từng tầng. Chỉ chốt bài khi nguồn gán độc lập và các quyết định QA được xác nhận.
