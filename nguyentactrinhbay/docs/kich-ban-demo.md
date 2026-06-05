# Kịch bản trình diễn đề tài

## Mục tiêu

Thầy yêu cầu ít nhất 3 kịch bản, nên nhóm nên chọn các kịch bản chứng minh được toàn bộ luồng xử lý:

```text
Mẫu đầu vào -> Đặc trưng tĩnh -> Đặc trưng động -> Gộp đặc trưng -> Dự đoán ML -> Nhận xét
```

Không nên chọn kịch bản quá phức tạp ngay từ đầu. Mục tiêu là nhóm giải thích rõ được vì sao mẫu bị dự đoán là malware/benign dựa trên đặc trưng tĩnh và đặc trưng động.

## Tổng quan 3 kịch bản đề xuất

| Kịch bản | Mục tiêu | Mẫu dùng | Điểm cần chứng minh |
| --- | --- | --- | --- |
| 1. Mốc lành tính | Chứng minh hệ thống nhận diện file lành tính | Notepad, bộ cài 7-Zip, bộ cài Chrome hoặc công cụ hợp pháp | Ít hành vi đáng ngờ, không duy trì tồn tại, ít kết nối mạng bất thường |
| 2. Hành vi mạng đáng ngờ | Chứng minh đặc trưng động từ INetSim có giá trị | Mẫu malware an toàn trong lab hoặc mẫu kiểm thử do giảng viên/dataset cung cấp | Có DNS/HTTP request, INetSim ghi log, mô hình tăng mức nghi ngờ |
| 3. Hành vi file/registry/persistence | Chứng minh hành vi hệ thống giúp phát hiện mã độc | Mẫu malware trong lab hoặc mẫu kiểm thử được kiểm soát | Có tạo file, sửa registry, tạo tiến trình/service/task |

## Kịch bản 1: Mốc lành tính

### Ý tưởng

Chạy hệ thống với một file lành tính để chứng minh mô hình không chỉ đoán bừa tất cả là malware.

Mẫu có thể dùng:

- `notepad.exe`
- Bộ cài 7-Zip.
- Bộ cài VLC/Chrome nếu có sẵn.
- Một file `.exe` hợp pháp nhỏ.

### Đặc trưng tĩnh kỳ vọng

- Entropy không quá bất thường.
- Import API bình thường.
- Không có nhiều string đáng ngờ.
- Không có dấu hiệu packer mạnh.
- Section PE tương đối bình thường.

### Đặc trưng động kỳ vọng

- Ít hoặc không tạo tiến trình con đáng ngờ.
- Ít hoặc không sửa registry nhạy cảm.
- Không tạo cơ chế duy trì tồn tại.
- Kết nối mạng ít hoặc không đáng ngờ.

### Kết quả mong muốn

Mô hình dự đoán:

```text
benign
```

### Cách giải thích khi trình diễn

> Đây là kịch bản mốc với file lành tính. Đặc trưng tĩnh không có nhiều dấu hiệu bất thường, đặc trưng động cũng không ghi nhận hành vi như tạo cơ chế duy trì tồn tại hoặc kết nối đáng ngờ. Vì vậy mô hình dự đoán mẫu là benign.

## Kịch bản 2: Hành vi mạng đáng ngờ

### Ý tưởng

Chạy một mẫu có hành vi kết nối mạng trong lab. Ubuntu chạy INetSim sẽ giả lập Internet và ghi lại DNS/HTTP request.

Kịch bản này dùng để chứng minh **đặc trưng mạng động** có ích.

### Thành phần liên quan

- Ubuntu 20.04: INetSim.
- Windows 10 x64: chạy mẫu.
- Log cần thu:
  - Log INetSim.
  - Wireshark/tcpdump nếu có.
  - Sự kiện mạng của Sysmon nếu cấu hình được.

### Đặc trưng động kỳ vọng

- `dns_query_count > 0`
- `http_request_count > 0`
- Có domain hoặc URL được ghi lại.
- Có kết nối từ Windows sang Ubuntu INetSim.

### Kết quả mong muốn

Mô hình dự đoán:

```text
malware hoặc suspicious
```

Tùy dataset, nếu nhóm chỉ làm phân loại nhị phân thì dùng `malware`. Nếu muốn diễn giải mềm hơn trong báo cáo thì gọi là `suspicious behavior`.

### Cách giải thích khi trình diễn

