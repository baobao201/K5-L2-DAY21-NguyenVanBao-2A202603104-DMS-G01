# Round 1 của Khanh · g01-c2

Kiên dùng hai bản xuất dưới đây để kiểm chéo clip của Khanh ở Round 2. Cả hai đã được xuất lại từ CVAT sau lần rà nhãn theo guideline `dms-lab-v1.1`.

| Bản xuất | Dữ liệu khớp với task | Vị trí nên kiểm chéo |
|---|---|---|
| [State](day21-g01-state-g01-c2.zip) | Video `g01-c2.mp4`, 480 frame đánh số 0–479, `driver_id=drv-g01`. | Hộp mặt qua mốc 161→162 và 210→211. So đoạn cúi đầu 55–79 với đoạn nhìn điện thoại 267–295 (29 frame). Kiểm hướng nhìn khi mắt nhắm ở 334–337. |
| [Landmark](day21-g01-landmark-g01-c2.zip) | 4 ảnh, mỗi ảnh một hộp mặt và 50 điểm. Ba ảnh tổng hợp ở frame nguồn 57, 179, 274. Ảnh cuối là `g01-c2r_lapa_9241149237_0.jpg`. | Đường khép môi ở 57 và 274, mắt trái ở 179, trạng thái 16 điểm mí bị kính râm che trên ảnh LaPa. |

**Mở trên CVAT.** Chuẩn bị hai task kiểm chéo trên bản sao dữ liệu c2 từ gói môn học, cùng schema và thứ tự ảnh như trên. Trong từng task, dùng **Upload annotations**, chọn **CVAT 1.1** và nạp đúng ZIP tương ứng. Thao tác import thay nhãn hiện có trong task đích. ZIP chỉ chứa nhãn. Ảnh LaPa lấy từ gói môn học của nhóm.

**Ghi kết quả Round 2.** Với video, ghi số frame nguồn. Với landmark, ghi tên ảnh và ID điểm. Giữ hai ZIP này làm mốc Round 1 và lưu bản đã phân xử riêng. Lần kiểm trước bàn giao bằng `normalize` và `check` trên phạm vi c2/c2r đọc đủ 480 frame, 4 hộp mặt, 200 điểm và trả về 0 cờ tự động.
