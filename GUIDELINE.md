# Guideline làm việc — Day 21 · DMS G01

**Bản bàn giao của nhóm, chưa thay thế guideline chính thức.** [Manifest clip](manifests/clips.csv) tham chiếu `dms-lab-v1.1` nhưng không kèm tài liệu schema. Bảng dưới đây tách quy tắc đã có trong [README gói G01](README_day21-g01.md) khỏi các mục phải khớp với đề trước khi chốt nhãn.

| Hạng mục | Dùng ngay | Cần xác nhận từ student repo / đề Day21 |
|---|---|---|
| State (video) | Một tài xế mục tiêu; track dùng `driver_id=drv-g01` trên cả 3 clip. Tra vị trí bằng `source_frame` và `pts_ms` ở các dòng video trong [bảng ánh xạ](manifests/frame_map.csv). | Danh sách trạng thái, kiểu label/attribute, quy ước bắt đầu/kết thúc và cách đánh dấu không quan sát được. |
| Landmark (ảnh) | Face box dùng `face_uid=<clip_id>-drv`; ví dụ `g01-c1-drv` và `g01-c1r-drv`. Với ảnh LaPa, dùng `role=driver` và tọa độ trong README để chọn đúng một mặt. | Phạm vi face box, số lượng/thứ tự điểm, quy ước trái/phải theo ảnh hay theo người, và mã visibility/occlusion. |
| Overlap (landmark) | Cặp Kiên–Bảo chỉ ghép 3 ảnh tổng hợp của `g01-c1` theo tên ảnh; giữ hai bản gán gốc riêng. | Định dạng xuất, chỉ số IAA và ngưỡng nếu đề có quy định. |

## Cách làm khi gặp ca khó

- **State:** Xem vài frame trước và sau mốc đổi trạng thái rồi ghi vị trí cần xem lại. Không lấy tag kịch bản của clip làm nhãn xuyên suốt và không suy ra trạng thái của đoạn video từ một ảnh anchor.
- **Landmark:** Phân biệt điểm nhìn thấy, điểm không nhìn thấy do tư thế/che khuất và trường hợp hình dạng thay đổi (ví dụ mí khép). Không tự đặt điểm không thấy vào tọa độ tuỳ ý hoặc suy từ bên còn lại khi chưa rõ schema yêu cầu. Ghi ca mơ hồ theo tên ảnh và điểm liên quan thay vì sửa guideline miệng.
- **Ảnh nhiều mặt:** Tọa độ và chiều rộng xấp xỉ trong README dùng để chọn mặt, không phải tọa độ box bắt buộc. Ảnh LaPa chỉ xử lý trong phạm vi môn học; không commit ảnh, cũng không đưa ảnh nhúng vào bản export chia sẻ.

## Bàn giao giữa hai vòng

1. Chủ clip giữ bản xuất gốc, ghi phiên bản guideline/schema, ID task và định dạng. Khi bàn giao overlap, đợi **cả Kiên và Bảo** khóa bản của mình rồi mới gửi hai bản cho Khanh.
2. Khanh xác nhận ba tên ảnh ghép được và báo cáo mẫu số. Chỉ đo trên bản độc lập; không trộn state, LaPa hoặc bản sau phân xử vào phép đo.
3. Điệp ghi ca bất đồng và căn cứ sau khi đã lưu IAA. Chủ clip sửa trên bản riêng; reviewer xác nhận lại và cập nhật [báo cáo nhóm](report/REPORT.md).
