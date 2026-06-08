# Tiến độ hiện tại và lộ trình học máy

## 1. Trả lời thẳng: Nãy giờ đã đúng đề tài chưa?

Có, nhưng mới xong **nửa đầu của đề tài**.

Đề tài là:

```text
Hệ thống học máy kết hợp đặc trưng tĩnh và đặc trưng động
```

Nãy giờ nhóm đã làm phần:

```text
Lab sandbox -> Phân tích động -> Log hành vi -> Kịch bản thực tế
```

Phần **học máy** vẫn chưa làm. Đây là phần tiếp theo bắt buộc phải bổ sung để đồ án hoàn chỉnh.

## 2. Luồng xử lý đầy đủ của đề tài

Luồng xử lý đúng phải là:

```text
Mẫu đầu vào
  -> Phân tích tĩnh
  -> Phân tích động
  -> Trích xuất đặc trưng
  -> Gộp đặc trưng
  -> Học máy
  -> Dự đoán / Điểm rủi ro
  -> Đánh giá
```

Hiện tại nhóm đang ở đoạn:

```text
Mẫu mô phỏng an toàn
  -> Phân tích động
  -> Log hành vi
```

Chưa làm xong:

```text
Trích xuất đặc trưng tĩnh
Phân tích log động
Bảng đặc trưng CSV
Huấn luyện ML
Đánh giá mô hình
```

## 3. Những gì nhóm đã làm được

### 3.1. Lab VMware

Đã có:

```text
Ubuntu 20.04
Windows 10 x64
VMnet5 Host-only
```

IP đã chốt:

```text
Ubuntu INetSim: 192.168.5.10
Windows Sandbox: 192.168.5.20
```

Kết nối đã kiểm tra:

```text
Host -> Ubuntu: OK
Host -> Windows: OK
Ubuntu -> Windows: OK
Windows -> Ubuntu INetSim: OK
```

### 3.2. INetSim

Đã có:

```text
DNS: 192.168.5.10:53
HTTP: 192.168.5.10:80
HTTPS: 192.168.5.10:443
```

Đã ghi được log:

```text
/var/log/inetsim/service.log
```

Ví dụ log đã bắt được:

```text
invoice-update.group05-demo.test -> 192.168.5.10
GET http://invoice-update.group05-demo.test/checkin
```

### 3.3. Snapshot

Đã tạo snapshot sạch cho:

```text
Ubuntu
Windows
```

Đây là mốc an toàn trước khi chạy mẫu.

### 3.4. Kịch bản trình diễn

Đã chốt 3 kịch bản chính:

```text
1. Phân loại file đính kèm email
2. Quét file nghi ngờ từ USB
3. Phát hiện sớm hành vi giống ransomware
```

Đã có script mô phỏng an toàn:

```text
samples/safe-test/04_email_attachment_scenario.ps1
samples/safe-test/05_usb_suspicious_file_scenario.ps1
samples/safe-test/06_ransomware_like_early_detection.ps1
```

Đã chạy thành công cả 3 script trong Windows.

### 3.5. Tài liệu

Đã có:

```text
README.md
nguyentactrinhbay/docs/giai-thich-de-tai.md
nguyentactrinhbay/docs/kich-ban-chot-nhom05.md
nguyentactrinhbay/docs/kich-ban-thuc-te-nhom05.md
nguyentactrinhbay/docs/lab-status-2026-06-05.md
nguyentactrinhbay/docs/huong-dan-xem-ket-qua.md
```

## 4. Những gì còn thiếu để đúng phần học máy

### 4.1. Bộ trích xuất đặc trưng tĩnh

Cần viết script đọc file `.exe` và tạo đặc trưng tĩnh.

Ví dụ đặc trưng:

```text
sha256
file_size
entropy
section_count
import_count
suspicious_api_count
string_url_count
double_extension
```

Kết quả đầu ra mong muốn:

```text
dataset/static_features.csv
```

### 4.2. Bộ phân tích đặc trưng động

Cần phân tích log từ:

```text
INetSim service.log
Kết quả file/registry/tiến trình trên Windows
```

Ví dụ đặc trưng:

```text
dns_query_count
http_request_count
requested_domain_count
process_create_count
file_create_count
file_rename_count
registry_write_count
note_file_created
```

Kết quả đầu ra mong muốn:

```text
dataset/dynamic_features.csv
```

### 4.3. Gộp đặc trưng

Gộp static + dynamic thành bảng cuối:

```text
dataset/final_features.csv
```

Ví dụ:

```text
sample_id,file_size,entropy,dns_query_count,http_request_count,file_rename_count,registry_write_count,label
email_attachment_demo,120000,6.1,3,1,0,0,suspicious
usb_demo,80000,5.4,0,0,0,2,suspicious
ransomware_like_demo,90000,6.7,0,0,20,1,malware_like
benign_demo,50000,4.2,0,0,0,0,benign
```

### 4.4. Huấn luyện mô hình ML

Cần viết script huấn luyện mô hình.

Mô hình đề xuất:

```text
Random Forest
```

Lý do:

- Dễ dùng.
- Hợp dữ liệu dạng bảng.
- Có thể giải thích bằng độ quan trọng của đặc trưng.
- Phù hợp đồ án môn học.

Kết quả đầu ra mong muốn:

```text
models/random_forest_model.pkl
results/metrics/classification_report.txt
results/figures/confusion_matrix.png
```

