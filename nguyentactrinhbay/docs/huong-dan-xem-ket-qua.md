# Hướng dẫn xem kết quả kiểm tra lab và mẫu kiểm thử

## 1. Kết quả hiện ở đâu?

Khi chạy mẫu kiểm thử trong Windows, kết quả nằm ở 4 nơi chính:

| Nơi xem | Dùng để xem gì |
| --- | --- |
| PowerShell Windows | Script chạy thành công hay lỗi |
| File trong `%TEMP%` của Windows | Kết quả đầu ra do mẫu kiểm thử tạo |
| Registry Windows | Registry key do kịch bản file/registry tạo |
| Log INetSim trên Ubuntu | Truy vấn DNS/yêu cầu HTTP từ Windows |

## 2. Kết quả trên PowerShell Windows

Nếu chạy đúng, PowerShell sẽ có các dòng kiểu:

```text
Đã tạo log kiểm thử lành tính:
C:\Users\nttin\AppData\Local\Temp\anma_group05_benign_baseline.txt

Mô phỏng mạng đã hoàn tất. Kết quả đầu ra:
C:\Users\nttin\AppData\Local\Temp\ANMA_Group05_Test\network_to_inetsim.txt

Mô phỏng file/registry đã hoàn tất.
Đã tạo đường dẫn registry: HKCU:\Software\ANMA_Group05\SafeTest
```

Đây là bằng chứng kịch bản đã chạy trong Windows sandbox.

## 3. Kết quả file trên Windows

Mở PowerShell trong Windows và chạy:

```powershell
dir $env:TEMP\ANMA_Group05_Test
dir $env:TEMP\ANMA_Group05_EmailAttachment
dir $env:TEMP\ANMA_Group05_USB_Sim
dir $env:TEMP\ANMA_Group05_RansomwareLike
```

Các file quan trọng:

```text
%TEMP%\anma_group05_benign_baseline.txt
%TEMP%\ANMA_Group05_Test\network_to_inetsim.txt
%TEMP%\ANMA_Group05_Test\file_registry_activity.txt
%TEMP%\ANMA_Group05_EmailAttachment\email_attachment_scenario.txt
%TEMP%\ANMA_Group05_USB_Sim\usb_suspicious_file_scenario.txt
%TEMP%\ANMA_Group05_RansomwareLike\ransomware_like_early_detection.txt
```

## 4. Kết quả registry trên Windows

Mở PowerShell hoặc CMD trong Windows:

```powershell
reg query HKCU\Software\ANMA_Group05 /s
```

Nếu có kết quả, nghĩa là kịch bản file/registry hoặc USB/ransomware-like đã tạo registry key thử nghiệm.

## 5. Kết quả mạng trên Ubuntu INetSim

Mở Terminal trong Ubuntu:

```bash
sudo tail -n 120 /var/log/inetsim/service.log
```

Tìm các dòng có:

```text
192.168.5.20
group05-demo.test
invoice-update.group05-demo.test
network-demo.txt
direct-demo.txt
```

Lệnh lọc nhanh:

```bash
sudo grep -Ei "group05|invoice|network-demo|direct-demo|192\.168\.5\.20" /var/log/inetsim/service.log | tail -n 80
```

Ví dụ kết quả đúng:

```text
recv: Query Type A, Class IN, Name group05-demo.test
send: group05-demo.test 3600 IN A 192.168.5.10
recv: GET /network-demo.txt HTTP/1.1
Host: group05-demo.test
```

Ý nghĩa:

- Windows `192.168.5.20` đã hỏi DNS Ubuntu.
- INetSim trả domain về `192.168.5.10`.
- Windows gửi yêu cầu HTTP vào INetSim.
- Kịch bản mạng động đã ghi được log.

## 6. Kết quả trong repo

Anh đã ghi lại các lần kiểm tra vào:

```text
nguyentactrinhbay/docs/lab-status-2026-06-05.md
```

File này dùng làm bằng chứng cấu hình lab:

- IP Ubuntu/Windows.
- Trạng thái INetSim.
- Kiểm thử DNS/HTTP.
- Kết quả mẫu kiểm thử an toàn.

## 7. Nên chụp màn hình gì để đưa vào báo cáo?

Nên chụp 5 ảnh:

1. VMware Virtual Network Editor: `VMnet5`, subnet `192.168.5.0`.
2. Windows `ipconfig`: IP `192.168.5.20`, DNS `192.168.5.10`.
3. Ubuntu `ip -br addr`: IP `192.168.5.10`.
4. PowerShell chạy mẫu kiểm thử thành công.
5. INetSim `service.log` có truy vấn DNS/yêu cầu HTTP từ `192.168.5.20`.
