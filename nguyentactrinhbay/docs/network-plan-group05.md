# Kế hoạch mạng cho nhóm 05

## Kết luận

Không nên dùng `VMnet3` cho đồ án phân tích mã độc vì `VMnet3` đang là mạng của lab giám sát `NSMS_Lab03`.

Nếu dùng chung `VMnet3`, đồ án này có thể:

- Làm bẩn log giám sát của lab NSMS.
- Gây nhầm lưu lượng malware/INetSim với lưu lượng của lab khác.
- Gây trùng IP/DNS/gateway nếu hai lab cấu hình khác nhau.
- Làm khó giải thích khi thầy hỏi sơ đồ mạng đồ án.

Vì vậy nhóm 05 nên dùng một VMnet riêng.

## VMnet đề xuất

| Mục | Giá trị |
| --- | --- |
| VMnet | `VMnet5` |
| Loại mạng | Host-only - mạng nội bộ giữa host và VM |
| Subnet | `192.168.5.0/24` |
| DHCP | Tắt hoặc không dùng |
| Internet thật | Không có |

Lý do chọn `VMnet5`:

- Gắn với số nhóm 05, dễ nhớ khi trình bày.
- Tách khỏi `VMnet3` của NSMS_Lab03.
- Tách khỏi `VMnet1` và `VMnet8` mặc định của VMware.

## Kế hoạch IP

| Thiết bị | IP | Vai trò |
| --- | --- | --- |
| Ubuntu 20.04 | `192.168.5.10/24` | INetSim, Internet giả lập, máy thu log |
| Windows 10 x64 | `192.168.5.20/24` | Sandbox/nạn nhân chạy mẫu |
| Host adapter VMnet5 | `192.168.5.1/24` hoặc `192.168.5.254/24` | Tùy VMware cấp, không bắt buộc dùng |

## Cấu hình DNS/Gateway đề xuất

### Ubuntu 20.04

```text
IP address: 192.168.5.10
Subnet mask: 255.255.255.0
Gateway: bỏ trống
DNS: bỏ trống hoặc 127.0.0.1
```

### Windows 10 x64

```text
IP address: 192.168.5.20
Subnet mask: 255.255.255.0
Default gateway: bỏ trống
Preferred DNS server: 192.168.5.10
```

Giải thích:

- Windows trỏ DNS về Ubuntu để domain giả lập đi vào INetSim.
- Không đặt gateway ra Internet thật để tránh malware thoát ra ngoài.
- Với các request HTTP theo domain, INetSim sẽ trả về IP giả lập và ghi log.

## Các bước cấu hình trong VMware

### Bước 1: Tạo hoặc kiểm tra VMnet5

Mở:

```text
VMware Workstation -> Edit -> Virtual Network Editor
```

Chọn `Change Settings` nếu cần quyền admin.

Cấu hình:

```text
VMnet5
Type: Host-only
Subnet IP: 192.168.5.0
Subnet mask: 255.255.255.0
Use local DHCP service: tắt nếu dùng IP tĩnh
Connect a host virtual adapter: bật nếu muốn host ping được VM
```

### Bước 2: Đổi network adapter của hai VM

Tắt hoặc shutdown hai VM trước khi đổi để cấu hình sạch.

Với cả hai VM:

```text
VM Settings -> Network Adapter -> Custom -> VMnet5
```

Áp dụng cho:

- Ubuntu 20.04.
- Windows 10 x64.

### Bước 3: Đặt IP tĩnh trong Ubuntu

Dự kiến:

```bash
sudo nmcli con show
sudo nmcli con mod "Wired connection 1" ipv4.addresses 192.168.5.10/24 ipv4.method manual
sudo nmcli con mod "Wired connection 1" ipv4.gateway ""
sudo nmcli con mod "Wired connection 1" ipv4.dns ""
sudo nmcli con up "Wired connection 1"
ip -br addr
```

Nếu tên connection không phải `"Wired connection 1"`, thay bằng tên thật hiện ra từ `nmcli con show`.

### Bước 4: Đặt IP tĩnh trong Windows

Mở:

```text
Control Panel -> Network and Internet -> Network Connections
```

Chọn adapter VMware, vào:

```text
Properties -> Internet Protocol Version 4 (TCP/IPv4)
```

Điền:

```text
IP address: 192.168.5.20
Subnet mask: 255.255.255.0
Default gateway: để trống
Preferred DNS server: 192.168.5.10
```

### Bước 5: Sửa INetSim bind address nếu cần

INetSim phải lắng nghe trên IP mới của Ubuntu:

```text
192.168.5.10
```

Kiểm tra file:

```bash
sudo nano /etc/inetsim/inetsim.conf
```

Các dòng quan trọng:

```text
service_bind_address 192.168.5.10
dns_default_ip 192.168.5.10
```

Sau đó khởi động lại:

```bash
sudo systemctl restart inetsim
sudo systemctl status inetsim --no-pager
```

## Kiểm tra sau cấu hình

Trên Ubuntu:

```bash
ip -br addr
sudo ss -lntup | grep -E ':53|:80|:443'
```

Trên Windows:

```bat
ipconfig /all
ping 192.168.5.10
nslookup google.com 192.168.5.10
```

Kết quả mong muốn:

- Windows ping được Ubuntu.
- `nslookup` trả về IP `192.168.5.10`.
- INetSim có log DNS/HTTP trong `/var/log/inetsim/service.log`.

## Câu trả lời khi thầy hỏi

> Nhóm em dùng VMnet5 riêng cho đồ án vì nhóm 05 và để tách khỏi các lab khác. Ubuntu có IP 192.168.5.10 chạy INetSim làm Internet giả lập, Windows 10 có IP 192.168.5.20 làm sandbox. Windows trỏ DNS về Ubuntu, không có Internet thật, nên khi mẫu phát sinh lưu lượng thì request được ghi log bởi INetSim.

## Cập nhật sau khi tạo VMnet5

Ngày kiểm tra: `2026-06-05`

VMnet5 đã được tạo thành công trên host:

```text
VMware Network Adapter VMnet5: Up
Host IP: 192.168.5.1/24
Subnet: 192.168.5.0/24
DHCP: Enabled
Vùng DHCP hiện tại: 192.168.5.10 - 192.168.5.100
DHCP DNS hiện tại: 192.168.5.1
```

Khuyến nghị thực tế cho đồ án:

- Không nên để hai VM chính dùng DHCP hoàn toàn.
- Nên đặt IP tĩnh cho Ubuntu và Windows để lúc trình diễn không bị đổi IP.
- Ubuntu chạy INetSim phải có IP cố định vì Windows sẽ trỏ DNS về Ubuntu.
- DHCP hiện tại phát DNS là `192.168.5.1`, trong khi đồ án cần DNS là `192.168.5.10`.

Phương án đơn giản nhất:

```text
Tắt DHCP trên VMnet5.
Ubuntu: 192.168.5.10/24
Windows: 192.168.5.20/24
Windows DNS: 192.168.5.10
Gateway: bỏ trống
```

Nếu muốn giữ DHCP để cấp IP cho máy phụ, hãy đổi vùng DHCP sang khoảng không đụng IP tĩnh:

```text
Start IP: 192.168.5.100
End IP: 192.168.5.200
```

Sau đó vẫn đặt hai VM chính tĩnh:

```text
Ubuntu: 192.168.5.10
Windows: 192.168.5.20
```