> Mẫu này khi chạy đã phát sinh hành vi mạng. Do sandbox không cho ra Internet thật, request được chuyển về INetSim trên Ubuntu. Log INetSim cho thấy mẫu có hoạt động DNS/HTTP. Các đặc trưng động như số DNS query, số HTTP request và số kết nối mạng giúp mô hình đánh giá mẫu đáng ngờ hơn.

## Kịch bản 3: Hành vi file/registry/persistence

### Ý tưởng

Chạy một mẫu có hành vi thay đổi hệ thống, ví dụ tạo file, sửa registry hoặc tạo tiến trình/service/task. Đây là nhóm hành vi rất thường được dùng để malware duy trì tồn tại hoặc thực thi payload.

Kịch bản này chứng minh **đặc trưng động trên máy Windows** có ích.

### Thành phần liên quan

- Windows 10 x64.
- Sysmon.
- Procmon.
- Regshot.

### Đặc trưng động kỳ vọng

- `process_create_count > 0`
- `file_create_count > 0`
- `registry_write_count > 0`
- Có thể có `service_create_count` hoặc `scheduled_task_count` nếu mẫu có persistence.

### Kết quả mong muốn

Mô hình dự đoán:

```text
malware hoặc suspicious
```

### Cách giải thích khi trình diễn

> Mẫu này không chỉ có thông tin tĩnh đáng ngờ mà còn tạo ra hành vi trên máy Windows như tạo file, tạo tiến trình hoặc sửa registry. Đây là các dấu hiệu thường gặp trong malware để thả payload hoặc duy trì tồn tại. Vì vậy đặc trưng động giúp mô hình phân biệt tốt hơn so với chỉ nhìn file ban đầu.

## Vì sao 3 kịch bản này hợp lý?

Ba kịch bản này tạo thành một câu chuyện rõ:

1. **Mốc lành tính**: hệ thống biết nhận diện mẫu lành tính.
2. **Hành vi mạng**: hệ thống tận dụng log INetSim để phát hiện hành vi mạng.
3. **Hành vi file/registry/persistence**: hệ thống tận dụng log Windows để phát hiện hành vi trên máy.

Khi thuyết trình, nhóm có thể nói:

> Nhóm không chỉ trình diễn một mẫu duy nhất, mà xây ba kịch bản để kiểm tra ba tình huống khác nhau: file lành tính, mẫu có hành vi mạng và mẫu có hành vi thay đổi hệ thống. Điều này giúp chứng minh việc kết hợp đặc trưng tĩnh và đặc trưng động có ý nghĩa thực tế.

## Thứ tự trình diễn đề xuất

### Trình diễn 1: Mốc lành tính

1. Chọn file lành tính.
2. Trích xuất đặc trưng tĩnh.
3. Chạy trong sandbox hoặc dùng log trống/ít hành vi.
4. Gộp đặc trưng.
5. Mô hình dự đoán benign.

### Trình diễn 2: Hành vi mạng

1. Bật Ubuntu INetSim.
2. Bật Windows sandbox.
3. Chạy mẫu trong Windows.
4. Xem log INetSim có DNS/HTTP request.
5. Phân tích log thành đặc trưng động.
6. Mô hình dự đoán malware/suspicious.

### Trình diễn 3: Hành vi trên máy Windows

1. Revert Windows về snapshot sạch.
2. Bật Sysmon/Procmon/Regshot.
3. Chạy mẫu.
4. Thu log tiến trình/file/registry.
5. Phân tích log thành đặc trưng động.
6. Mô hình dự đoán malware/suspicious.

## Lưu ý an toàn

- Không dùng Internet thật cho Windows sandbox.
- Luôn revert snapshot trước mỗi kịch bản.
- Chỉ dùng mẫu được phép dùng trong phạm vi học tập/lab.
- Nếu chưa có mẫu mã độc an toàn, trước tiên có thể dùng mẫu kiểm thử/mô phỏng để chứng minh luồng xử lý.
- Không đưa mẫu mã độc vào repo GitHub công khai.

## Câu trả lời ngắn khi thầy hỏi về kịch bản

> Nhóm em xây 3 kịch bản trình diễn. Kịch bản 1 dùng file lành tính để kiểm tra mốc bình thường. Kịch bản 2 dùng mẫu có hành vi mạng để chứng minh đặc trưng mạng động từ INetSim. Kịch bản 3 dùng mẫu có hành vi tạo file/sửa registry/tạo tiến trình để chứng minh đặc trưng động trên máy Windows. Ba kịch bản này giúp đánh giá hệ thống ở cả trường hợp benign, malware có hành vi mạng và malware có hành vi duy trì tồn tại/sửa đổi hệ thống.
