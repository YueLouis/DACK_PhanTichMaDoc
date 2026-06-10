# Thiết lập lab và trạng thái hiện tại

> Cập nhật 10/06/2026: hai VM đã cấu hình xong, ba kịch bản đã chạy, INetSim đã
> thu log, môi trường Python ML và `pefile` đã cài trên Ubuntu. Nhóm không cần
> cài thêm công cụ để hoàn thành phạm vi hiện tại.

## Có cần cài thêm VM không?

Không bắt buộc. Với phạm vi đồ án, nhóm dùng 2 VM là đủ:

- **Ubuntu 20.04**: chạy INetSim, trích xuất static và chạy Machine Learning.
- **Windows 10 x64**: sandbox/nạn nhân để chạy mẫu, thu log tiến trình/file/registry/mạng.

Các VM khác như Kali, Wazuh, ELK hoặc Windows thứ hai chỉ là mở rộng và không
cần cho sản phẩm hiện tại.

## Thứ tự làm đề xuất

### Bước 1: Mở Ubuntu 20.04 trước

Việc cần kiểm tra:

- Ubuntu khởi động bình thường.
- INetSim đã cài.
- Biết IP của Ubuntu trong mạng VMnet riêng.
- INetSim có thể khởi động được.
- Thư mục log INetSim nằm ở đâu.

Kết quả cần ghi lại:

```text
Ubuntu IP:
INetSim config path:
INetSim log path:
VMnet đang dùng:
```

### Bước 2: Mở Windows 10 x64

Việc cần kiểm tra:

- Windows khởi động bình thường.
- Windows nằm cùng VMnet với Ubuntu.
- Windows ping được Ubuntu.
- DNS/Gateway của Windows trỏ về Ubuntu nếu muốn mọi request đi qua INetSim.
- Có PowerShell và ba script kịch bản.

Các công cụ mở rộng, **không bắt buộc và không dùng để tạo kết quả hiện tại**:

- Sysmon.
- Procmon.
- Process Explorer.
- Regshot.
- Wireshark.
- PEStudio hoặc Detect It Easy.

Kết quả cần ghi lại:

```text
Windows IP:
Ubuntu IP ping được không:
DNS của Windows:
Gateway của Windows:
Snapshot sạch đã tạo chưa:
```

### Bước 3: Kiểm tra kết nối lab

Từ Windows kiểm tra:

- Ping đến Ubuntu.
- Truy cập thử HTTP/DNS giả lập nếu INetSim đang chạy.
- Kiểm tra Ubuntu có ghi log khi Windows gửi request hay không.

Nếu Ubuntu ghi được log, nghĩa là luồng mạng động đã ổn.

### Bước 4: Tạo snapshot sạch

Snapshot nên có:

- Ubuntu: `Clean-INetSim-Ready`
- Windows: `Clean-Sandbox-Ready`

Tạo snapshot sau khi:

- VM khởi động ổn.
- Mạng giữa 2 VM ổn.
- INetSim chạy được.
- Windows đã có công cụ ghi log cơ bản.

### Bước 5: Kiểm thử bằng mẫu lành tính trước

Đừng chạy malware ngay.

Nên kiểm thử luồng xử lý bằng file lành tính trước:

- `notepad.exe`
- Bộ cài 7-Zip
- Bộ cài VLC

Mục tiêu:

- Biết cách lấy đặc trưng tĩnh.
- Biết cách bật log.
- Biết cách thu log sau khi chạy mẫu.
- Biết cách khôi phục snapshot.

### Bước 6: Sau khi luồng xử lý ổn mới dùng mẫu mã độc

Khi dùng mẫu mã độc:

- Đảm bảo Windows không ra Internet thật.
- Đảm bảo Ubuntu INetSim đang chạy.
- Đảm bảo đã có snapshot sạch.
- Chạy từng mẫu một.
- Sau mỗi mẫu thì thu log rồi khôi phục snapshot.

## Việc nhóm nên làm ngay hôm nay

1. Chụp màn hình cấu hình card mạng của Ubuntu và Windows.
2. Ghi lại VMnet đang dùng.
3. Bật Ubuntu, lấy IP.
4. Bật Windows, lấy IP.
5. Kiểm tra Windows ping Ubuntu.
6. Start INetSim.
7. Tạo snapshot sạch.
8. Làm thử kịch bản 1 với file lành tính.

## Tiêu chí biết thiết lập đã ổn

Thiết lập được xem là ổn khi:

- Windows và Ubuntu thấy nhau trong cùng mạng VMnet.
- Windows không ra Internet thật.
- INetSim trên Ubuntu chạy được.
- INetSim ghi được log khi Windows phát sinh request.
- Windows có công cụ log hành vi.
- Có snapshot sạch để quay lại trạng thái ban đầu.
