# Chốt 3 kịch bản nặng đô nhóm 05

## Nguyên tắc an toàn

Nhóm không chạy mã phá hoại thật để làm hỏng VM. Thay vào đó, nhóm dùng **impact simulation có kiểm soát**:

- Chỉ ghi file trong `%TEMP%\ANMA_Group05_*`.
- Chỉ ghi registry dưới `HKCU:\Software\ANMA_Group05`.
- Không xóa file hệ thống.
- Không mã hóa dữ liệu thật.
- Không lây lan ra máy khác.
- Có script cleanup để dọn lại.

Cách giải thích với thầy:

> Nhóm em không cần phá VM thật để chứng minh năng lực phân tích. Nhóm mô phỏng tác động nặng trong phạm vi an toàn, tạo đầy đủ artifact, timeline, feature CSV và log mạng. Nhờ vậy nhóm phân tích được như incident thật nhưng vẫn kiểm soát rủi ro trong lab.

## Tổng quan 3 kịch bản

| STT | Kịch bản | Mức độ | Script |
| --- | --- | --- | --- |
| 1 | Email dropper nhiều giai đoạn | Cao | `04_email_attachment_scenario.ps1` |
| 2 | USB worm/lateral copy | Cao | `05_usb_suspicious_file_scenario.ps1` |
| 3 | Ransomware/wiper impact | Rất cao | `06_ransomware_like_early_detection.ps1` |

Mỗi kịch bản đều tạo:

- File output `.txt`.
- Timeline CSV.
- Feature CSV.
- Artifact để chụp hình.
- Registry marker.
- IOC để đưa vào báo cáo.

## Kịch bản 1: Email dropper nhiều giai đoạn

### Bối cảnh

Nhân viên nhận file:

```text
Invoice_2026.pdf.exe
```

Mẫu giả lập hành vi của dropper sau khi người dùng mở file đính kèm.

### Hành vi mô phỏng

- Tạo marker file `.pdf.exe`.
- Drop nhiều artifact giả lập:
  - `invoice_preview.tmp`
  - `win_update_cache.dat`
  - `dropped_lib.dll.marker.txt`
  - `stage2_loader.ps1.marker.txt`
- Tạo fake system profile và fake exfil payload.
- Tạo registry persistence marker ở HKCU Run:
  - `Group05InvoiceUpdater`
- Gọi nhiều domain về INetSim:
  - `invoice-update.group05-demo.test`
  - `cdn-invoice.group05-demo.test`
  - `api-checkin.group05-demo.test`
- Tạo tiến trình con `cmd.exe` an toàn.

### Output cần chụp

```text
%TEMP%\ANMA_Group05_EmailAttachment
```

File quan trọng:

```text
email_attachment_scenario.txt
timeline_email_dropper.csv
features_email_dropper.csv
DroppedPayloads\
Staging\
```

### Feature hành vi trong CSV kịch bản

| Feature | Ý nghĩa |
| --- | --- |
| `double_extension` | File giả dạng tài liệu |
| `dropped_file_count` | Số artifact được drop |
| `dns_query_count` | Số truy vấn DNS |
| `http_request_count` | Số yêu cầu HTTP |
| `persistence_artifact_count` | Có dấu hiệu persistence |
| `fake_exfil_bytes` | Kích thước payload giả lập |
| `risk_label` | `high` |

> Các cột trên là bằng chứng tóm tắt do script kịch bản sinh ra. Pipeline ML
> cuối cùng không coi toàn bộ chúng là static features. Static được đo lại trực
> tiếp từ file bằng `trich_xuat_dac_trung_tinh.py`; dynamic được chuẩn hóa thành
> 14 cột trong `du_lieu_dong_quan_sat.csv`.

### Lời dắt

> Kịch bản này mô phỏng chuỗi tấn công qua email: file đính kèm giả dạng tài liệu, drop artifact, tạo persistence, staging dữ liệu giả và check-in về C2. Đây là case thực tế hơn một mẫu chỉ gọi HTTP đơn lẻ.

## Kịch bản 2: USB worm/lateral copy

### Bối cảnh

Nhân viên cắm USB bên ngoài vào máy công ty. USB chứa file có tên lừa đảo và `autorun.inf`.

### Hành vi mô phỏng

- Tạo USB giả lập trong `%TEMP%`.
- Tạo `autorun.inf` dạng hidden.
- Tạo nhiều tên file đáng ngờ:
  - `BangLuong_2026.xls.exe.marker.txt`
  - `HopDong.pdf.exe.marker.txt`
  - `TaiLieu.scr.marker.txt`
  - `setup_update.com.marker.txt`
  - `shortcut_report.lnk.marker.txt`
- Copy marker sang network share giả lập:
  - `Finance`
  - `HR`
  - `IT`
