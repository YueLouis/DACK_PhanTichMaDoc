# Chốt 3 kịch bản đồ án nhóm 05

## 1. Mình đang làm có đúng hướng đề tài không?

Có. Hướng nhóm đang làm là đúng với chủ đề:

```text
Một hệ thống học máy kết hợp đặc trưng tĩnh và đặc trưng động
```

Nãy giờ nhóm đã làm được phần nền rất quan trọng:

- Dựng lab cô lập bằng VMware.
- Tách mạng đồ án sang `VMnet5`, dải `192.168.5.0/24`.
- Cấu hình Ubuntu `192.168.5.10` chạy INetSim làm fake Internet.
- Cấu hình Windows `192.168.5.20` làm sandbox/nạn nhân.
- Chạy các kịch bản mô phỏng an toàn để tạo hành vi động.
- Thu được log DNS/HTTP từ INetSim.
- Có hành vi file/registry/tiến trình trên Windows.

Nói ngắn gọn:

> Nhóm đã hoàn thành phần lab và phân tích động. Phần tiếp theo của đề tài là trích xuất các log này thành đặc trưng rồi đưa vào mô hình ML.

## 2. Giải thích đề tài bằng lời dễ hiểu

Đề tài của nhóm không phải chỉ là “chạy malware trong máy ảo”. Đề tài là xây một luồng xử lý phân tích:

```text
File đầu vào
-> Phân tích tĩnh
-> Phân tích động
-> Trích xuất đặc trưng
-> Học máy
-> Kết quả dự đoán/điểm rủi ro
```

Trong đó:

- **Đặc trưng tĩnh (static features)** là đặc trưng lấy từ file mà không chạy file, ví dụ hash, kích thước file, entropy, PE section, import API, strings.
- **Đặc trưng động (dynamic features)** là đặc trưng lấy khi cho mẫu chạy trong sandbox, ví dụ truy vấn DNS, yêu cầu HTTP, tạo tiến trình, tạo file, sửa registry.
- **Học máy (Machine Learning)** học từ các đặc trưng này để dự đoán mẫu là benign, suspicious hoặc malware.

Lời dắt khi thuyết trình:

> Trong thực tế, nếu chỉ phân tích tĩnh thì có thể bị qua mặt bởi packer hoặc obfuscation. Nếu chỉ phân tích động thì tốn thời gian và phụ thuộc môi trường chạy. Vì vậy nhóm chọn hướng kết hợp đặc trưng tĩnh và đặc trưng động để mô hình ML có nhiều thông tin hơn khi đánh giá một mẫu nghi ngờ.

## 3. Kiến trúc lab nhóm 05

Sơ đồ:

```text
Máy host
    |
    | VMnet5 - mạng nội bộ host-only - 192.168.5.0/24
    |
    +---- Ubuntu 20.04 - 192.168.5.10
    |       INetSim: DNS/HTTP/HTTPS/FTP/SMTP
    |
    +---- Windows 10 x64 - 192.168.5.20
            Sandbox chạy mẫu
```

Lời dắt:

> Nhóm dùng VMnet5 để tách riêng lab malware khỏi các lab khác. Windows không đi trực tiếp ra Internet thật khi chạy mẫu. Khi mẫu phát sinh DNS hoặc HTTP, traffic sẽ đi về Ubuntu chạy INetSim để vừa an toàn vừa thu được log phục vụ phân tích động.

Chèn ảnh tại đây:

```markdown
![VMnet5 Host-only](image/kich-ban-chot/01-vmnet5.png)
![Windows ipconfig](image/kich-ban-chot/02-windows-ipconfig.png)
![Ubuntu INetSim](image/kich-ban-chot/03-ubuntu-ip-inetsim.png)
```

Ảnh cần chụp:

- VMware Virtual Network Editor có `VMnet5`, subnet `192.168.5.0`.
- Windows `ipconfig` có `192.168.5.20`, DNS `192.168.5.10`.
- Ubuntu có `192.168.5.10` và INetSim đang chạy.

