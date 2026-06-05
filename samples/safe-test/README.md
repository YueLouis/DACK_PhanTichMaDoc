# Mẫu kiểm thử an toàn cho nhóm 05

Thư mục này chứa các mẫu kiểm thử **an toàn**, dùng để kiểm tra lab và luồng xử lý phân tích trước khi dùng mẫu mã độc thật.

Các mẫu này không phá hoại hệ thống, không đánh cắp dữ liệu, không lây lan và không chứa payload độc hại. Mục tiêu là tạo hành vi mô phỏng để Sysmon, Procmon và INetSim có log phục vụ đồ án.

## Danh sách mẫu

| File | Mục tiêu | Hành vi tạo ra |
| --- | --- | --- |
| `01_benign_baseline.bat` | Kịch bản mốc lành tính | In thông tin đơn giản, tạo log text trong `%TEMP%` |
| `02_network_to_inetsim.ps1` | Kịch bản hành vi mạng | Gọi DNS/HTTP đến INetSim `192.168.5.10` |
| `03_file_registry_activity.ps1` | Kịch bản file/registry | Tạo file thử nghiệm và registry key không tự khởi động |
| `04_email_attachment_scenario.ps1` | Kịch bản file đính kèm email | Giả lập file đính kèm gọi DNS/HTTP về INetSim |
| `05_usb_suspicious_file_scenario.ps1` | Kịch bản file nghi ngờ từ USB | Tạo thư mục USB giả lập, dấu hiệu `autorun` và kết quả quét registry |
| `06_ransomware_like_early_detection.ps1` | Kịch bản giống ransomware | Tạo và đổi tên file giả lập trong `%TEMP%`, ghi chú trình diễn |
| `99_cleanup_safe_tests.ps1` | Dọn dẹp | Xóa file/registry do mẫu kiểm thử tạo |

## Cách chạy trong Windows sandbox

Mở PowerShell với quyền thường hoặc Administrator, chuyển đến thư mục chứa mẫu:

```powershell
cd C:\Users\nttin\Desktop\safe-test
```

Nếu PowerShell chặn script, chạy:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```

Chạy từng mẫu:

```powershell
.\01_benign_baseline.bat
.\02_network_to_inetsim.ps1
.\03_file_registry_activity.ps1
.\04_email_attachment_scenario.ps1
.\05_usb_suspicious_file_scenario.ps1
.\06_ransomware_like_early_detection.ps1
```

Dọn dẹp:

```powershell
.\99_cleanup_safe_tests.ps1
```

## Lưu ý trình diễn

- Đây là mẫu mô phỏng an toàn, không phải malware thật.
- Dùng để kiểm tra log trước: Sysmon, Procmon, Wireshark, INetSim.
- Khi trình diễn với thầy, nói rõ đây là mẫu mô phỏng an toàn để kiểm tra luồng xử lý.
- Trước khi chạy malware thật, vẫn phải khôi phục Windows về snapshot sạch.
