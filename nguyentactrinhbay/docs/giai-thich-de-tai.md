# Giải thích đề tài số 23

## 1. Tên đề tài

**Một hệ thống học máy kết hợp đặc trưng tĩnh và đặc trưng động để phân tích/phát hiện mã độc.**

Nói dễ hiểu:

> Mình xây một hệ thống học máy để nhận biết một file có khả năng là mã độc hay không, dựa trên cả thông tin lấy trực tiếp từ file và hành vi của file khi nó được chạy trong môi trường lab an toàn.

## 2. Vấn đề đề tài muốn giải quyết

Trong phân tích mã độc, nếu chỉ nhìn file mà không chạy thì có thể nhanh và an toàn, nhưng đôi khi không thấy được hành vi thật. Ngược lại, nếu chỉ chạy file trong sandbox thì thấy được hành vi, nhưng tốn thời gian và có rủi ro nếu lab cấu hình không an toàn.

Vì vậy đề tài chọn hướng kết hợp:

- **Phân tích tĩnh (static analysis)**: phân tích file mà không chạy.
- **Phân tích động (dynamic analysis)**: chạy file trong lab và quan sát hành vi.
- **Học máy (Machine Learning)**: học từ các đặc trưng đó để phân loại/phát hiện mã độc.

Ý nghĩa chính:

- Tận dụng ưu điểm của cả hai hướng phân tích.
- Tạo dữ liệu có cấu trúc từ file và hành vi.
- Dùng ML để tự động hóa một phần quá trình nhận diện mã độc.

## 3. Đặc trưng tĩnh là gì?

**Đặc trưng tĩnh (static features)** là các đặc trưng lấy từ file mà không cần thực thi file.

Ví dụ mình có một file `sample.exe`. Mình không bấm chạy nó, chỉ đọc cấu trúc của nó để lấy thông tin.

Một số đặc trưng tĩnh thường dùng:

| Nhóm đặc trưng | Ví dụ | Ý nghĩa |
| --- | --- | --- |
| Hash | MD5, SHA1, SHA256 | Định danh duy nhất cho mẫu |
| Kích thước file | `512 KB`, `2 MB` | File quá nhỏ/quá lớn có thể bất thường |
| PE header | Machine type, timestamp, entry point | Xem cấu trúc file Windows executable |
| Section | `.text`, `.data`, `.rsrc`, tên section lạ | Malware/packer hay tạo section bất thường |
| Entropy | `7.8`, `6.1` | Entropy cao có thể là file bị pack/mã hóa |
| Import DLL/API | `kernel32.dll`, `advapi32.dll`, `ws2_32.dll` | Gợi ý file có dùng tiến trình, registry, mạng |
| Strings | URL, IP, command, registry path | Có thể lộ dấu hiệu C2/persistence |
| Packer indicator | UPX, Themida, section lạ | Gợi ý file bị đóng gói/làm rối |

Ví dụ:

Nếu file có import các API như:

- `CreateRemoteThread`
- `VirtualAlloc`
- `WriteProcessMemory`
- `RegSetValue`
- `InternetOpen`
- `HttpSendRequest`

thì mình có thể nghi ngờ file có khả năng liên quan đến injection, duy trì tồn tại hoặc giao tiếp mạng.

### Ưu điểm của đặc trưng tĩnh

- Nhanh.
- An toàn hơn vì không cần chạy file.
- Có thể xử lý nhiều mẫu cùng lúc.
- Dễ chuyển thành bảng dữ liệu cho ML.

### Nhược điểm của đặc trưng tĩnh

- Malware có thể bị pack hoặc obfuscate để che giấu thông tin.
- Không thấy được hành vi thật lúc chạy.
- Có thể bỏ sót malware chỉ kích hoạt khi có điều kiện đặc biệt.

## 4. Đặc trưng động là gì?

**Đặc trưng động (dynamic features)** là các đặc trưng thu được khi cho mẫu chạy trong môi trường lab/sandbox.

Nói dễ hiểu:

> Phân tích tĩnh là nhìn “hồ sơ” của file. Phân tích động là cho file vào phòng kín rồi quan sát nó làm gì.

Một số đặc trưng động thường dùng:

| Nhóm hành vi | Ví dụ | Ý nghĩa |
| --- | --- | --- |
| Tiến trình | Tạo tiến trình mới, gọi `cmd.exe`, `powershell.exe` | Có thể thực thi lệnh hoặc tải payload |
| Hệ thống file | Tạo file trong `%Temp%`, `%AppData%`, Startup | Có thể thả file hoặc tạo cơ chế duy trì tồn tại |
| Registry | Sửa `Run`, `RunOnce`, service key | Có thể tự khởi động cùng Windows |
| Mạng | Truy vấn DNS, yêu cầu HTTP, kết nối TCP | Có thể kết nối C2 hoặc tải dữ liệu |
| Dịch vụ/tác vụ | Tạo service, scheduled task | Cơ chế duy trì tồn tại |
| Bộ nhớ/injection | Ghi vào tiến trình khác | Hành vi thường gặp ở malware |