## 4. Chốt 3 kịch bản chính

Ba kịch bản cuối cùng của nhóm:

| STT | Kịch bản | Mục tiêu | Nhóm đặc trưng chính |
| --- | --- | --- | --- |
| 1 | Phân loại file đính kèm email | Phân tích file đính kèm email đáng ngờ | Đặc trưng tĩnh + DNS/HTTP + tiến trình |
| 2 | Quét file nghi ngờ từ USB | Kiểm tra file nghi ngờ từ USB | Ngữ cảnh + file + registry |
| 3 | Phát hiện sớm hành vi giống ransomware | Phát hiện sớm hành vi đổi tên file hàng loạt | Đổi tên file + registry + ghi chú |

Các script mô phỏng an toàn tương ứng:

```powershell
.\04_email_attachment_scenario.ps1
.\05_usb_suspicious_file_scenario.ps1
.\06_ransomware_like_early_detection.ps1
```

Lưu ý khi trình bày:

> Các script hiện tại là mô phỏng an toàn, không phải malware thật. Nhóm dùng chúng để kiểm tra luồng xử lý và chứng minh cách thu đặc trưng động trong lab an toàn. Khi có mẫu mã độc hợp lệ từ giảng viên hoặc dataset nghiên cứu, nhóm có thể thay mẫu đầu vào nhưng vẫn giữ cùng luồng xử lý.

## 5. Kịch bản 1: Phân loại file đính kèm email

### Bối cảnh

Nhân viên nhận email có file đính kèm:

```text
Invoice_2026.pdf.exe
Payment_Details.exe
Report.pdf.exe
```

Đây là tình huống phổ biến trong phishing: malware giả dạng hóa đơn, báo cáo hoặc tài liệu công việc.

### Mục tiêu

Hệ thống hỗ trợ đánh giá file đính kèm trước khi cho người dùng mở.

### Cách nhóm trình diễn

Chạy trong Windows sandbox:

```powershell
.\04_email_attachment_scenario.ps1
```

Script này mô phỏng:

- File đính kèm đáng ngờ.
- Truy vấn DNS đến `invoice-update.group05-demo.test`.
- Yêu cầu HTTP đến `/checkin`.
- Tạo tiến trình con an toàn.

### Kết quả đã có

PowerShell Windows báo:

```text
Kịch bản file đính kèm email đã chạy xong.
Kết quả đầu ra:
C:\Users\nttin\AppData\Local\Temp\ANMA_Group05_EmailAttachment\email_attachment_scenario.txt
```

INetSim ghi nhận:

```text
IP nguồn: 192.168.5.20
Truy vấn DNS: invoice-update.group05-demo.test
Phản hồi DNS: invoice-update.group05-demo.test -> 192.168.5.10
Yêu cầu HTTP: GET http://invoice-update.group05-demo.test/checkin
```

### Đặc trưng đưa vào ML

| Đặc trưng | Ví dụ |
| --- | --- |
| `double_extension` | `true` nếu tên dạng `.pdf.exe` |
| `dns_query_count` | Số truy vấn DNS |
| `http_request_count` | Số yêu cầu HTTP |
| `requested_domain` | `invoice-update.group05-demo.test` |
| `process_create_count` | Có tiến trình con |
| `risk_label` | suspicious/malware |

### Lời dắt khi thuyết trình

> Ở kịch bản này, nhóm mô phỏng một file đính kèm email đáng ngờ. Khi chạy trong sandbox, mẫu phát sinh truy vấn DNS và yêu cầu HTTP về INetSim. Đây là bằng chứng động cho thấy file có hành vi check-in ra ngoài. Kết hợp với đặc trưng tĩnh như tên file có hai phần mở rộng, hệ thống có thể tăng điểm rủi ro cho mẫu.

### Chỗ chèn ảnh

