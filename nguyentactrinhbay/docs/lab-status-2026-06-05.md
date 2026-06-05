# Trạng thái lab - 2026-06-05

## Tóm tắt

Trạng thái hiện tại xác nhận Ubuntu/Windows đã chạy và INetSim đã cài. Tuy nhiên `VMnet3` đang là mạng của lab `NSMS_Lab03`, nên không nên dùng chung cho đồ án phân tích mã độc.

Kế hoạch mạng mới cho nhóm 05 nằm ở:

```text
docs/network-plan-group05.md
```

## VMware

VMware Workstation đang chạy 2 VM:

- `D:\Virtual Machines\Ubuntu 20.04\Ubuntu 20.04.vmx`
- `D:\Virtual Machines\Win 10\Windows 10 x64.vmx`

VMware Tools:

- Ubuntu 20.04: đã cài.
- Windows 10 x64: đã cài.

## Mạng

Theo cấu hình hiện tại trên VMware, Ubuntu đang dùng:

- Network Adapter: `Custom`
- VMnet: `VMnet3`
- Loại mạng: `Host-only`

IP hiện tại:

| VM | IP hiện tại |
| --- | --- |
| Ubuntu 20.04 | `192.168.56.100/24` |
| Windows 10 x64 | `192.168.56.50` |

Kiểm tra từ Ubuntu sang Windows:

```text
PING 192.168.56.50
3 packets transmitted, 3 received, 0% packet loss
```

Kết luận hiện tại:

- Hai VM đang thấy nhau trong cùng mạng `192.168.56.0/24`.
- Nhưng `VMnet3` không nên dùng cho đồ án này vì đã thuộc lab `NSMS_Lab03`.
- Nên chuyển cả hai VM sang `VMnet5` với dải `192.168.5.0/24`.

## Ubuntu 20.04

INetSim đã được cài và đang chạy.

Thông tin kiểm tra:

```text
Service: inetsim.service
Trạng thái: active (running)
File chạy: /usr/bin/inetsim
Đường dẫn cấu hình: /etc/inetsim
Đường dẫn log: /var/log/inetsim
```

Ban đầu `http_80_tcp` của INetSim bị lỗi vì `apache2` chiếm port 80. Đã dừng/tắt `apache2` và khởi động lại INetSim.

Sau khi sửa:

```text
inetsim.service: active
192.168.56.100:80 -> inetsim_http_80
```

Một số dịch vụ/cổng INetSim đang lắng nghe trên `192.168.56.100`:

| Dịch vụ | Port |
| --- | --- |
| DNS | `53/tcp`, `53/udp` |
| HTTP | `80/tcp` |
| HTTPS | `443/tcp` |
| FTP | `21/tcp` |
| SMTP | `25/tcp` |
| POP3 | `110/tcp` |
| IRC | `6667/tcp` |

Log INetSim hiện có:

```text
/var/log/inetsim/main.log
/var/log/inetsim/service.log
/var/log/inetsim/report/
```

## Windows 10 x64

Đã xác nhận được:

- VM đang chạy.
- VMware Tools đã cài.
- IP hiện tại là `192.168.56.50`.
- Ubuntu ping được Windows.

Chưa kiểm tra trực tiếp được bên trong Windows bằng VMware guest command vì chưa có tài khoản/mật khẩu Windows. Cần kiểm tra thủ công các mục sau:

- Windows có ping được Ubuntu `192.168.56.100` không.
- DNS của Windows đã trỏ về `192.168.56.100` chưa.
- Gateway của Windows có đang để trống hoặc trỏ về lab đúng cách không.
- Sysmon đã cài chưa.
- Procmon/Regshot/Wireshark/PEStudio đã có chưa.

## Việc cần làm tiếp

1. Trong Windows, mở `cmd` và chạy:

```bat
ipconfig /all
ping 192.168.56.100
nslookup example.com 192.168.56.100
```

