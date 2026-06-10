# Giải thích Machine Learning từ đầu bằng đồ án nhóm 05

## 1. Bản chất đề tài

Đề tài không yêu cầu Machine Learning tự chạy hay tự phân tích malware từ đầu
đến cuối. Trước tiên nhóm phải chuyển kết quả phân tích thành các con số:

```text
File
  -> static features

Hành vi trong sandbox
  -> dynamic features

Static + Dynamic
  -> một dòng dữ liệu
  -> mô hình Machine Learning
  -> nhãn dự đoán
```

Mô hình chỉ nhìn bảng số. Nó không nhìn ảnh PowerShell, không đọc Word và không
tự hiểu log thô nếu nhóm chưa chuyển log thành feature.

## 2. Static feature là gì?

Static feature là thông tin lấy từ file mà **không chạy file**.

Ví dụ từ mẫu Email:

```text
file_size_bytes                    = 5474
byte_entropy                       = 5.219825
line_count                         = 131
string_count                       = 104
url_count                          = 3
suspicious_extension_token_count   = 9
network_token_count                = 9
registry_token_count               = 10
```

Các số này được chương trình đọc trực tiếp từ
`04_email_attachment_scenario.ps1`.

Khi file là PE như `.exe` hoặc `.dll`, chương trình còn có thể đọc số section,
DLL import, hàm import và section executable. Chương trình chỉ parse cấu trúc,
không khởi chạy file.

## 3. Dynamic feature là gì?

Dynamic feature mô tả những gì xảy ra khi mẫu hoặc kịch bản được chạy trong
môi trường cách ly.

Ví dụ kịch bản Email:

```text
dropped_file_count           = 4
dns_query_count              = 3
http_request_count           = 3
process_create_count         = 1
registry_write_count         = 4
persistence_artifact_count   = 1
fake_exfil_bytes             = 196
```

Nguồn của chúng là artifact trên Windows và log DNS/HTTP từ Ubuntu INetSim.

## 4. Ghép hai nhóm như thế nào?

Hai bảng đều có `sample_id`.

```text
du_lieu_tinh_quan_sat.csv
OBS_EMAIL_001 + 17 static features

du_lieu_dong_quan_sat.csv
OBS_EMAIL_001 + 14 dynamic features
```

`tao_bang_quan_sat.py` ghép hai dòng có cùng `sample_id`:

```text
OBS_EMAIL_001 + 17 static + 14 dynamic
```

Đây chính là phần “kết hợp Static and Dynamic Features” trong tên đề tài.

## 5. Mẫu, feature và label

### Mẫu

Một mẫu là một đối tượng cần phân loại. Trong CSV, mỗi mẫu là một dòng.

### Feature

Feature là thuộc tính số mô tả mẫu. Hệ thống dùng 31 feature:

- 17 static.
- 14 dynamic.

SHA-256 được lưu để nhận diện file nhưng không đưa vào huấn luyện. Nếu đưa hash
vào, mô hình dễ ghi nhớ từng file thay vì học hành vi.

### Label

Label là đáp án đúng dùng để dạy mô hình:

```text
benign
email_dropper
usb_worm
ransomware_wiper
```

Vì dataset đã có label nên đây là supervised learning, tức học có giám sát.

## 6. Train và test

Dataset có 800 mẫu mô phỏng:

- 600 mẫu train để mô hình học.
- 200 mẫu test để kiểm tra sau khi học.

Mô hình không được học trước 200 mẫu test. `stratify` giữ cho mỗi lớp có cùng
tỷ lệ trong train và test.

Ba mẫu `OBS_EMAIL_001`, `OBS_USB_001` và `OBS_RANSOM_001` không nằm trong 200
mẫu test. Chúng được dùng riêng để trình diễn dự đoán từ kết quả lab.

## 7. Random Forest là gì?

Một Decision Tree hỏi các câu dạng:

```text
impact_token_count có lớn không?
file_overwrite_count có nhiều không?
network_share_copy_count có xuất hiện không?
```

Một cây riêng lẻ dễ học quá sát dữ liệu. Random Forest tạo 400 cây trên những
phần dữ liệu và feature khác nhau, sau đó lấy biểu quyết của cả tập cây.

Nhóm chọn Random Forest vì:

- Phù hợp dữ liệu dạng bảng.
- Học được quan hệ phi tuyến.
- Không bắt buộc chuẩn hóa feature.
- Có thể xem feature importance.
- Dễ giải thích khi vấn đáp.

## 8. Accuracy, Precision, Recall và F1

### Accuracy

```text
Accuracy = số dự đoán đúng / tổng số mẫu
```

Mô hình kết hợp đúng 197/200:

```text
Accuracy = 197 / 200 = 98,5%
```

### Precision

Precision hỏi:

> Trong các mẫu mô hình báo là một lớp, bao nhiêu mẫu thực sự thuộc lớp đó?

Precision thấp tạo nhiều cảnh báo nhầm.

### Recall

Recall hỏi:

> Trong tất cả mẫu thật sự thuộc một lớp, mô hình bắt được bao nhiêu?

Recall rất quan trọng trong malware detection. Malware bị dự đoán thành benign
là false negative và có thể bị hệ thống bỏ qua.