Ví dụ:

Khi chạy một mẫu, mình thấy:

- Nó tạo file trong `%AppData%`.
- Nó sửa registry key `HKCU\Software\Microsoft\Windows\CurrentVersion\Run`.
- Nó truy vấn DNS đến một domain lạ.
- Nó gửi yêu cầu HTTP đến INetSim.

Những hành vi này là đặc trưng động rất có giá trị.

### Ưu điểm của đặc trưng động

- Thấy được hành vi thực tế.
- Phát hiện được dấu hiệu mà phân tích tĩnh không thấy.
- Hữu ích khi malware bị pack hoặc che giấu code.

### Nhược điểm của đặc trưng động

- Tốn thời gian.
- Cần lab an toàn.
- Malware có thể phát hiện VM/sandbox rồi không chạy thật.
- Mỗi lần chạy mẫu phải revert snapshot để tránh nhiễm chéo.

## 5. Vì sao phải kết hợp phân tích tĩnh và phân tích động?

Vì mỗi hướng có điểm mạnh và điểm yếu riêng.

| Cách làm | Điểm mạnh | Điểm yếu |
| --- | --- | --- |
| Chỉ phân tích tĩnh | Nhanh, an toàn, dễ mở rộng | Dễ bị qua mặt bởi packer/obfuscation |
| Chỉ phân tích động | Thấy hành vi thật | Tốn thời gian, phụ thuộc môi trường chạy |
| Kết hợp tĩnh + động | Có nhiều góc nhìn hơn, dữ liệu giàu hơn | Cần xây luồng xử lý phức tạp hơn |

Câu trả lời ngắn gọn khi bị hỏi:

> Kết hợp phân tích tĩnh và phân tích động giúp mô hình ML có thông tin đầy đủ hơn. Đặc trưng tĩnh cho biết cấu trúc và dấu hiệu bên trong file, còn đặc trưng động cho biết hành vi thật khi file chạy. Khi ghép cả hai, hệ thống có thể giảm hạn chế của từng phương pháp riêng lẻ và tăng độ tin cậy khi phát hiện mã độc.

## 6. Học máy nằm ở đâu trong đề tài?

Học máy không tự “hiểu” file EXE như con người. Mình phải biến file và log hành vi thành các con số.

Ví dụ bảng dữ liệu cuối cùng:

| sha256 | file_size | entropy | import_count | suspicious_api_count | dns_count | http_count | registry_write_count | label |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| abc123 | 502144 | 7.8 | 45 | 12 | 3 | 10 | 6 | malware |
| def456 | 120000 | 5.2 | 12 | 1 | 0 | 0 | 1 | benign |

Trong bảng này:

- Mỗi dòng là một mẫu.
- Mỗi cột là một đặc trưng.
- `label` là nhãn đúng: `malware` hoặc `benign`.

Sau đó mô hình ML học quy luật từ dữ liệu cũ để dự đoán mẫu mới.

Các mô hình phù hợp:

- Logistic Regression: dễ giải thích, làm mốc so sánh ban đầu.
- Random Forest: phù hợp dữ liệu dạng bảng, dễ dùng.
- XGBoost/LightGBM: mạnh hơn nhưng cài đặt và giải thích phức tạp hơn.

Với đồ án môn học, **Random Forest** là lựa chọn hợp lý nhất để trình diễn.

## 7. Lab hiện tại có đủ không?

Có. Với đề tài này, **2 máy ảo là đủ cho bản triển khai chính**:

1. **Ubuntu 20.04**
   - Chạy INetSim.
   - Giả lập Internet.
   - Thu log DNS/HTTP/SMTP/FTP.
   - Có thể chạy thêm `tcpdump` để bắt traffic.

2. **Windows 10 x64**
   - Là máy sandbox/nạn nhân.
   - Chạy mẫu mã độc.
   - Thu log bằng Sysmon, Procmon, Regshot, Wireshark.

Không bắt buộc cài thêm máy ảo khác.

## 8. Khi nào mới cần thêm VM?

Chỉ cần thêm VM nếu nhóm muốn mở rộng hoặc làm phần trình diễn đẹp hơn.

Một số VM phụ có thể có, nhưng không bắt buộc:

