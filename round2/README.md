# Round 2 · Bàn giao kiểm chéo G01

Khanh phụ trách kiểm chéo c3 và tính IAA landmark c1. Lượt này đã rà thêm state c1 để Điệp và Bảo có thể dùng chung kết quả. Codex thực hiện trên máy Khanh. Các bản gốc của nhóm ở [Round 1](../round1/c1-c3/README.md), từ commit `19a150d`.

## Bản nhãn để nhóm nhận

| Clip | Bản dùng cho Round 2 | Kết quả |
|---|---|---|
| c3 | [State c3 đã sửa](state/day21-g01-state-g01-c3.zip) | 480 frame. Đoạn khép mắt 15–29 dài đúng 15 frame, nên `eyes_closed_event=false`. Đoạn ngáp 282–311 dài 30 frame, đủ ngưỡng. |
| c1 | [State c1 đã sửa](state/day21-g01-state-g01-c1.zip) | 480 frame. Hai sự kiện khép mắt 18–33 và 278–293 được xác nhận. Đoạn cuối 468–479 có 12 frame quan sát được và giữ `pending`. Miệng ngáp 331–359 dài 29 frame, nên `yawn_event=false`. |
| c2 | [State và landmark của Khanh](../round1/c1-c3/c2.md) | Đã đối chiếu lại đúng hai ZIP đã bàn giao. `normalize` đọc đủ 480 frame, 4 hộp mặt và 200 điểm. `check` trả 0 cờ. Chờ Kiên xác nhận ở vai trò reviewer. |

Hai ZIP state trong thư mục này chứa bản sau kiểm chéo ngày 07/12/2026. Mỗi ZIP chỉ chứa `annotations.xml`. Có thể nạp từng ZIP vào **bản sao task video** tương ứng qua **Upload annotations → CVAT 1.1**. Task cần dùng đúng clip, 480 frame, cùng schema. ZIP bàn giao hiện được xuất trực tiếp từ CVAT của Khanh sau khi đồng bộ. Đã đối chiếu đủ 960 frame về trạng thái và bốn cạnh của hộp mặt với bản hiệu chỉnh từ GitHub.

## Kiểm tra hai video

Đã giải mã và đối chiếu 960 frame với nhãn. Độ mở mí được đo riêng cho mắt trái và mắt phải. Vùng miệng, dấu hiệu che khuất, hướng nhìn và những mốc chuyển được đối chiếu với các frame lân cận. Hộp mặt đã được nới tới đường viền má và hàm. [Nhật ký theo clip, frame và trường nhãn](review-log.csv).

| Trên đúng hai ZIP state c1 và c3 | Trước sửa | Sau sửa |
|---|---:|---:|
| Frame chuẩn hóa | 960 | 960 |
| Blocker | 0 | 0 |
| Error | 3 | 0 |
| Review | 9 | 1 |

Cờ còn lại là `EVENT_DURATION` ở c1, frame 468–479. Giữ `partial_event` vì clip kết thúc khi hai mắt còn khép. Trong XML thuộc tính sự kiện bật ở biên, công cụ chuẩn hóa ghi `pending` và loại khỏi các sự kiện xác nhận. Cả hai video có tổng cộng **3 sự kiện confirmed và 1 pending**.

Ở c3, khẩu trang che miệng tại 70–99 và 349–381. Ở 127–135, hình nhòe làm hướng nhìn và độ mở mí khó xác định. Bàn tay che mắt trái tại 164–177, kính tối che cả hai mắt tại 217–246. Đã lưu lý do và cờ review tương ứng trong nhãn. Ở c1, 297–467 trước đây bị kéo dài nhãn mắt hé, trong khi hai mắt đã mở. Số liệu trước/sau trong bảng chỉ áp dụng cho hai video. README của Round 1 báo số cờ trên phạm vi rộng hơn, gồm cả landmark.

## Kiểm lại trên bản xuất CVAT ngày 07/12/2026

| Sáu task chính c1, c2, c3 | Trước sửa trên CVAT | Sau sửa trên CVAT |
|---|---:|---:|
| Frame state | 1.440 | 1.440 |
| Hộp mặt | 12 | 12 |
| Điểm landmark | 579 | 600 |
| Blocker / error / review | 0 / 3 / 1 | 0 / 0 / 4 |

Mỗi ảnh sau sửa có một box mặt tài xế và bảy cụm cùng group, đủ p0–p49. Ba vùng thiếu trước đó gồm 5 điểm lông mày phải và 8 điểm mắt phải trên ảnh LaPa c1, cùng 8 điểm mắt trái trên ảnh c3 frame 170. Các điểm khôi phục mang trạng thái `occluded`. Hai cụm ở c1 có lý do `pose`, cụm ở c3 có lý do `hand`. Bộ kiểm phát cờ `VISIBILITY_MIN` vì cả ba cụm có 0 điểm nhìn thấy. Giữ các vị trí ước lượng tại những vùng che khuất này. Cờ thứ tư là sự kiện ở biên c1. [Quyết định cho từng cờ trước và sau sửa](qc-live.csv).