### F1-score

F1 cân bằng Precision và Recall:

```text
F1 = 2 * Precision * Recall / (Precision + Recall)
```

### Macro F1

Macro F1 tính F1 cho từng lớp rồi lấy trung bình. Mỗi lớp có trọng số ngang
nhau, phù hợp khi muốn quan tâm đều tới bốn lớp.

## 9. Đọc ma trận nhầm lẫn

- Hàng là nhãn thực tế.
- Cột là nhãn dự đoán.
- Đường chéo là dự đoán đúng.

Kết quả cấu hình kết hợp:

| Lớp thực tế | Đúng | Sai |
| --- | ---: | ---: |
| `benign` | 50 | 0 |
| `email_dropper` | 48 | 2 |
| `ransomware_wiper` | 50 | 0 |
| `usb_worm` | 49 | 1 |

Một Email bị nhầm thành benign, một Email bị nhầm thành USB Worm và một USB Worm
bị nhầm thành benign.

## 10. Vì sao kết hợp tĩnh và động?

| Đầu vào | Accuracy | Macro F1 |
| --- | ---: | ---: |
| Chỉ tĩnh | 94,00% | 93,90% |
| Chỉ động | 97,50% | 97,52% |
| Kết hợp | 98,50% | 98,50% |

Static nhanh và không cần chạy file, nhưng có thể bị obfuscation che giấu.
Dynamic thấy hành vi thực tế, nhưng malware có thể trì hoãn hoặc né sandbox.
Hai nguồn bổ sung thông tin cho nhau.

Trong dataset nhóm, kết hợp tốt hơn mỗi nguồn riêng. Đây là bằng chứng thực
nghiệm cho ý tưởng đề tài ở mức proof-of-concept.

## 11. Feature importance

Năm feature quan trọng nhất:

1. `fake_exfil_bytes`
2. `suspicious_extension_token_count`
3. `impact_token_count`
4. `registry_token_count`
5. `network_share_copy_count`

Danh sách có cả feature tĩnh lẫn động. Tuy nhiên, importance không phải quan hệ
nhân quả và không có nghĩa chỉ cần một feature là đủ kết luận malware.

## 12. Xác suất dự đoán

Ví dụ:

```text
OBS_USB_001 -> usb_worm: 98,85%
```

Nghĩa là phần lớn cây trong Random Forest bỏ phiếu cho `usb_worm` trên cách biểu
diễn hiện tại. Đây không phải xác suất tuyệt đối rằng ngoài đời file chắc chắn
98,85% là malware.

## 13. Kiểm thử PE có ý nghĩa gì?

Nhóm đưa một file `notepad.exe` lành tính vào bộ trích xuất tĩnh và thu được:

```text
7 sections
50 DLL imports
315 imported functions
1 executable section
```

Điều này chứng minh chương trình có khả năng parse PE mà không chạy file.

`pe_has_digital_signature=0` chỉ nói không phát hiện Security Directory nhúng.
Nó không khẳng định file chưa được ký theo mọi cơ chế và tuyệt đối không phải
dấu hiệu kết luận malware.

## 14. Vì sao kết quả cao nhưng chưa phải sản phẩm thực tế?

Dataset huấn luyện được sinh mô phỏng từ bốn hồ sơ có quy luật. Dữ liệu thực tế
phức tạp hơn, có nhiều họ malware, packer, obfuscation, nhiễu và kỹ thuật né
sandbox.

Kết quả 98,5% chứng minh:

- Code và pipeline chạy đúng.
- Static và dynamic đã được ghép thật.
- Có thể huấn luyện, đánh giá và dự đoán.
- Kết hợp tốt hơn hai nguồn riêng trên dataset hiện tại.

Kết quả không chứng minh:

- Bắt được 98,5% malware ngoài thực tế.
- Chống được mọi kỹ thuật né tránh.
- Mọi file không có chữ ký đều là malware.

## 15. Câu trả lời khi thầy hỏi

### ML nằm ở đâu?

> ML nhận 31 feature đã ghép, học mối liên hệ giữa feature và bốn nhãn, rồi dự
> đoán một mẫu mới.

### Static có thật sự lấy từ file không?

> Có. Script đọc byte trực tiếp để lấy entropy, string, URL và token. Với PE,
> script dùng `pefile` để đọc sections và imports. File không được thực thi.

### Dynamic đến từ đâu?

> Dynamic đến từ artifact Windows và log INetSim của ba kịch bản trong mạng
> Host-only.

### Vì sao không huấn luyện bằng ba kịch bản?

> Ba dòng không đủ để huấn luyện. Chúng được dùng làm mẫu quan sát; phần train
> dùng 800 mẫu mô phỏng cân bằng để chứng minh pipeline.

### Có cần giao diện web không?

> Không bắt buộc. Pipeline dòng lệnh đã có input, xử lý, model và output. Web
> chỉ là lớp giao diện mở rộng.

### Accuracy 98,5% có áp dụng ngoài thực tế không?

> Chưa. Đây là kết quả proof-of-concept trên dữ liệu mô phỏng; cần tập PE thật
> hợp lệ và đánh giá độc lập để kết luận triển khai.