2. Nếu `nslookup` có phản hồi từ Ubuntu/INetSim thì kịch bản mạng đã ổn.

3. Kiểm tra công cụ Windows:

```bat
where sysmon
where procmon
where wireshark
```

4. Nếu Sysmon chưa có, cần cài Sysmon trước khi chạy kịch bản hành vi trên máy Windows.

5. Sau khi mạng và công cụ ổn, tạo snapshot:

```text
Ubuntu: Clean-INetSim-Ready
Windows: Clean-Sandbox-Ready
```

## Cập nhật cấu hình nhóm 05

Sau khi tạo `VMnet5`, DHCP của `VMnet5` đã được tắt. Hai VM hiện đang có 2 card mạng:

```text
ethernet0: VMnet5 - mạng lab host-only
ethernet1: VMnet8 - mạng NAT
```

Khuyến nghị vận hành:

- Dùng `VMnet8/NAT` chỉ để cài công cụ, cập nhật package hoặc tải thư viện khi chưa chạy malware.
- Khi chạy malware/trình diễn chính thức, Windows sandbox phải tắt NAT để malware không ra Internet thật.
- `VMnet5` là mạng lab chính của đồ án nhóm 05.

Trạng thái Ubuntu sau khi cấu hình:

```text
ens33: 192.168.5.10/24       # VMnet5 - mạng lab
ens37: 192.168.234.130/24    # VMnet8 - NAT
default route: 192.168.234.2 qua ens37
```

INetSim đã được cập nhật bind về IP nhóm 05:

```text
service_bind_address 192.168.5.10
dns_default_ip 192.168.5.10
```

Các service quan trọng đang listen trên `192.168.5.10`:

```text
DNS:   53/tcp, 53/udp
HTTP:  80/tcp
HTTPS: 443/tcp
FTP:   21/tcp
SMTP:  25/tcp
```

Kiểm tra DNS fake từ host:

```text
nslookup example.com 192.168.5.10
Server:  www.inetsim.org
Address: 192.168.5.10
Name:    example.com
Address: 192.168.5.10
```

Windows cần cấu hình tiếp:

```text
VMnet5 adapter:
  IP address: 192.168.5.20
  Subnet mask: 255.255.255.0
  Default gateway: bỏ trống
  DNS: 192.168.5.10

VMnet8/NAT adapter:
  Dùng tạm khi cài công cụ.
  Disable trước khi chạy malware.
```

## Cập nhật kiểm tra 2 VM

Ngày kiểm tra: `2026-06-05`

VMware:

```text
Running VMs: 2
Ubuntu 20.04: ethernet0 VMnet5, ethernet1 VMnet8
Windows 10 x64: ethernet0 VMnet5, ethernet1 VMnet8
```

Host VMware adapters:

```text
VMnet5: 192.168.5.1/24
VMnet8: 192.168.234.1/24
VMnet3: 192.168.100.254/24
VMnet1: 192.168.102.1/24
```

Ubuntu:

```text
VMware Tools reported IP: 192.168.5.10
ens33: 192.168.5.10/24       # VMnet5
ens37: 192.168.234.130/24    # VMnet8 NAT
INetSim: active
DNS fake test: nslookup example.com 192.168.5.10 -> 192.168.5.10
```

Windows:

```text
VMware Tools reported IP: 192.168.5.20
```

Tuy nhiên kết nối tới Windows chưa đạt:

```text
Host -> 192.168.5.20: chưa ping được
Ubuntu 192.168.5.10 -> Windows 192.168.5.20: Destination Host Unreachable
```

Nhận định:

- Ubuntu/INetSim đã đúng.
- Windows có thể đang đặt `192.168.5.20` nhầm vào adapter NAT, hoặc adapter VMnet5 trong Windows đang bị tắt/ngắt kết nối.
- Cần mở Windows chạy `ipconfig /all` để xác định đúng adapter nào đang giữ IP `192.168.5.20`.

## Cập nhật sau khi sửa Windows