| VM phụ | Khi nào cần | Có bắt buộc không |
| --- | --- | --- |
| Kali Linux | Muốn dùng thêm công cụ phân tích/security | Không |
| Windows thứ hai | Muốn so sánh hành vi trên môi trường khác | Không |
| Ubuntu/Server riêng cho ML | Dataset lớn, muốn tách máy huấn luyện mô hình | Không |
| ELK/Splunk/Wazuh | Muốn dashboard log chuyên nghiệp | Không |

Kết luận:

> Với phạm vi đồ án cuối kỳ, nhóm nên giữ mô hình 2 VM để dễ kiểm soát, dễ giải thích và dễ trình diễn. Máy thật/host có thể dùng để viết code, huấn luyện ML và làm báo cáo.

## 9. Kiến trúc nhóm mình nên trình bày

```text
                 Máy host
          Code + huấn luyện ML + báo cáo
                       |
            Mạng VMware cô lập
                       |
       +---------------+---------------+
       |                               |
+---------------+              +----------------+
| Ubuntu 20.04  |              | Windows 10 x64 |
| INetSim       |<------------>| Sandbox victim |
| Internet giả  |              | Chạy mẫu       |
| Log mạng      |              | Log Sysmon     |
+---------------+              +----------------+
```

Luồng xử lý:

1. Đưa mẫu vào thư mục dataset.
2. Chạy script phân tích tĩnh để lấy đặc trưng từ file.
3. Chạy mẫu trong Windows sandbox.
4. Thu log hành vi từ Windows và INetSim.
5. Phân tích log thành đặc trưng động.
6. Gộp đặc trưng tĩnh + đặc trưng động.
7. Huấn luyện mô hình ML.
8. Đánh giá kết quả và trình diễn dự đoán.

## 10. Công cụ nên cài

### Trên Ubuntu 20.04

- INetSim.
- tcpdump.
- Wireshark nếu cần giao diện.
- Python 3.
- Một thư mục riêng để lưu log INetSim.

### Trên Windows 10 x64

- Sysmon.
- Procmon.
- Process Explorer.
- Regshot.
- Wireshark.
- PEStudio hoặc Detect It Easy.
- Python nếu muốn chạy script ngay trên Windows.

### Trên host hoặc Ubuntu

- Python.
- `pandas`
- `numpy`
- `scikit-learn`
- `matplotlib`
- `seaborn`
- `pefile`

## 11. Các khái niệm cần nắm để không bị hỏi bí

### Malware/mã độc là gì?

Malware là phần mềm độc hại được tạo ra để gây hại, đánh cắp dữ liệu, chiếm quyền điều khiển, mã hóa dữ liệu, theo dõi người dùng hoặc duy trì truy cập trái phép.

### Phân tích mã độc là gì?

Malware analysis là quá trình phân tích mã độc để hiểu nó là gì, hoạt động ra sao, gây hại như thế nào, có dấu hiệu nhận diện nào và cách phòng chống/ứng phó.

### Phân tích tĩnh là gì?

Là phân tích file mà không chạy file. Ví dụ đọc PE header, import table, strings, entropy, section.

### Phân tích động là gì?

Là chạy mẫu trong môi trường an toàn rồi quan sát hành vi như tiến trình, file, registry, mạng.

### Đặc trưng là gì?

Feature là một đặc trưng được biểu diễn thành dữ liệu để mô hình ML học. Ví dụ `file_size`, `entropy`, `dns_count`, `registry_write_count`.

### Nhãn là gì?

Label là nhãn đúng của mẫu, ví dụ `malware` hoặc `benign`.

### Mô hình ML là gì?

Là thuật toán học từ dữ liệu đã có nhãn để dự đoán nhãn cho mẫu mới.

### Vì sao cần sandbox?

Vì không được chạy malware trên máy thật. Sandbox/lab giúp cô lập mẫu, quan sát hành vi và revert về trạng thái sạch sau khi phân tích.

### INetSim là gì?

INetSim là công cụ giả lập dịch vụ Internet trong lab, ví dụ DNS, HTTP, FTP, SMTP. Khi malware cố kết nối ra ngoài, nó sẽ gặp INetSim thay vì Internet thật. Nhờ đó mình vừa an toàn hơn, vừa thu được log mạng.

### Vì sao phải dùng snapshot?

Sau khi chạy malware, máy Windows có thể bị thay đổi file, registry, service hoặc cấu hình hệ thống. Snapshot giúp quay lại trạng thái sạch ban đầu để phân tích mẫu tiếp theo.

## 12. Câu hỏi thầy có thể hỏi và câu trả lời mẫu

### Câu 1: Đề tài của nhóm em làm gì?

Nhóm em xây dựng một hệ thống phát hiện/phân loại mã độc bằng học máy. Hệ thống kết hợp đặc trưng tĩnh lấy trực tiếp từ file và đặc trưng động lấy từ hành vi khi chạy mẫu trong sandbox. Sau đó nhóm ghép các đặc trưng này thành dataset và huấn luyện mô hình để dự đoán mẫu là malware hay benign.