```markdown
![PowerShell - kịch bản email](image/kich-ban-chot/04-powershell-email.png)
![INetSim - log email](image/kich-ban-chot/05-inetsim-email-log.png)
```

Ảnh cần chụp:

- PowerShell sau khi chạy `04_email_attachment_scenario.ps1`.
- Ubuntu INetSim log có `invoice-update.group05-demo.test` và `GET /checkin`.

## 6. Kịch bản 2: Quét file nghi ngờ từ USB

### Bối cảnh

Nhân viên cắm USB từ bên ngoài vào công ty. USB có thể chứa:

```text
BaoCao.exe
HopDong.pdf.exe
TaiLieu.scr
autorun.inf
```

USB là nguồn lây nhiễm phổ biến của worm, trojan, spyware hoặc ransomware.

### Mục tiêu

Hệ thống quét các file thực thi hoặc file có tên đáng ngờ từ USB, sau đó trích xuất feature để đánh giá rủi ro.

### Cách nhóm trình diễn

Chạy:

```powershell
.\05_usb_suspicious_file_scenario.ps1
```

Script này tạo thư mục USB giả lập:

```text
C:\Users\nttin\AppData\Local\Temp\ANMA_Group05_USB_Sim\USB_DRIVE_SIM
```

Trong đó có dấu hiệu đánh dấu như:

```text
autorun.inf
BaoCao.exe.marker.txt
```

### Kết quả đã có

PowerShell Windows báo:

```text
Kịch bản USB nghi ngờ đã chạy xong.
Thư mục USB giả lập:
C:\Users\nttin\AppData\Local\Temp\ANMA_Group05_USB_Sim\USB_DRIVE_SIM
```

### Đặc trưng đưa vào ML

| Đặc trưng | Ví dụ |
| --- | --- |
| `executable_like_name_count` | Số tên file giống `.exe`, `.scr` |
| `autorun_marker_present` | Có `autorun.inf` |
| `file_create_count` | Số file được tạo |
| `registry_write_count` | Có ghi registry scan result |
| `source_type` | USB/thiết bị rời |
| `risk_label` | suspicious |

### Lời dắt khi thuyết trình

> Kịch bản USB mô phỏng tình huống doanh nghiệp nhận file từ thiết bị ngoài. Hệ thống không chỉ dựa vào chữ ký mà còn xem các dấu hiệu như tên file thực thi, dấu hiệu `autorun` và hoạt động file/registry. Các dấu hiệu này được chuyển thành đặc trưng để ML đánh giá mức rủi ro.

### Chỗ chèn ảnh

```markdown
![PowerShell - kịch bản USB](image/kich-ban-chot/06-powershell-usb.png)
![Thư mục USB giả lập](image/kich-ban-chot/07-usb-folder.png)
```

Ảnh cần chụp:

- PowerShell sau khi chạy `05_usb_suspicious_file_scenario.ps1`.
- Thư mục `USB_DRIVE_SIM` có `autorun.inf` và file đánh dấu.

## 7. Kịch bản 3: Phát hiện sớm hành vi giống ransomware

### Bối cảnh

Máy tính trong doanh nghiệp có dấu hiệu ransomware:

- Tạo nhiều file bất thường.
- Đổi đuôi file hàng loạt.
- Tạo note khôi phục.
- Ghi registry.

### Mục tiêu

Phát hiện sớm hành vi giống ransomware dựa trên đặc trưng động, kể cả khi chưa có chữ ký nhận diện.

### Cách nhóm trình diễn

Chạy:

```powershell
.\06_ransomware_like_early_detection.ps1
```

Script chỉ thao tác trong thư mục `%TEMP%`, không mã hóa hay phá file thật:

```text
C:\Users\nttin\AppData\Local\Temp\ANMA_Group05_RansomwareLike\Documents
```

### Kết quả đã có

PowerShell Windows báo:

