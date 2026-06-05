# Kịch bản thực tế cho đồ án nhóm 05

## Mục tiêu

Tài liệu này chuyển các kịch bản trong PDF tham khảo thành kế hoạch triển khai thực tế cho lab nhóm 05.

Chủ đề đồ án:

```text
Hệ thống học máy kết hợp đặc trưng tĩnh và đặc trưng động để hỗ trợ phát hiện mã độc.
```

Lab hiện tại:

```text
Ubuntu 20.04 / INetSim: 192.168.5.10
Windows 10 x64 sandbox: 192.168.5.20
VMnet5: Host-only, 192.168.5.0/24
```

## Vì sao 3 mẫu ban đầu hơi đơn giản?

Ba mẫu ban đầu chỉ là **kiểm thử khói (smoke test)**:

- Kiểm tra PowerShell có chạy được script không.
- Kiểm tra Windows gọi được Ubuntu INetSim không.
- Kiểm tra file/registry thử nghiệm có tạo được không.

Chúng chứng minh lab hoạt động, nhưng chưa đủ để chia việc cho 3 thành viên và kể một câu chuyện thực tế.

Vì vậy nhóm nên dùng 3 kịch bản thực tế dưới đây.

## Tổng quan 3 kịch bản chính

| Kịch bản | Bối cảnh thực tế | Trọng tâm đặc trưng | Người phụ trách chính |
| --- | --- | --- | --- |
| 1. Phân loại file đính kèm email | Nhân viên nhận file đính kèm đáng ngờ | Đặc trưng PE + DNS/HTTP check-in | Thành viên 1 |
| 2. Quét file nghi ngờ từ USB | Nhân viên cắm USB ngoài vào công ty | Tên file, dấu hiệu autorun, hoạt động file/registry | Thành viên 2 |
| 3. Phát hiện sớm hành vi giống ransomware | Máy có dấu hiệu đổi tên nhiều file | Tạo/đổi tên file hàng loạt, registry, tiến trình | Thành viên 3 |

Mỗi kịch bản vẫn đi qua luồng xử lý chung:

```text
Mẫu đầu vào -> Phân tích tĩnh -> Phân tích động -> Trích xuất đặc trưng -> Dự đoán ML -> Đánh giá rủi ro
```

## Kịch bản 1: Phân loại file đính kèm email

### Bối cảnh

Nhân viên nhận email có file đính kèm:

```text
Invoice_2026.pdf.exe
Payment_Details.exe
Report.pdf.exe
```

File có thể là trojan/backdoor giả dạng hóa đơn hoặc tài liệu công việc.

### Mục tiêu trình diễn

Chứng minh hệ thống có thể hỗ trợ đánh giá file đính kèm email trước khi cho người dùng mở.

### Mẫu kiểm thử an toàn

```powershell
.\04_email_attachment_scenario.ps1
```

Script này mô phỏng:

- Tên file đính kèm đáng ngờ.
- Truy vấn DNS đến `invoice-update.group05-demo.test`.
- Yêu cầu HTTP đến INetSim.
- Tạo tiến trình con an toàn bằng `cmd.exe`.

### Đặc trưng tĩnh cần trình bày

Nếu có mẫu PE:

- File size.
- SHA256.
- Entropy.
- PE sections.
- Import DLL/API.
- Strings chứa URL/domain/IP.
- Tên file có hai phần mở rộng: `.pdf.exe`.

Nếu chỉ dùng mô phỏng an toàn:

- Trình bày đặc trưng tĩnh trên `notepad.exe` hoặc một bộ cài lành tính.
- Hành vi động dùng script mô phỏng file đính kèm email.

### Đặc trưng động cần thu

Từ INetSim:

```text
dns_query_count
http_request_count
requested_domain
requested_url
source_ip = 192.168.5.20
```

Từ Windows:

```text
process_create_count
child_process_cmd
file_created_count
```

### Kết quả mong muốn

```text
Mức rủi ro: Suspicious / High
Lý do:
- Tên file đính kèm giống kỹ thuật lừa người dùng.
- Có quan sát được DNS/HTTP check-in.
- Có tạo tiến trình con.
```

