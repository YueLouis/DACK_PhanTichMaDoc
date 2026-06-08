# Kết quả Machine Learning - Nhóm 05

## 1. Thiết kế thực nghiệm

Nhóm sử dụng `RandomForestClassifier` để so sánh ba cấu hình đầu vào trên cùng một cách chia dữ liệu:

| Cấu hình | Số đặc trưng |
| --- | ---: |
| Chỉ đặc trưng tĩnh/ngữ cảnh | 6 |
| Chỉ đặc trưng động | 14 |
| Kết hợp đặc trưng tĩnh và động | 20 |

Dataset minh họa gồm 800 mẫu, cân bằng giữa bốn lớp:

- `benign`: 200 mẫu.
- `email_dropper`: 200 mẫu.
- `usb_worm`: 200 mẫu.
- `ransomware_wiper`: 200 mẫu.

Dữ liệu được chia theo tỷ lệ 75% huấn luyện và 25% kiểm thử, có `stratify` để giữ cân bằng lớp. Seed cố định là `42`.

## 2. Kết quả so sánh

| Cấu hình | Accuracy | Macro Precision | Macro Recall | Macro F1 |
| --- | ---: | ---: | ---: | ---: |
| Chỉ đặc trưng tĩnh | 81,50% | 81,71% | 81,50% | 81,44% |
| Chỉ đặc trưng động | 97,50% | 97,73% | 97,50% | 97,53% |
| Kết hợp tĩnh và động | **99,50%** | **99,51%** | **99,50%** | **99,50%** |

Kết quả cho thấy đặc trưng động có khả năng phân biệt tốt hơn đặc trưng tĩnh trong bộ dữ liệu mô phỏng. Khi kết hợp hai nhóm, Macro F1 tăng từ `81,44%` và `97,53%` lên `99,50%`.

![So sánh mô hình](results/so_sanh_mo_hinh.png)

## 3. Ma trận nhầm lẫn

Trên 200 mẫu kiểm thử, mô hình kết hợp dự đoán đúng 199 mẫu:

- `benign`: đúng 50/50.
- `email_dropper`: đúng 50/50.
- `usb_worm`: đúng 50/50.
- `ransomware_wiper`: đúng 49/50.

Một mẫu ransomware giai đoạn sớm bị dự đoán nhầm thành benign. Đây là **false negative**, loại lỗi nguy hiểm trong bài toán phát hiện mã độc vì một hành vi độc hại có thể bị bỏ sót.

![Ma trận nhầm lẫn](results/ma_tran_nham_lan_ket_hop.png)

## 4. Đặc trưng quan trọng

Năm đặc trưng có mức đóng góp cao nhất:

| Thứ tự | Đặc trưng | Importance |
| ---: | --- | ---: |
| 1 | `fake_exfil_bytes` | 0,1643 |
| 2 | `network_share_copy_count` | 0,0945 |
| 3 | `file_overwrite_count` | 0,0931 |
| 4 | `suspicious_name_count` | 0,0901 |
| 5 | `binary_marker_count` | 0,0871 |

Danh sách này có cả đặc trưng động và đặc trưng tĩnh. Điều đó minh họa vì sao mô hình kết hợp có kết quả tốt hơn: nó đồng thời nhận biết dấu hiệu tệp đáng ngờ và hành vi thực thi sau khi tệp được mở.

![Độ quan trọng đặc trưng](results/do_quan_trong_dac_trung.png)

## 5. Dự đoán ba kịch bản từ lab

Ba dòng đặc trưng quan sát trên Windows và Ubuntu không được đưa vào tập huấn luyện. Mô hình kết hợp được dùng để dự đoán riêng:

| Mẫu | Nhãn thực tế | Dự đoán | Xác suất lớp được chọn |
| --- | --- | --- | ---: |
| `OBS_EMAIL_001` | `email_dropper` | `email_dropper` | 96,90% |
| `OBS_USB_001` | `usb_worm` | `usb_worm` | 98,92% |
| `OBS_RANSOM_001` | `ransomware_wiper` | `ransomware_wiper` | 100,00% |

Ba kết quả trên nối trực tiếp phần kịch bản với phần học máy:

```text
Kịch bản trên Windows
  -> log Windows và INetSim
  -> trích xuất đặc trưng
  -> mô hình Random Forest
  -> nhãn dự đoán và xác suất
```

## 6. Kết luận để đưa vào báo cáo

> Kết quả proof-of-concept cho thấy việc kết hợp đặc trưng tĩnh và động cải thiện khả năng phân loại so với việc chỉ sử dụng một nhóm đặc trưng. Đặc trưng tĩnh hỗ trợ nhận biết tên tệp, phần mở rộng và artifact đáng ngờ; đặc trưng động phản ánh giao tiếp mạng, Registry, sao chép qua thư mục chia sẻ và tác động hệ thống tệp. Mô hình kết hợp đạt Accuracy 99,50% và Macro F1 99,50% trên tập kiểm thử mô phỏng, đồng thời phân loại đúng cả ba mẫu quan sát từ lab.

## 7. Giới hạn

Các kết quả trên chỉ chứng minh pipeline kỹ thuật vì tập huấn luyện là dữ liệu mô phỏng có biến thiên. Không được khẳng định mô hình đạt 99,50% trên malware ngoài thực tế.

Hướng phát triển:

- Thu thập thêm PE lành tính và mã độc từ nguồn hợp lệ.
- Trích xuất entropy, PE sections, imports và strings từ file thật.
- Thu thập Sysmon/Procmon và PCAP.
- Chia dữ liệu theo họ malware để tránh rò rỉ mẫu gần giống giữa train/test.
- Đánh giá thêm ROC-AUC, thời gian suy luận và tỷ lệ false negative.
