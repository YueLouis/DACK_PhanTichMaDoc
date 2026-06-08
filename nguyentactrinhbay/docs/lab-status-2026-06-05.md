# Trạng thái lab nhóm 05

## Tóm tắt hiện tại

Lab nhóm 05 dùng đúng 2 VM chính:

- Ubuntu 20.04 chạy INetSim: `192.168.5.10`.
- Windows 10 x64 sandbox: `192.168.5.20`.
- Mạng riêng: `VMnet5`, subnet `192.168.5.0/24`.
- NAT/VMnet8 trên Windows phải tắt khi chạy kịch bản chính.

## Cấu hình mạng

```text
VMnet5: host-only
Subnet: 192.168.5.0/24
Ubuntu INetSim: 192.168.5.10
Windows sandbox: 192.168.5.20
Windows DNS: 192.168.5.10
Default gateway trên VMnet5: bỏ trống
```

## INetSim

INetSim trên Ubuntu dùng để giả lập Internet và ghi log:

```text
/var/log/inetsim/service.log
```

Dịch vụ quan trọng:

```text
DNS: 53/tcp, 53/udp
HTTP: 80/tcp
HTTPS: 443/tcp
FTP: 21/tcp
SMTP: 25/tcp
```

Lệnh kiểm tra nhanh:

```bash
sudo systemctl status inetsim --no-pager
sudo ss -lntup | grep -E ':53|:80|:443'
```

## Ba kịch bản chính

Chỉ giữ 3 kịch bản nặng đô:

| STT | Script | Kịch bản | Output |
| --- | --- | --- | --- |
| 1 | `04_email_attachment_scenario.ps1` | Email dropper nhiều giai đoạn | `%TEMP%\ANMA_Group05_EmailAttachment` |
| 2 | `05_usb_suspicious_file_scenario.ps1` | USB worm/lateral copy | `%TEMP%\ANMA_Group05_USB_Sim` |
| 3 | `06_ransomware_like_early_detection.ps1` | Ransomware/wiper impact | `%TEMP%\ANMA_Group05_RansomwareLike` |

Script dọn dẹp:

```powershell
.\99_cleanup_safe_tests.ps1
```

## Output cần xác nhận

### Kịch bản 1

```text
features_email_dropper.csv
timeline_email_dropper.csv
DroppedPayloads\
Staging\
```

### Kịch bản 2

```text
features_usb_worm.csv
timeline_usb_worm.csv
quarantine_manifest.csv
USB_DRIVE_SIM\
NetworkShare_SIM\
```

### Kịch bản 3

```text
features_ransomware_wiper.csv
timeline_ransomware_wiper.csv
hash_before_after.csv
VictimFiles_SIM\
README_RESTORE_FILES_DEMO.txt
```

## Log mạng cần thấy

Trên Ubuntu:

```bash
sudo grep -Ei "group05|invoice|cdn-invoice|api-checkin|usb-sync|192\.168\.5\.20" /var/log/inetsim/service.log | tail -n 100
```

IOC mạng:

- `invoice-update.group05-demo.test`
- `cdn-invoice.group05-demo.test`
- `api-checkin.group05-demo.test`
- `usb-sync.group05-demo.test`

## Ghi chú an toàn

Các kịch bản mới tạo tác động mạnh hơn, nhưng vẫn nằm trong vùng an toàn:

- Không sửa file hệ thống.
- Không đụng dữ liệu thật.
- Không xóa shadow copy thật.
- Không lây lan ra máy khác.
- Chỉ tạo marker và artifact trong `%TEMP%`.
- Cleanup có thể xóa registry marker và thư mục output.