### Câu nói khi thuyết trình

> Kịch bản này mô phỏng file đính kèm email đáng ngờ. Hệ thống không chỉ nhìn tên file mà còn kết hợp đặc trưng tĩnh và hành vi mạng động. Khi mẫu chạy, Windows gửi truy vấn DNS/yêu cầu HTTP về INetSim, từ đó hệ thống tăng điểm rủi ro.

## Kịch bản 2: Quét file nghi ngờ từ USB

### Bối cảnh

Nhân viên mang USB từ bên ngoài vào công ty. USB có các file:

```text
BaoCao.exe
HopDong.pdf.exe
TaiLieu.scr
autorun.inf
```

USB là nguồn lây nhiễm phổ biến của worm/trojan.

### Mục tiêu trình diễn

Chứng minh hệ thống có thể hỗ trợ quét file thực thi từ thiết bị lưu trữ rời.

### Mẫu kiểm thử an toàn

```powershell
.\05_usb_suspicious_file_scenario.ps1
```

Script này tạo:

- Thư mục USB giả lập trong `%TEMP%`.
- File `autorun.inf` làm dấu hiệu đánh dấu.
- File đánh dấu giả lập tên đáng ngờ.
- Registry key ghi nhận kết quả scan.

### Đặc trưng tĩnh cần trình bày

- Số lượng file thực thi trong USB.
- Tên file đáng ngờ: double extension, `.scr`, `.exe`.
- Hash từng file.
- Entropy/import nếu file là PE thật.

### Đặc trưng động cần thu

```text
file_create_count
autorun_marker_present
registry_write_count
usb_scan_result_key
```

### Kết quả mong muốn

```text
Mức rủi ro: Suspicious
Lý do:
- USB chứa file có tên giống file thực thi.
- Xuất hiện dấu hiệu `autorun`.
- Có ghi nhận hoạt động registry/file trong lúc quét.
```

### Câu nói khi thuyết trình

> Kịch bản USB cho thấy hệ thống không chỉ phân tích một file đơn lẻ mà có thể áp dụng cho nguồn đầu vào thực tế như USB. Các dấu hiệu như tên file thực thi, dấu hiệu `autorun` và hoạt động file/registry được chuyển thành đặc trưng cho mô hình ML.

## Kịch bản 3: Phát hiện sớm hành vi giống ransomware

### Bối cảnh

Một máy trong doanh nghiệp có dấu hiệu bị ransomware:

- Tạo nhiều file bất thường.
- Đổi đuôi file hàng loạt.
- Tạo note hướng dẫn khôi phục.
- Ghi registry.

### Mục tiêu trình diễn

Chứng minh đặc trưng động có thể phát hiện hành vi sớm, ngay cả khi chưa biết chữ ký mã độc.

### Mẫu kiểm thử an toàn

```powershell
.\06_ransomware_like_early_detection.ps1
```

Script này chỉ thao tác trong:

```text
%TEMP%\ANMA_Group05_RansomwareLike
```

Nó tạo file giả lập rồi đổi tên sang `.locked.demo`. Không mã hóa file thật.

### Đặc trưng tĩnh cần trình bày

Nếu có mẫu ransomware thật do giảng viên cung cấp:

- Entropy cao.
- Import API file/crypto.
- Strings đáng ngờ.
- Section bất thường.

Nếu chỉ trình diễn an toàn:

- Mốc phân tích tĩnh dùng file PE lành tính.
- Hành vi động dùng mô phỏng hành vi giống ransomware.

### Đặc trưng động cần thu

```text
file_create_count = 20+
file_rename_count = 20+
new_extension = .locked.demo
note_file_created = true
registry_write_count > 0
```

### Kết quả mong muốn

```text
Mức rủi ro: Critical
Lý do:
- Nhiều file bị đổi tên trong thời gian ngắn.
- Quan sát thấy đuôi file đáng ngờ mới.
- Có tạo file ghi chú giống ransom note.
- Có ghi registry.
```