Windows đã được đặt đúng IP trên card `VMnet5`.

Kiểm tra cuối:

```text
Windows VMware Tools reported IP: 192.168.5.20
Host -> Ubuntu 192.168.5.10: OK, 0% loss
Host -> Windows 192.168.5.20: OK, 0% loss
Ubuntu 192.168.5.10 -> Windows 192.168.5.20: OK, 0% loss
INetSim DNS fake: OK
```

ARP trên host xác nhận:

```text
192.168.5.10 -> 00-0c-29-dc-e7-b3
192.168.5.20 -> 00-0c-29-2a-a1-f4
```

Trạng thái hiện tại:

```text
Mạng lab: SẴN SÀNG
Ubuntu INetSim: SẴN SÀNG
Windows VMnet5: SẴN SÀNG
```

Việc cần làm trước khi chạy malware:

```text
Disable card NAT/VMnet8 trên Windows.
Tạo snapshot sạch cho Ubuntu và Windows.
```

## Cập nhật sau khi chạy mẫu kiểm thử an toàn

Đã chạy thành công trong Windows sandbox:

```text
01_benign_baseline.bat
02_network_to_inetsim.ps1
03_file_registry_activity.ps1
```

Kết quả trên Windows:

```text
Đã tạo mốc lành tính:
C:\Users\nttin\AppData\Local\Temp\anma_group05_benign_baseline.txt

Kết quả mô phỏng mạng:
C:\Users\nttin\AppData\Local\Temp\ANMA_Group05_Test\network_to_inetsim.txt

Đã tạo mô phỏng file/registry:
C:\Users\nttin\AppData\Local\Temp\ANMA_Group05_Test\file_registry_activity.txt
HKCU:\Software\ANMA_Group05\SafeTest
```

Kết quả INetSim ghi nhận từ Windows `192.168.5.20`:

```text
Truy vấn DNS:
group05-demo.test -> 192.168.5.10

Yêu cầu HTTP:
GET http://group05-demo.test/network-demo.txt
GET http://192.168.5.10/direct-demo.txt
```

Kết luận:

```text
Kịch bản kiểm thử an toàn 1 - mốc lành tính: OK
Kịch bản kiểm thử an toàn 2 - hành vi mạng qua INetSim: OK
Kịch bản kiểm thử an toàn 3 - hành vi file/registry: OK
```

## Cập nhật sau khi chạy 3 kịch bản thực tế

Đã chạy thành công trong Windows sandbox:

```text
04_email_attachment_scenario.ps1
05_usb_suspicious_file_scenario.ps1
06_ransomware_like_early_detection.ps1
```

Kết quả PowerShell Windows:

```text
Kịch bản file đính kèm email đã chạy xong.
Kết quả đầu ra:
C:\Users\nttin\AppData\Local\Temp\ANMA_Group05_EmailAttachment\email_attachment_scenario.txt

Kịch bản USB nghi ngờ đã chạy xong.
Thư mục USB giả lập:
C:\Users\nttin\AppData\Local\Temp\ANMA_Group05_USB_Sim\USB_DRIVE_SIM

Kịch bản giống ransomware đã chạy xong an toàn.
Thư mục chứa file giả lập:
C:\Users\nttin\AppData\Local\Temp\ANMA_Group05_RansomwareLike\Documents
```

Kết quả INetSim ghi nhận cho kịch bản email attachment:

```text
IP nguồn: 192.168.5.20
Truy vấn DNS: invoice-update.group05-demo.test
Phản hồi DNS: invoice-update.group05-demo.test -> 192.168.5.10
Yêu cầu HTTP: GET http://invoice-update.group05-demo.test/checkin
Server: INetSim HTTP Server
```

Kết luận:

```text
Kịch bản 1 - Phân tích file đính kèm email: OK
Kịch bản 2 - Kiểm tra file nghi ngờ từ USB: OK
Kịch bản 3 - Phát hiện sớm hành vi giống ransomware: OK
```
