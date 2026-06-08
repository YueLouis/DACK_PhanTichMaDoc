# Ba kịch bản mô phỏng an toàn cho nhóm 05

Thư mục này chỉ giữ **3 kịch bản chính** của đồ án. Các script không phải malware thật, không phá hệ thống, không đánh cắp dữ liệu và không lây lan. Mục tiêu là tạo ra hành vi đủ "nặng đô" để nhóm có log, timeline và feature đưa vào báo cáo phân tích mã độc.

Tất cả tác động đều bị giới hạn trong:

- Thư mục `%TEMP%\ANMA_Group05_*`.
- Registry mô phỏng dưới `HKCU:\Software\ANMA_Group05`.
- Một Run key mô phỏng tên `Group05InvoiceUpdater`, có thể dọn bằng script cleanup.

## Danh sách kịch bản

| File | Kịch bản | Hành vi nổi bật |
| --- | --- | --- |
| `04_email_attachment_scenario.ps1` | Email dropper nhiều giai đoạn | File `.pdf.exe`, dropped artifacts, C2 DNS/HTTP, fake exfil, HKCU Run persistence marker |
| `05_usb_suspicious_file_scenario.ps1` | USB worm/lateral copy | `autorun.inf`, tên file lừa đảo, copy sang share giả lập, beacon INetSim, registry scan result |
| `06_ransomware_like_early_detection.ps1` | Ransomware/wiper impact | Tạo 90 file giả lập, ghi hash trước/sau, overwrite + rename `.locked.demo`, ransom note, marker xóa backup |
| `99_cleanup_safe_tests.ps1` | Dọn dẹp | Xóa thư mục tạm, registry mô phỏng và Run key mô phỏng |

## Cách chạy trong Windows sandbox

Mở PowerShell trong Windows sandbox:

```powershell
cd C:\Users\nttin\Desktop\safe-test
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```

Chạy đúng 3 kịch bản chính:

```powershell
.\04_email_attachment_scenario.ps1
.\05_usb_suspicious_file_scenario.ps1
.\06_ransomware_like_early_detection.ps1
```

Dọn dẹp sau khi chụp hình/log:

```powershell
.\99_cleanup_safe_tests.ps1
```

## Kết quả cần chụp

- PowerShell báo script chạy xong.
- Thư mục output trong `%TEMP%`.
- File `features_*.csv`.
- File `timeline_*.csv`.
- Log INetSim có domain `group05-demo.test`.
- Registry dưới `HKCU:\Software\ANMA_Group05`.

## Lưu ý khi thuyết trình

Nói rõ với thầy: nhóm không phá VM thật, mà dùng **impact simulation có kiểm soát**. Điểm nặng nằm ở số lượng artifact, chuỗi hành vi đa giai đoạn và dữ liệu phân tích thu được, không nằm ở việc làm hỏng máy ảo.