### Câu nói khi thuyết trình

> Kịch bản này mô phỏng hành vi ransomware nhưng chỉ tác động vào file giả lập trong thư mục tạm. Điểm quan trọng là mô hình có thể học đặc trưng động như số lượng file bị đổi tên, ghi chú được tạo và registry write để phát hiện sớm hành vi giống ransomware.

## Bảng đặc trưng đề xuất

| Đặc trưng | Loại | Ý nghĩa |
| --- | --- | --- |
| `file_size` | Tĩnh | Kích thước file |
| `entropy` | Tĩnh | Phát hiện pack/obfuscation |
| `section_count` | Tĩnh | Cấu trúc PE |
| `import_count` | Tĩnh | Số API/DLL import |
| `suspicious_api_count` | Tĩnh | API liên quan tiến trình/mạng/registry |
| `double_extension` | Tĩnh/ngữ cảnh | File giả dạng tài liệu |
| `dns_query_count` | Động | Số truy vấn DNS |
| `http_request_count` | Động | Số yêu cầu HTTP |
| `process_create_count` | Động | Số tiến trình được tạo |
| `file_create_count` | Động | Số file được tạo |
| `file_rename_count` | Động | Số file đổi tên |
| `registry_write_count` | Động | Số registry write |
| `note_file_created` | Động | Dấu hiệu giống ransomware |
| `risk_label` | Nhãn | `benign`, `suspicious`, `malware` |

## Phân công 3 thành viên

### Thành viên 1: Email + phân tích tĩnh

Việc chính:

- Chuẩn bị kịch bản file đính kèm email.
- Thu đặc trưng tĩnh.
- Chụp PEStudio/Detect It Easy nếu có.
- Giải thích double extension, hash, entropy, import.

Sản phẩm:

```text
static_features.csv
ảnh chụp phân tích tĩnh
phần báo cáo đặc trưng tĩnh
```

### Thành viên 2: Phân tích động + INetSim

Việc chính:

- Vận hành Ubuntu INetSim.
- Chạy kịch bản network.
- Thu `/var/log/inetsim/service.log`.
- Phân tích truy vấn DNS/HTTP thành đặc trưng.

Sản phẩm:

```text
dynamic_network_features.csv
ảnh chụp log INetSim
phần báo cáo mạng động
```

### Thành viên 3: Hành vi máy Windows + ML

Việc chính:

- Chạy kịch bản USB/ransomware-like.
- Thu hành vi file/registry/tiến trình.
- Gộp đặc trưng.
- Huấn luyện Random Forest.
- Làm ma trận nhầm lẫn, precision/recall/F1.

Sản phẩm:

```text
final_features.csv
train_model.py hoặc notebook
ma trận nhầm lẫn
phần báo cáo đánh giá ML
```

## Kịch bản trình diễn trước hội đồng

Thứ tự trình diễn nên là:

1. Mở sơ đồ lab nhóm 05.
2. Chứng minh Windows `192.168.5.20` trỏ DNS về Ubuntu `192.168.5.10`.
3. Chạy kịch bản email attachment.
4. Mở INetSim log để thấy DNS/HTTP.
5. Chạy kịch bản ransomware-like.
6. Mở thư mục `%TEMP%` để thấy file giả lập bị đổi tên.
7. Hiển thị bảng feature.
8. Hiển thị kết quả dự đoán ML/điểm rủi ro.

## Kết luận

Ba kịch bản thực tế này đủ để nhóm 3 người cùng làm:

- Có bối cảnh doanh nghiệp.
- Có đặc trưng tĩnh + đặc trưng động.
- Có hành vi mạng + hành vi trên máy Windows.
- Có log rõ ràng để chụp màn hình.
- Có đặc trưng đưa vào ML.

Các script hiện tại chỉ là mô phỏng an toàn. Khi có mẫu mã độc thật từ giảng viên hoặc dataset hợp lệ, nhóm có thể thay mẫu đầu vào nhưng vẫn giữ cùng luồng xử lý.