Trên c3, ảnh 95 có 22 điểm thuộc mũi và môi ở trạng thái `outside/mask`. Ảnh 170 có 9 điểm `occluded/hand`, gồm 8 điểm mắt trái và 1 khóe môi ngoài. Khóe môi trong p42 nhìn thấy được sau khi đặt lại đúng đầu đường khép môi. Ảnh 217 có 16 điểm mắt `outside/sunglasses`. Ảnh LaPa có 50 điểm visible và tâm mặt mục tiêu trong manifest nằm trong box tài xế. Đây là kết quả trên bản xuất tại máy Khanh. Nguồn bản gán riêng của Điệp vẫn cần Điệp xác nhận.

Các ZIP bàn giao chỉ chứa `annotations.xml` đã bỏ thông tin tài khoản. Dữ liệu c2 khớp bản đã bàn giao cho Kiên. Hai task replica giữ nguyên nội dung nhãn trong suốt lần sửa. Trên máy Khanh, các ZIP c1/c3 nằm ở `round1/c1-c3/truoc-sua/`, `sau-sua/` và `replica/`. [Hướng dẫn nhận đúng vòng](../round1/c1-c3/README.md).

### Phiếu kiểm chéo c3 của Khanh

Rà lại đường khép môi trên hai ảnh 170 và 217 cho thấy các khóe p42, p46 lệch lần lượt 7 và 8 px. Đã sửa p42–p49 trên task landmark c3, giữ bản trước sửa và đối chiếu lại với ảnh CVAT gốc cùng hai frame lân cận của mỗi ảnh. Công cụ QC tự động vẫn báo một cờ ở c3 do mắt trái bị tay che tại 170. Tám điểm mắt đó giữ trạng thái `occluded/hand`.

[Phiếu QC c3/c3r, 18 mục](qc-form-c3.csv) · [Các quyết định theo frame và ID](review-log.csv). Phiếu ghi mẫu kiểm cho từng mục. Phép thử khoảng cách tới biên ảnh chỉ đo độ gần đường nét trên ảnh. Sai số so với nhãn chuẩn của giảng viên chưa được đo.

## So sánh hai lượt landmark c1 trên máy Khanh

Đo trên hai bản xuất đã lưu trước lần sửa CVAT. Ghép theo tên ảnh và ID p0–p49. Cả ba ảnh tổng hợp trong bản chính và bản replica đều giữ nguyên qua lần sửa. Cả hai lượt đều do Codex thực hiện trên máy Khanh, theo ghi nhận trong `submission/README.md` của student repo. Khi cần báo cáo IAA Kiên–Bảo, Khanh cần hai bản gán độc lập đã khóa của hai thành viên hoặc bằng chứng nguồn tương ứng.

| Frame nguồn | Điểm ghép / đo được | Trong dung sai | Bất đồng visibility | NME |
|---:|---:|---:|---:|---:|
| 24 | 50 / 50 | 50 | 0 | 0.001734 |
| 143 | 50 / 50 | 50 | 0 | 0.002693 |
| 292 | 50 / 50 | 50 | 0 | 0.001739 |
| **Gộp** | **150 / 150** | **150** | **0** | **0,002055** |

Tất cả 150 cặp đều visible ở hai lượt và nằm trong dung sai ±5 px theo từng trục. NME là trung bình khoảng cách Euclid của 150 cặp, mỗi khoảng cách chia cho đường chéo hộp mặt của bản chính trên cùng ảnh. Phép đo chỉ dùng ba ảnh tổng hợp. [CSV theo tên ảnh và mẫu số](overlap-c1.csv) · [Kết quả JSON cùng SHA-256 hai ZIP trước sửa](agreement-local.json).

Kiên còn xác nhận phần kiểm chéo c2. Sau khi có cặp độc lập, Điệp có thể phân xử các bất đồng thực tế và Bảo chốt QA nhóm.

## Bổ sung bàn giao kiểm chéo & phân xử của Điệp (07/12/2026)

- [Báo cáo bàn giao tổng hợp của Điệp (`2A202603057`)](diep-handover.md) — gồm bảng kiểm toán tiến độ, nghiệm thu pixel `g01-c3` (480 frame + zoom 3 ảnh anchor), kiểm chéo độc lập `g01-c1`, phát hiện sai lệch `--replica 2` (`state` + `landmark`) và checklist nộp `submission/`.
- [Phiếu QC kiểm chéo `g01-c1` / `g01-c1r`, 18 mục](qc-form-c1.csv) — 13/18 `pass` trên video state; 5 mục landmark ghi `n/a` chờ ZIP kênh riêng.
- [Nhật ký review chuẩn `dms_lab` (18 cột `ISSUE_COLS`, 19 dòng)](review-log-standard.csv) — bổ sung đầy đủ `status`, `decision`, `evidence_ref` (giữ nguyên [review-log.csv](review-log.csv) gốc của Khanh).
- [Bảng tổng hợp ca biên & sổ phân xử overlap toàn nhóm (21 dòng)](edge-cases-adjudication.csv) — gồm 2 phát hiện nhất quán `gaze` (`EC-16`, `EC-17`), lưu ý `g01-c2r` LaPa (`EC-15`) và 4 dòng chờ overlap độc lập (`OV-01`–`OV-04`).
- [Quyết định QC tách tầng (`dms_lab qc`)](qc-summary.json) sinh từ [qc-input-before.yaml](qc-input-before.yaml) và [qc-input-after.yaml](qc-input-after.yaml) (`Hold` trung thực do chờ cặp độc lập Kiên–Bảo & review `c2`).
- [Gói Bonus Checker chỉ đọc (Geometry + Temporal, 14/14 pytest pass)](../bonus/README.md).
