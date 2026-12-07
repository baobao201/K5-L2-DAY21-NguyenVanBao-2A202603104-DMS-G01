# Phần label c1 và c3

Bản bàn giao từ CVAT cho nhóm g01, theo guideline `dms-lab-v1.1`.

| Clip | ZIP state | Số frame |
|---|---|---:|
| `g01-c1` | [Nhãn video c1](day21-g01-state-g01-c1.zip) | 480 |
| `g01-c3` | [Nhãn video c3](day21-g01-state-g01-c3.zip) | 480 |

Hai ZIP chỉ chứa nhãn. Bản landmark của mỗi clip gồm bốn ảnh và được bàn giao qua kênh riêng của nhóm.

QC trên cả hai clip và tám ảnh đọc đủ 960 frame, 8 box và 400 điểm. Bản landmark đã sửa group của bốn cụm trên ảnh LaPa của c1 và ảnh frame nguồn 95 của c3. Kiểm tra còn 3 lỗi sự kiện và 20 cờ cần xem lại, với 0 blocker.

## Bản xuất trên máy Khanh ngày 07/12/2026

Hai ZIP state ở đầu trang là bản Round 1 gốc từ GitHub. Bên cạnh chúng có ba thư mục bàn giao cục bộ.

| Thư mục trên máy Khanh | ZIP | Dùng khi |
|---|---:|---|
| `truoc-sua/` | 4 | Cần đối chiếu phiên bản CVAT c1 và c3 trước sửa, mỗi clip một ZIP state và một ZIP landmark. |
| `sau-sua/` | 4 | Cần nhận bản c1 và c3 đã kiểm. Đây là bộ dùng để tiếp tục công việc sau Round 2. |
| `replica/` | 2 | Cần đối chiếu hai lượt c1 trên máy Khanh. Tên task có hậu tố `-r2`. Nội dung nhãn khớp snapshot trước sửa. |

Các ZIP tại ba thư mục trên chỉ có nhãn XML. Chuyển landmark qua kênh riêng của nhóm. Các bản state dùng cho lần kiểm này có ở [Round 2](../../round2/README.md).