### Câu 2: Đặc trưng tĩnh khác đặc trưng động như thế nào?

Đặc trưng tĩnh được lấy khi không chạy file, ví dụ hash, PE header, section, entropy, import API và strings. Đặc trưng động được lấy khi chạy file trong môi trường lab, ví dụ tiến trình được tạo, file/registry bị sửa, truy vấn DNS, yêu cầu HTTP và kết nối mạng.

### Câu 3: Vì sao không dùng static thôi?

Nếu chỉ dùng phân tích tĩnh thì nhanh và an toàn, nhưng malware có thể bị pack hoặc obfuscate nên thông tin bên trong bị che giấu. Khi đó phân tích tĩnh có thể không thấy hành vi thật. Vì vậy nhóm kết hợp thêm đặc trưng động.

### Câu 4: Vì sao không dùng dynamic thôi?

Phân tích động thấy được hành vi thật nhưng tốn thời gian, cần lab an toàn và có thể bị malware phát hiện môi trường VM rồi không hoạt động. Đặc trưng tĩnh bổ sung thêm thông tin cấu trúc file, giúp mô hình có nhiều dữ liệu hơn.

### Câu 5: INetSim dùng để làm gì?

INetSim được dùng để giả lập Internet trong lab. Khi malware truy vấn DNS hoặc gửi yêu cầu HTTP, các request đó đi về Ubuntu chạy INetSim thay vì Internet thật. Nhóm có thể thu log mạng an toàn hơn.

### Câu 6: Tại sao phải cô lập mạng?

Vì nếu Windows sandbox có Internet thật, malware có thể kết nối đến máy chủ điều khiển, tải thêm payload, phát tán hoặc gây hại ra ngoài. Cô lập mạng giúp bảo đảm an toàn khi phân tích.

### Câu 7: ML học từ cái gì?

ML học từ bảng đặc trưng. Mỗi mẫu được biểu diễn bằng các con số như entropy, số API import đáng ngờ, số truy vấn DNS, số yêu cầu HTTP, số registry write. Mô hình dùng các đặc trưng này để học sự khác biệt giữa malware và benign.

### Câu 8: Nhóm đánh giá mô hình bằng gì?

Nhóm có thể dùng Accuracy, Precision, Recall, F1-score và Confusion Matrix. Với malware detection, Recall rất quan trọng vì nếu malware thật mà bị dự đoán nhầm là benign thì nguy hiểm.

### Câu 9: Vì sao chọn Random Forest?

Random Forest phù hợp với dữ liệu dạng bảng, dễ triển khai, chịu được nhiều loại đặc trưng và có thể xem độ quan trọng đặc trưng để giải thích đặc trưng nào ảnh hưởng nhiều đến dự đoán.

### Câu 10: Hai VM có đủ không?

Đủ cho phạm vi đồ án. Ubuntu 20.04 chạy INetSim và thu log mạng, Windows 10 x64 dùng làm sandbox chạy mẫu và thu log hành vi. Máy host có thể dùng để viết code, huấn luyện mô hình và làm báo cáo. Các VM khác chỉ là mở rộng, không bắt buộc.

## 13. Cách nói ngắn gọn khi thuyết trình

Nhóm em làm đề tài phát hiện mã độc bằng học máy, kết hợp đặc trưng tĩnh và đặc trưng động. Đặc trưng tĩnh là thông tin lấy từ file mà không chạy, như PE header, entropy, import API và strings. Đặc trưng động là hành vi khi chạy mẫu trong sandbox, như tạo tiến trình, sửa registry, tạo file và kết nối mạng. Nhóm dùng Ubuntu chạy INetSim để giả lập Internet và Windows 10 làm sandbox. Sau khi thu đặc trưng, nhóm ghép dữ liệu và huấn luyện mô hình Random Forest để phân loại mẫu malware/benign, rồi đánh giá bằng Accuracy, Precision, Recall, F1-score và Confusion Matrix.

## 14. Chốt lại cho nhóm

Điều quan trọng nhất của đề tài không phải là cài thật nhiều công cụ, mà là chứng minh được luồng xử lý:

```text
Mẫu đầu vào -> Đặc trưng tĩnh -> Đặc trưng động -> Gộp dataset -> Huấn luyện ML -> Đánh giá -> Trình diễn dự đoán
```

Nếu nhóm trình bày rõ luồng xử lý này, giải thích được phân tích tĩnh/phân tích động là gì, vì sao cần INetSim, vì sao cần snapshot và vì sao kết hợp đặc trưng giúp mô hình tốt hơn, thì đã nắm được phần cốt lõi của đề tài.
