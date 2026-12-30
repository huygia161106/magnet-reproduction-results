# Báo cáo kết quả thực nghiệm MAGNET

[Trang chính](../README.md) · [Quy ước tính điểm](protocol.md) · [Bảng theo seed](../results/mixed.csv)

## 1. Khi nào F1 dễ gây hiểu nhầm?

Tập Mixed Random có 22.361 hàm. Nhóm chia ngẫu nhiên ở cấp hàm một lần với seed 10 rồi giữ nguyên các tập khi huấn luyện với seed 11–20.

| Tập | Nhãn 0 | Nhãn 1 | Tổng |
| --- | ---: | ---: | ---: |
| Train | 9.833 | 8.056 | 17.889 |
| Validation | 1.220 | 1.016 | 2.236 |
| Test | 1.240 | 996 | 2.236 |

| Chỉ số trên test | Trung bình 10 seed | Độ lệch chuẩn mẫu (điểm %) |
| --- | ---: | ---: |
| Precision | 54,12% | 0,86 |
| Recall | 75,37% | 3,67 |
| F1 lớp 1 | 62,95% | 1,11 |
| Macro-F1 | 60,31% | 0,93 |
| Accuracy | 60,53% | 0,85 |

Nếu luôn chọn nhãn 1 thì TP = 996, FP = 1.240 và FN = 0. F1 đạt 61,63% dù toàn bộ hàm nhãn 0 đều bị báo nhầm. MAGNET cao hơn mốc này 1,32 điểm phần trăm. Trung bình qua seed, khoảng 54 trong 100 cảnh báo trùng với nhãn 1 của bộ dữ liệu.

### So sánh với cách chia theo commit

Khi nhóm các hàm theo commit, tập test có 953 hàm nhãn 1 trong 2.139 hàm. F1 trung bình đạt 59,02%, thấp hơn mốc luôn dự đoán nhãn 1 của tập này (61,64%). Mức chênh lệch giữa hai cách chia là 3,94 điểm phần trăm khi tính trên các giá trị chưa làm tròn. Hai tập test có thành phần khác nhau, nên chưa thể tách riêng ảnh hưởng của việc trùng commit.

![F1 theo từng seed trên hai cách chia](../assets/charts/split.png)

[Xem dữ liệu theo commit](../results/grouped.csv) · [Bản PDF tóm tắt](../presentation/report.pdf) · [Trích 10 trang từ bài trình bày, giữ số trang gốc](../presentation/slides.pdf)

## 2. Sai số nào lặp lại?

Nhóm chấm lại các checkpoint trên cùng 2.236 hàm. Có 214/1.240 hàm nhãn 0 luôn bị báo nhầm và 28/996 hàm nhãn 1 luôn bị bỏ sót. Trong 28 hàm này, 8 thuộc các nhóm trong hình, 3 thuộc những CWE khác và 17 chưa xác định được CWE theo bảng phân loại của nhóm.

![Số hàm luôn đúng, không ổn định, luôn bỏ sót và Recall theo 8 nhóm CWE](../assets/final32.png)

Mỗi hàm chỉ đóng góp vào một trong ba cột đếm. Recall dùng tất cả các lượt chấm. Ví dụ, với CWE-401, 32 hàm luôn đúng đóng góp 320 lượt đúng. 45 hàm thay đổi kết quả đóng góp 314 lượt đúng. Ba hàm còn lại luôn bị bỏ sót. Recall bằng (320 + 314) / 800 = 79,25%.

**Giới hạn của nhãn.** Dữ liệu gốc không có trường CWE. Nhóm suy ra mã từ thông tin commit, nên chưa thể xem các mã là nhãn chuẩn của từng hàm. MAGNET chỉ dự đoán nhãn 0 hoặc 1. Tỷ lệ phát hiện trong một nhóm chưa chứng minh mô hình nhận diện được loại lỗi. [Xem đủ 21 nhóm](../results/cwe.csv).

**Ảnh hưởng của dự án.** Trên FFmpeg, Recall đạt 82,13% và tỷ lệ báo nhầm đạt 64,97%. Trên QEMU, hai chỉ số lần lượt là 71,91% và 46,43%. Xu hướng chọn nhãn 1 thường xuyên hơn có thể làm tăng cả hai chỉ số. [Xem các nhóm đối chiếu](../results/strata.csv).

**Giới hạn của cách chia.** Có 1.495/2.236 hàm test cùng dự án và commit với ít nhất một hàm train. Kết quả không đủ để suy rộng sang các commit hoàn toàn mới. Các seed dùng chung tập test, nên 22.360 lượt chấm chỉ đại diện cho 2.236 hàm.

## 3. So sánh cặp phiên bản trên PrimeVul

Nhóm giữ nguyên trọng số MAGNET, đánh giá bộ so sánh riêng trên 2.223 cặp train, 298 cặp validation và 274 cặp test. Điểm số đo tỷ lệ cặp mà mô hình xếp bản trước vá cao hơn bản sau vá theo nhãn của bộ dữ liệu.

| Phương pháp | Tỷ lệ xếp đúng trung bình qua 9 seed |
| --- | ---: |
| Xếp theo điểm MAGNET gốc | 52,31% |
| Bộ so sánh riêng | 73,36% |
| Chênh lệch | +21,05 điểm phần trăm |

Có kết quả lưu được cho seed 11–19. Cả 9 seed đều tăng trên cùng 274 cặp. Riêng seed 14 đạt 203/274 so với 147/274 ở bản gốc. Thứ tự đúng không đảm bảo cả hai nhãn nhị phân đều đúng. Tập test đã được xem trong quá trình phát triển, nên cần thận trọng khi diễn giải mức cải thiện. [Kết quả từng seed](../results/primevul.csv).

## 4. Thử nghiệm nhỏ trên dữ liệu Fan và cộng sự

Bản thử nghiệm 20.400 hàm dùng seed 10 và có 2.040 hàm test, trong đó 120 hàm nhãn 1. Mô hình nhận đúng 58, bỏ sót 62 và báo nhầm 434. Accuracy 75,69% đi kèm Precision 11,79%, Recall 48,33% và F1 18,95%. Nếu luôn chọn nhãn 0 thì Accuracy đã đạt 94,12% và F1 lớp 1 bằng 0. Đây là kết quả pilot riêng. Bản 138.397 hàm chưa có kết quả test được xác minh trong gói này.

## Kiểm tra số liệu

Chạy `python scripts/verify.py` ở thư mục gốc. Các tệp CSV dùng dấu chấm thập phân. [Hướng dẫn đọc dữ liệu](protocol.md) giải thích sự khác biệt giữa lần chấm Kaggle và lần chấm lại trên máy cá nhân.
