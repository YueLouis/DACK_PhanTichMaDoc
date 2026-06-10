# Kết quả Machine Learning - Nhóm 05

## 1. Thiết kế thực nghiệm

Nhóm dùng `RandomForestClassifier` với 400 cây, `min_samples_leaf=2`,
`class_weight=balanced` và seed `42`.

Dataset proof-of-concept gồm 800 mẫu cân bằng:

| Lớp | Số mẫu |
| --- | ---: |
| `benign` | 200 |
| `email_dropper` | 200 |
| `usb_worm` | 200 |
| `ransomware_wiper` | 200 |

Dữ liệu được chia 600 mẫu train và 200 mẫu test bằng stratified split.

| Cấu hình | Số đặc trưng |
| --- | ---: |
| Chỉ tĩnh | 17 |
| Chỉ động | 14 |
| Kết hợp tĩnh + động | 31 |

## 2. Kết quả so sánh

| Cấu hình | Accuracy | Macro Precision | Macro Recall | Macro F1 |
| --- | ---: | ---: | ---: | ---: |
| Chỉ tĩnh | 94,00% | 94,65% | 94,00% | 93,90% |
| Chỉ động | 97,50% | 97,73% | 97,50% | 97,52% |
| Kết hợp | **98,50%** | **98,54%** | **98,50%** | **98,50%** |

Kết quả cho thấy cả hai nhóm feature đều có giá trị. Trên dataset mô phỏng,
đặc trưng động mạnh hơn đặc trưng tĩnh, còn cấu hình kết hợp đạt kết quả tốt
nhất.

![So sánh mô hình](results/so_sanh_mo_hinh.png)

## 3. Ma trận nhầm lẫn

Mô hình kết hợp dự đoán đúng `197/200` mẫu:

| Nhãn thực tế | Đúng | Nhầm |
| --- | ---: | --- |
| `benign` | 50/50 | Không |
| `email_dropper` | 48/50 | 1 thành `benign`, 1 thành `usb_worm` |
| `ransomware_wiper` | 50/50 | Không |
| `usb_worm` | 49/50 | 1 thành `benign` |

Hai mẫu malware bị dự đoán thành benign là false negative. Đây là loại lỗi cần
ưu tiên giảm trong hệ thống phát hiện mã độc.

![Ma trận nhầm lẫn](results/ma_tran_nham_lan_ket_hop.png)

## 4. Đặc trưng quan trọng

Năm feature đứng đầu:

| Thứ tự | Feature | Importance |
| ---: | --- | ---: |
| 1 | `fake_exfil_bytes` | 0,1228 |
| 2 | `suspicious_extension_token_count` | 0,1115 |
| 3 | `impact_token_count` | 0,1025 |
| 4 | `registry_token_count` | 0,1022 |
| 5 | `network_share_copy_count` | 0,0975 |

Danh sách có cả đặc trưng tĩnh và động, phù hợp với mục tiêu kết hợp hai nguồn.
Feature importance cho biết mô hình sử dụng feature nhiều đến mức nào, không
chứng minh quan hệ nhân quả.

![Độ quan trọng đặc trưng](results/do_quan_trong_dac_trung.png)

## 5. Dự đoán ba mẫu quan sát

Static của ba mẫu được đo trực tiếp từ file script. Dynamic được lấy từ kết quả
ba kịch bản và INetSim. Hai nguồn được ghép theo `sample_id`.

| Mẫu | File nguồn | Dự đoán | Xác suất |
| --- | --- | --- | ---: |
| `OBS_EMAIL_001` | `04_email_attachment_scenario.ps1` | `email_dropper` | 98,38% |
| `OBS_USB_001` | `05_usb_suspicious_file_scenario.ps1` | `usb_worm` | 98,85% |
| `OBS_RANSOM_001` | `06_ransomware_like_early_detection.ps1` | `ransomware_wiper` | 100,00% |

Ba mẫu trên dùng để demo dự đoán sau huấn luyện; chúng không nằm trong 200 mẫu
test.

## 6. Kiểm thử đầu vào PE

Bộ trích xuất tĩnh được kiểm thử trên Ubuntu với một bản `notepad.exe` lành
tính. File không được chạy.

| Feature PE | Giá trị |
| --- | ---: |
| `is_pe` | 1 |
| `pe_section_count` | 7 |
| `pe_import_dll_count` | 50 |
| `pe_import_function_count` | 315 |
| `pe_executable_section_count` | 1 |
| `pe_has_digital_signature` | 0 |

Kết quả nằm trong `results/static_pe_benign_demo.csv`.

`pe_has_digital_signature=0` chỉ nói Security Directory không được phát hiện
trong file thử nghiệm. Trường này không xác minh tính hợp lệ của chữ ký và
không phải kết luận file độc hại.

## 7. Điều kết quả chứng minh

- Pipeline có thể đọc static trực tiếp từ file mà không thực thi.
- Pipeline nhận dynamic từ sandbox.
- Hai nhóm feature được ghép và đưa vào cùng mô hình.
- Có train/test, metric, confusion matrix, feature importance và dự đoán mẫu.
- Cấu hình kết hợp tốt hơn hai cấu hình riêng trên dataset hiện tại.

## 8. Điều kết quả không chứng minh

- Không chứng minh Accuracy 98,5% trên malware ngoài thực tế.
- Không chứng minh hệ thống chống được obfuscation hoặc sandbox evasion.
- Không chứng minh trường chữ ký bằng 0 là malware.
- Không phải benchmark được huấn luyện bằng tập PE thật quy mô lớn.

## 9. Kết luận dùng trong báo cáo

> Nhóm đã xây dựng proof-of-concept kết hợp 17 đặc trưng tĩnh được đo trực tiếp
> từ file và 14 đặc trưng động thu từ sandbox. Random Forest được huấn luyện
> trên dataset mô phỏng 800 mẫu cân bằng. Cấu hình kết hợp 31 đặc trưng đạt
> Accuracy 98,5% và Macro F1 xấp xỉ 98,5%, cao hơn hai cấu hình chỉ tĩnh hoặc
> chỉ động. Mô hình cũng phân loại đúng ba mẫu quan sát từ lab. Kết quả chứng
> minh pipeline kỹ thuật của đề tài, chưa đại diện cho hiệu năng phát hiện
> malware ngoài thực tế.
