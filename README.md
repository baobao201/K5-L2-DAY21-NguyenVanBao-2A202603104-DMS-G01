# Day 21 · DMS · Nhóm G01

Nhóm: **Bảo** (lead), **Kiên**, **Khanh**, **Điệp**. Lab gồm gán trạng thái tài xế (state) trên 3 video và gán điểm mốc khuôn mặt (landmark) trên ảnh.

[Bàn giao Round 1 của Khanh (g01-c2) cho Kiên kiểm chéo ở Round 2](round1/c1-c3/c2.md).

[Bàn giao Round 2, kết quả QC và so sánh hai lượt landmark c1](round2/README.md).

[Bàn giao Round 2 của Điệp (kiểm chéo g01-c1, nghiệm thu g01-c3, log ca biên & QC summary)](round2/diep-handover.md) · [Gói Bonus QC Checkers chỉ đọc (Geometry + Temporal)](bonus/README.md).

## Bắt đầu

1. Mở [phân công nhóm](report/TEAM.md) để tra clip, lệnh dry-run và người kiểm chéo. Đọc [guideline làm việc](GUIDELINE.md) trước khi gán.
2. Kiểm dữ liệu cục bộ (cần Python 3.9+ và `ffprobe` trong PATH):

   ```sh
   python scripts/check_package.py
   ```

   Clone từ Git không chứa 3 ảnh LaPa. Khi đã có ảnh từ gói môn học được phép sử dụng, thêm `--require-private-images` để kiểm cả ảnh thật. Nếu kiểm gói đã đặt dưới `data/`, dùng `--package-root data`. Kiểm tra này **không** thay thế `dms_lab preflight` hay tạo task CVAT.
3. Để chạy CLI chính thức, dùng student repo có `dms_lab` và đặt dữ liệu dưới `data/` của repo đó theo [README gói G01](README_day21-g01.md). Repo bàn giao này chưa có CLI hoặc rubric chính thức.
4. Ghi tên/ID task, bản xuất, IAA và QA trong [báo cáo tổng hợp](report/REPORT.md). Kiên và Bảo không chia sẻ bản overlap chưa khóa; chuyển hai bản gốc cho Khanh sau khi cả hai đã xuất xong.

## Phạm vi commit

Commit tài liệu, script kiểm dữ liệu, manifest và dữ liệu tổng hợp. Không force-add ảnh LaPa hoặc dữ liệu trong thư mục riêng `.local/`; xem [điều kiện sử dụng LaPa](ATTRIBUTION.md). Các ảnh thật lấy từ gói môn học, không lấy qua repo của nhóm.