### 4.5. Đánh giá mô hình

Cần có các chỉ số:

```text
Accuracy
Precision
Recall
F1-score
Ma trận nhầm lẫn (Confusion Matrix)
Độ quan trọng của đặc trưng (Feature Importance)
```

Khi thầy hỏi, cần nói được:

> Recall quan trọng trong malware detection vì nếu malware thật bị dự đoán nhầm thành benign thì nguy hiểm hơn so với cảnh báo nhầm một file benign.

## 5. Bản tối thiểu để kịp đồ án

Nếu thời gian ít, nhóm làm bản tối thiểu như sau:

### Bước 1

Giữ 3 kịch bản hiện tại làm dynamic behavior:

```text
Email
USB
Hành vi giống ransomware
```

### Bước 2

Tạo bảng đặc trưng minh họa có khoảng 30-50 dòng:

```text
benign
email_suspicious
usb_suspicious
ransomware_like
```

Một phần đặc trưng lấy từ log thật, một phần là dữ liệu minh họa có giải thích rõ.

### Bước 3

Huấn luyện Random Forest để chứng minh luồng xử lý ML:

```text
features.csv -> train_model.py -> prediction + metrics
```

### Bước 4

Demo một mẫu:

```text
Đầu vào: email_attachment_demo
Đầu ra:
Dự đoán: suspicious
Điểm rủi ro: high
Đặc trưng quan trọng:
- http_request_count
- dns_query_count
- double_extension
```

## 6. Bản tốt hơn nếu có thêm thời gian

Nếu còn thời gian, nhóm bổ sung:

- Dùng PEStudio/Detect It Easy để lấy static screenshot.
- Dùng `pefile` để tự động trích PE features.
- Dùng Sysmon để lấy sự kiện tiến trình/file/registry thật.
- Dùng thêm file `.exe` lành tính như Notepad, 7zip hoặc bộ cài VLC.
- Dùng mẫu mã độc hợp lệ do giảng viên hoặc dataset cung cấp.

## 7. Chia việc cho 3 bạn

### Bạn 1: Phân tích tĩnh + kịch bản email

Việc cần làm:

- Trích hash, size, entropy, strings, import API.
- Làm kịch bản Email Attachment.
- Viết phần giải thích đặc trưng tĩnh.

### Bạn 2: Phân tích mạng động + INetSim

Việc cần làm:

- Quản lý Ubuntu INetSim.
- Lấy log DNS/HTTP.
- Parse log thành `dns_query_count`, `http_request_count`.
- Làm ảnh minh họa hành vi mạng.

### Bạn 3: Hành vi trên máy Windows + học máy

Việc cần làm:

- Làm kịch bản USB và ransomware-like.
- Tạo bảng đặc trưng.
- Huấn luyện Random Forest.
- Làm ma trận nhầm lẫn và bảng độ quan trọng đặc trưng.

## 8. Câu trả lời khi thầy hỏi "ML nằm ở đâu?"

Trả lời:

> ML nằm ở giai đoạn sau khi nhóm trích xuất đặc trưng tĩnh và đặc trưng động. Mỗi mẫu được biểu diễn thành một dòng dữ liệu gồm các đặc trưng như entropy, số API đáng ngờ, số truy vấn DNS, số yêu cầu HTTP, số file bị tạo/đổi tên và số registry write. Sau đó nhóm dùng Random Forest để học từ các mẫu đã có nhãn và dự đoán mẫu mới là benign, suspicious hay malware-like.

## 9. Cập nhật kết quả ngày 08/06/2026

Phần Machine Learning đã được triển khai và chạy trên Ubuntu 20.04:

```text
Thư mục: /home/ubuntu/anma-ml/machine_learning
Python: 3.8.10
Mô hình: RandomForestClassifier
Dataset: 800 mẫu mô phỏng có biến thiên
Train/Test: 600/200
Nhãn: benign, email_dropper, usb_worm, ransomware_wiper
```

Kết quả:

```text
Chỉ tĩnh: Accuracy 81,50% - Macro F1 81,44%
Chỉ động: Accuracy 97,50% - Macro F1 97,53%
Kết hợp: Accuracy 99,50% - Macro F1 99,50%
```

Ba mẫu quan sát từ lab đều được dự đoán đúng:

```text
OBS_EMAIL_001 -> email_dropper -> 96,90%
OBS_USB_001 -> usb_worm -> 98,92%
OBS_RANSOM_001 -> ransomware_wiper -> 100,00%
```

Tình trạng hiện tại:

```text
Lab: XONG
INetSim: XONG
Cô lập mạng: XONG
Snapshot: XONG
3 kịch bản: XONG
Log và feature CSV: XONG
Dataset ML: XONG
Huấn luyện Random Forest: XONG
So sánh tĩnh/động/kết hợp: XONG
Ma trận nhầm lẫn: XONG
Feature importance: XONG
Dự đoán 3 kịch bản: XONG
```

Giới hạn:

> Dataset huấn luyện là dữ liệu mô phỏng có biến thiên. Kết quả phù hợp để chứng minh pipeline kỹ thuật nhưng không được diễn giải là hiệu năng trên malware ngoài thực tế. Đặc trưng tĩnh hiện tại tập trung vào tên, phần mở rộng và artifact; PE entropy, sections và imports là hướng phát triển tiếp theo.