```text
Kịch bản giống ransomware đã chạy xong an toàn.
Thư mục chứa file giả lập:
C:\Users\nttin\AppData\Local\Temp\ANMA_Group05_RansomwareLike\Documents
```

### Đặc trưng đưa vào ML

| Đặc trưng | Ví dụ |
| --- | --- |
| `file_create_count` | 20 file giả lập |
| `file_rename_count` | 20 file bị đổi tên |
| `new_extension` | `.locked.demo` |
| `note_file_created` | `README_RESTORE_FILES_DEMO.txt` |
| `registry_write_count` | Có registry key mô phỏng |
| `risk_label` | high/critical |

### Lời dắt khi thuyết trình

> Kịch bản này mô phỏng hành vi ransomware nhưng chỉ tác động lên file giả lập trong thư mục tạm. Điều nhóm muốn chứng minh là các đặc trưng động như số lượng file bị đổi tên, xuất hiện đuôi file lạ và tạo ghi chú có thể giúp phát hiện sớm hành vi giống ransomware.

### Chỗ chèn ảnh

```markdown
![PowerShell - kịch bản giống ransomware](image/kich-ban-chot/08-powershell-ransomware-like.png)
![File giả lập bị đổi tên](image/kich-ban-chot/09-ransomware-dummy-files.png)
```

Ảnh cần chụp:

- PowerShell sau khi chạy `06_ransomware_like_early_detection.ps1`.
- Thư mục `Documents` có các file `.locked.demo` và ghi chú trình diễn.

## 8. Bảng đặc trưng tổng hợp cho 3 kịch bản

| Nhóm đặc trưng | Đặc trưng |
| --- | --- |
| Đặc trưng tĩnh | `file_size`, `sha256`, `entropy`, `section_count`, `import_count`, `suspicious_api_count` |
| Ngữ cảnh | `source_type`, `double_extension`, `executable_like_name_count`, `autorun_marker_present` |
| Đặc trưng mạng động | `dns_query_count`, `http_request_count`, `requested_domain`, `requested_url` |
| Đặc trưng hành vi máy | `process_create_count`, `file_create_count`, `file_rename_count`, `registry_write_count`, `note_file_created` |
| Nhãn/kết quả đầu ra | `label`, `risk_score`, `prediction` |

Chỗ chèn ảnh bảng đặc trưng:

```markdown
![Bảng đặc trưng](image/kich-ban-chot/10-feature-table.png)
```

## 9. Lời chốt khi thuyết trình

> Ba kịch bản trên đại diện cho ba hướng lây nhiễm/hành vi phổ biến: file đính kèm email, file nghi ngờ từ USB và hành vi giống ransomware. Với mỗi kịch bản, nhóm thu cả đặc trưng tĩnh và đặc trưng động. Đặc trưng tĩnh giúp đánh giá đặc điểm file ban đầu, còn đặc trưng động giúp quan sát hành vi thực tế trong sandbox. Sau đó các đặc trưng được đưa vào mô hình ML để dự đoán mức rủi ro của mẫu.

## 10. Việc cần làm tiếp

Sau khi chốt kịch bản, nhóm cần làm tiếp:

1. Chụp ảnh và đặt vào `nguyentactrinhbay/docs/image/kich-ban-chot/`.
2. Tạo bảng feature mẫu dạng CSV.
3. Viết script parse log INetSim thành feature.
4. Viết script huấn luyện ML minh họa bằng Random Forest.
5. Làm slide theo đúng 3 kịch bản này.

## 11. Checklist ảnh cần bỏ vào

Đặt ảnh vào:

```text
nguyentactrinhbay/docs/image/kich-ban-chot/
```

Danh sách ảnh:

```text
01-vmnet5.png
02-windows-ipconfig.png
03-ubuntu-ip-inetsim.png
04-powershell-email.png
05-inetsim-email-log.png
06-powershell-usb.png
07-usb-folder.png
08-powershell-ransomware-like.png
09-ransomware-dummy-files.png
10-feature-table.png
```