- Ghi registry scan result.
- Beacon về INetSim:
  - `usb-sync.group05-demo.test`

### Output cần chụp

```text
%TEMP%\ANMA_Group05_USB_Sim
```

File quan trọng:

```text
usb_worm_scenario.txt
timeline_usb_worm.csv
features_usb_worm.csv
quarantine_manifest.csv
USB_DRIVE_SIM\
NetworkShare_SIM\
```

### Feature hành vi trong CSV kịch bản

| Feature | Ý nghĩa |
| --- | --- |
| `suspicious_name_count` | Số tên file đáng ngờ |
| `autorun_present` | Có `autorun.inf` |
| `lnk_artifact_count` | Có shortcut lừa đảo |
| `network_share_copy_count` | Mô phỏng lây sang share nội bộ |
| `registry_write_count` | Ghi kết quả scan vào registry |
| `dns_query_count` | Truy vấn DNS về INetSim |
| `risk_label` | `high` |

> `autorun_present`, `suspicious_name_count` và các cột tương tự mô tả artifact
> của kịch bản USB. Bộ ML cuối ghép 17 static features đọc từ file với 14
> dynamic features thu từ sandbox theo `sample_id`.

### Lời dắt

> Kịch bản này nặng hơn USB scan đơn giản vì nó mô phỏng cả chuỗi worm: autorun, social engineering bằng tên file, copy sang share nội bộ và beacon ra ngoài. Đây là tình huống cần phân tích log file, registry và network cùng lúc.

## Kịch bản 3: Ransomware/wiper impact

### Bối cảnh

Máy nạn nhân có dấu hiệu bị ransomware hoặc wiper: nhiều file bị tác động trong thời gian ngắn, đổi đuôi file, xuất hiện ransom note, có dấu hiệu xóa backup.

### Hành vi mô phỏng

- Tạo 90 file giả lập trong 3 thư mục:
  - `Finance`
  - `HR`
  - `Engineering`
- Tính SHA256 trước khi tác động.
- Ghi đè nội dung file giả lập bằng marker `LOCKED_DEMO_GROUP05`.
- Tính SHA256 sau khi tác động.
- Đổi tên toàn bộ file sang `.locked.demo`.
- Tạo ransom note:
  - `README_RESTORE_FILES_DEMO.txt`
- Tạo marker mô phỏng xóa shadow copy/backup:
  - `shadow_copy_delete_attempted.marker.txt`
  - `backup_catalog_removed.marker.txt`
- Ghi registry summary.

### Output cần chụp

```text
%TEMP%\ANMA_Group05_RansomwareLike
```

File quan trọng:

```text
ransomware_wiper_impact.txt
timeline_ransomware_wiper.csv
hash_before_after.csv
features_ransomware_wiper.csv
VictimFiles_SIM\
```

### Feature chính

| Feature | Ý nghĩa |
| --- | --- |
| `file_create_count` | 90 file giả lập được tạo |
| `file_overwrite_count` | 90 file bị ghi đè |
| `file_rename_count` | 90 file đổi sang `.locked.demo` |
| `note_file_created` | Có ransom note |
| `destructive_command_marker_count` | Có marker xóa backup/shadow copy |
| `registry_write_count` | Ghi summary vào registry |
| `risk_label` | `critical` |

### Lời dắt

> Đây là kịch bản impact nặng nhất. Nhóm không mã hóa file thật, nhưng tạo 90 file giả lập rồi ghi đè, đổi đuôi, tạo ransom note và ghi hash trước/sau. Khi phân tích, nhóm có đủ bằng chứng về tốc độ tác động, số lượng file bị ảnh hưởng, extension mới, note và marker xóa backup.

## Thứ tự trình diễn

1. Mở sơ đồ lab: Ubuntu INetSim `192.168.5.10`, Windows `192.168.5.20`.
2. Chạy kịch bản 1 và mở `features_email_dropper.csv`.
3. Mở INetSim log để chứng minh DNS/HTTP C2.
4. Chạy kịch bản 2 và mở `NetworkShare_SIM`.
5. Chạy kịch bản 3 và mở `hash_before_after.csv`.
6. Cho thầy xem `features_*.csv` là dữ liệu đưa vào ML.
7. Chạy `99_cleanup_safe_tests.ps1` nếu cần dọn lab.

## Câu chốt

> Ba kịch bản của nhóm đại diện cho ba dạng mã độc thực tế: email dropper, USB worm và ransomware/wiper. Điểm mạnh là mỗi kịch bản đều tạo đủ bằng chứng file, registry, network, timeline và feature CSV. Nhóm chứng minh được quy trình phân tích mã độc an toàn, có kiểm soát và có dữ liệu phù hợp cho Machine Learning.
