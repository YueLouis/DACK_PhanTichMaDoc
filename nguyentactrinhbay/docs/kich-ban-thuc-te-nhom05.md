# Kịch bản thực tế nhóm 05

Tài liệu này là bản rút gọn để đưa vào báo cáo/slide. Nhóm chỉ dùng 3 kịch bản chính.

## Chủ đề

```text
Hệ thống học máy kết hợp đặc trưng tĩnh và đặc trưng động để hỗ trợ phân tích mã độc.
```

## Kịch bản 1: Email dropper nhiều giai đoạn

### Tình huống

Nhân viên nhận file `Invoice_2026.pdf.exe` qua email. File giả dạng tài liệu, sau đó drop artifact, tạo persistence và check-in về C2.

### Hành vi chính

- Double extension `.pdf.exe`.
- Tạo dropped artifacts.
- Tạo fake exfil payload.
- Tạo HKCU Run marker.
- Truy vấn nhiều domain C2 giả lập.
- Gửi HTTP request về INetSim.

### Feature hành vi do kịch bản tạo

```text
double_extension
dropped_file_count
dns_query_count
http_request_count
process_create_count
registry_write_count
persistence_artifact_count
fake_exfil_bytes
risk_label = high
```

Static của mẫu này được pipeline ML đo lại trực tiếp từ file script; các giá
trị DNS, HTTP, Registry và file drop được đưa vào nhóm dynamic.

## Kịch bản 2: USB worm/lateral copy

### Tình huống

Nhân viên cắm USB từ bên ngoài vào công ty. USB chứa `autorun.inf`, file lừa đảo và mô phỏng copy sang share nội bộ.

### Hành vi chính

- Tạo `autorun.inf`.
- Tạo file tên giống tài liệu nhưng có đuôi thực thi.
- Tạo shortcut marker.
- Copy marker sang share giả lập `Finance`, `HR`, `IT`.
- Ghi registry scan result.
- Beacon về `usb-sync.group05-demo.test`.

### Feature hành vi do kịch bản tạo

```text
suspicious_name_count
autorun_present
lnk_artifact_count
network_share_copy_count
registry_write_count
dns_query_count
http_request_count
risk_label = high
```

Các cột `autorun_present` và `suspicious_name_count` là bằng chứng của tình
huống USB. Mô hình cuối dùng bộ chuẩn hóa 17 static + 14 dynamic features.

## Kịch bản 3: Ransomware/wiper impact

### Tình huống

Máy nạn nhân có dấu hiệu ransomware/wiper: nhiều file bị ghi đè, đổi đuôi, có ransom note và marker xóa backup.

### Hành vi chính

- Tạo 90 file giả lập.
- Ghi hash trước khi tác động.
- Ghi đè nội dung file giả lập.
- Đổi tên sang `.locked.demo`.
- Ghi hash sau khi tác động.
- Tạo ransom note.
- Tạo marker xóa shadow copy/backup.
- Ghi registry summary.

### Feature hành vi do kịch bản tạo

```text
file_create_count = 90
file_overwrite_count = 90
file_rename_count = 90
note_file_created = 1
destructive_command_marker_count = 2
registry_write_count = 5
impacted_directory_count = 3
risk_label = critical
```

## Vì sao 3 kịch bản này hợp lý?

| Kịch bản | Nhóm hành vi | Ý nghĩa phân tích |
| --- | --- | --- |
| Email dropper | Initial access + C2 + persistence | Thấy chuỗi tấn công từ phishing đến check-in |
| USB worm | Removable media + lateral copy | Thấy nguy cơ lây nhiễm nội bộ |
| Ransomware/wiper | Impact | Thấy mức độ phá hoại trên file giả lập |

## Lời chốt

> Ba kịch bản này đủ đại diện cho ba nhóm hành vi quan trọng trong phân tích mã độc: xâm nhập ban đầu, lan truyền nội bộ và tác động phá hoại. Nhóm thu được cả log mạng, file artifact, registry artifact, timeline và feature CSV để phục vụ Machine Learning.
