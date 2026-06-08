# Hướng dẫn xem kết quả 3 kịch bản nặng đô

Tài liệu này chỉ áp dụng cho 3 kịch bản chính:

```powershell
.\04_email_attachment_scenario.ps1
.\05_usb_suspicious_file_scenario.ps1
.\06_ransomware_like_early_detection.ps1
```

## 1. Kết quả trên Windows

Sau khi chạy, mở PowerShell và kiểm tra:

```powershell
dir $env:TEMP\ANMA_Group05_EmailAttachment
dir $env:TEMP\ANMA_Group05_USB_Sim
dir $env:TEMP\ANMA_Group05_RansomwareLike
```

## 2. Kịch bản email dropper

Thư mục output:

```text
%TEMP%\ANMA_Group05_EmailAttachment
```

File cần xem/chụp:

```text
email_attachment_scenario.txt
timeline_email_dropper.csv
features_email_dropper.csv
DroppedPayloads\
Staging\
```

Registry cần xem:

```powershell
reg query HKCU\Software\ANMA_Group05\EmailDropper /s
reg query HKCU\Software\Microsoft\Windows\CurrentVersion\Run /v Group05InvoiceUpdater
```

## 3. Kịch bản USB worm

Thư mục output:

```text
%TEMP%\ANMA_Group05_USB_Sim
```

File cần xem/chụp:

```text
usb_worm_scenario.txt
timeline_usb_worm.csv
features_usb_worm.csv
quarantine_manifest.csv
USB_DRIVE_SIM\
NetworkShare_SIM\
```

Registry cần xem:

```powershell
reg query HKCU\Software\ANMA_Group05\USBWormSim /s
```

## 4. Kịch bản ransomware/wiper

Thư mục output:

```text
%TEMP%\ANMA_Group05_RansomwareLike
```

File cần xem/chụp:

```text
ransomware_wiper_impact.txt
timeline_ransomware_wiper.csv
hash_before_after.csv
features_ransomware_wiper.csv
VictimFiles_SIM\
README_RESTORE_FILES_DEMO.txt
```

Registry cần xem:

```powershell
reg query HKCU\Software\ANMA_Group05\RansomwareLike /s
```

## 5. Kết quả trên Ubuntu INetSim

Mở Terminal Ubuntu:

```bash
sudo grep -Ei "group05|invoice|cdn-invoice|api-checkin|usb-sync|192\.168\.5\.20" /var/log/inetsim/service.log | tail -n 100
```

Dấu hiệu cần thấy:

- `invoice-update.group05-demo.test`
- `cdn-invoice.group05-demo.test`
- `api-checkin.group05-demo.test`
- `usb-sync.group05-demo.test`
- HTTP request từ Windows `192.168.5.20`

## 6. Ảnh nên đưa vào báo cáo

1. PowerShell chạy 3 script thành công.
2. INetSim log có DNS/HTTP.
3. `features_email_dropper.csv`.
4. `features_usb_worm.csv`.
5. `features_ransomware_wiper.csv`.
6. Thư mục `DroppedPayloads`.
7. Thư mục `NetworkShare_SIM`.
8. Thư mục `VictimFiles_SIM` có file `.locked.demo`.
9. File `hash_before_after.csv`.
10. Registry `HKCU:\Software\ANMA_Group05`.
