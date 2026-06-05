# Đồ án cuối kỳ - Phân tích mã độc

## Chủ đề 23: Hệ thống học máy kết hợp đặc trưng tĩnh và đặc trưng động

Đồ án xây dựng một hệ thống hỗ trợ phân tích/phát hiện mã độc bằng học máy (Machine Learning). Hệ thống kết hợp hai nhóm đặc trưng:

- **Đặc trưng tĩnh (static features)**: đặc trưng lấy trực tiếp từ file mà không cần chạy mẫu.
- **Đặc trưng động (dynamic features)**: đặc trưng hành vi thu được khi chạy mẫu trong môi trường lab cô lập.

Mục tiêu cuối cùng là biến thông tin từ file và log hành vi thành bảng đặc trưng, sau đó dùng mô hình học máy để dự đoán mẫu là `benign`, `suspicious` hoặc `malware-like`.

## Trạng thái hiện tại

Nhóm 05 đã hoàn thành phần nền:

- Dựng lab VMware gồm Ubuntu 20.04 và Windows 10 x64.
- Tạo mạng riêng `VMnet5`, dải `192.168.5.0/24`.
- Cấu hình Ubuntu `192.168.5.10` chạy INetSim làm fake Internet.
- Cấu hình Windows `192.168.5.20` làm sandbox.
- Tạo snapshot sạch cho hai VM.
- Chạy thành công 3 kịch bản mô phỏng an toàn.
- INetSim đã ghi nhận DNS/HTTP log từ Windows sandbox.

Phần còn thiếu để hoàn chỉnh phần **học máy**:

- Trích xuất đặc trưng tĩnh.
- Phân tích log động thành đặc trưng.
- Gộp đặc trưng thành file CSV.
- Huấn luyện mô hình Random Forest.
- Đánh giá bằng Accuracy, Precision, Recall, F1-score và Confusion Matrix.

Chi tiết tiến độ xem tại:

```text
nguyentactrinhbay/docs/tien-do-va-roadmap-ml.md
```

## Ý tưởng tổng quan

Luồng xử lý của đề tài:

```text
Mẫu đầu vào
  -> Phân tích tĩnh
  -> Phân tích động
  -> Trích xuất đặc trưng
  -> Gộp đặc trưng
  -> Học máy
  -> Dự đoán / Điểm rủi ro
  -> Đánh giá
```

Nói dễ hiểu:

- Phân tích tĩnh là xem “hồ sơ” của file.
- Phân tích động là cho file chạy trong phòng lab rồi quan sát hành vi.
- Học máy là học từ các đặc trưng đó để dự đoán mức rủi ro.

## Mô hình lab nhóm 05

```text
Máy host
    |
    | VMnet5 - mạng nội bộ host-only - 192.168.5.0/24
    |
    +---- Ubuntu 20.04 - 192.168.5.10
    |       INetSim: DNS/HTTP/HTTPS/FTP/SMTP
    |
    +---- Windows 10 x64 - 192.168.5.20
            Sandbox chạy mẫu
```

Vai trò từng máy:

- **Ubuntu 20.04**: chạy INetSim, giả lập Internet, thu log DNS/HTTP/SMTP/FTP.
- **Windows 10 x64**: máy sandbox/nạn nhân để chạy mẫu và ghi nhận hành vi.
- **Host**: lưu code, tài liệu, dataset, script train ML và kết quả báo cáo.

## Ba kịch bản chính đã chốt

| STT | Kịch bản | Mục tiêu | Nhóm đặc trưng chính |
| --- | --- | --- | --- |
| 1 | Phân loại file đính kèm email | Phân tích file đính kèm email đáng ngờ | Đặc trưng tĩnh + DNS/HTTP + tiến trình |
| 2 | Quét file nghi ngờ từ USB | Kiểm tra file nghi ngờ từ USB | Ngữ cảnh + file + registry |
| 3 | Phát hiện sớm hành vi giống ransomware | Phát hiện sớm hành vi đổi tên file hàng loạt | Đổi tên file + registry + ghi chú |

Script mô phỏng an toàn tương ứng:

```powershell
.\04_email_attachment_scenario.ps1
.\05_usb_suspicious_file_scenario.ps1
.\06_ransomware_like_early_detection.ps1
```

Lưu ý: các script này là mẫu mô phỏng an toàn, không phải mã độc thật. Mục tiêu là kiểm tra luồng xử lý, tạo log và chứng minh cách thu đặc trưng động.

## Đặc trưng tĩnh dự kiến

Các đặc trưng tĩnh sẽ được lấy từ file mà không chạy file:

- SHA256/MD5.
- Kích thước file.
- Entropy.
- Số lượng section trong file PE.
- Tên section bất thường.
- Import DLL/API.
- Số API đáng ngờ.
- Strings chứa URL/IP/domain.
- Dấu hiệu packer/obfuscation.
- Tên file có hai phần mở rộng, ví dụ `.pdf.exe`.

Kết quả đầu ra dự kiến:

```text
dataset/static_features.csv
```

## Đặc trưng động dự kiến

Các đặc trưng động được lấy từ log khi mẫu chạy trong sandbox:

- Số truy vấn DNS.
- Số yêu cầu HTTP.
- Domain/URL được truy vấn.
- Số tiến trình được tạo.
- Số file được tạo.
- Số file bị đổi tên.
- Số registry key bị sửa.
- Có tạo file ghi chú giống ransomware hay không.
- Có tạo dấu hiệu `autorun` hay không.

Kết quả đầu ra dự kiến:

```text
dataset/dynamic_features.csv
```

## Học máy dự kiến

Mô hình đề xuất:

```text
Random Forest
```

Lý do chọn Random Forest:

- Phù hợp dữ liệu dạng bảng.
- Dễ triển khai cho đồ án môn học.
- Có thể xem độ quan trọng của đặc trưng.
- Dễ giải thích khi bảo vệ.

Kết quả đầu ra dự kiến:

```text
dataset/final_features.csv
models/random_forest_model.pkl
results/metrics/classification_report.txt
results/figures/confusion_matrix.png
```

Chỉ số đánh giá:

- Accuracy - độ chính xác tổng thể.
- Precision - độ chính xác khi cảnh báo.
- Recall - khả năng bắt đúng mẫu nguy hiểm.
- F1-score.
- Ma trận nhầm lẫn (Confusion Matrix).
- Độ quan trọng của đặc trưng (Feature Importance).

## Tài liệu quan trọng

| Tài liệu | Mục đích |
| --- | --- |
| `nguyentactrinhbay/docs/giai-thich-de-tai.md` | Giải thích khái niệm và cách trả lời vấn đáp |
| `nguyentactrinhbay/docs/kich-ban-chot-nhom05.md` | Bản chốt 3 kịch bản, lời dắt và chỗ chèn ảnh |
| `nguyentactrinhbay/docs/tien-do-va-roadmap-ml.md` | Đã làm gì, còn thiếu gì, lộ trình học máy |
| `nguyentactrinhbay/docs/kich-ban-thuc-te-nhom05.md` | Kịch bản thực tế chi tiết |
| `nguyentactrinhbay/docs/kich-ban-thuc-te-nhom05.pdf` | Bản PDF của kịch bản thực tế |
| `nguyentactrinhbay/docs/huong-dan-xem-ket-qua.md` | Hướng dẫn xem kết quả trên Windows/Ubuntu |
| `nguyentactrinhbay/docs/network-plan-group05.md` | Kế hoạch mạng nhóm 05 |
| `nguyentactrinhbay/docs/lab-status-2026-06-05.md` | Trạng thái lab đã kiểm tra |
| `samples/safe-test/README.md` | Hướng dẫn chạy các mẫu kiểm thử an toàn |

## Thư mục ảnh báo cáo

Ảnh minh hoạ cho 3 kịch bản chốt đặt tại:

```text
nguyentactrinhbay/docs/image/kich-ban-chot/
```

Tên ảnh gợi ý:

```text
01-vmnet5.png
02-windows-ipconfig.png
03-ubuntu-ip-inetsim.png
04-powershell-email.png
05-inetsim-email-log.png
06-powershell-usb.png
07-usb-folder.png
08-powershell-ransomware-like.png
09-ransomware-dummy-files.png
10-feature-table.png
```

## Cấu trúc thư mục đề xuất

```text
DACK/
  README.md
  samples/
    safe-test/
  nguyentactrinhbay/
    docs/
      giai-thich-de-tai.md
      kich-ban-chot-nhom05.md
      tien-do-va-roadmap-ml.md
      lab-status-2026-06-05.md
      image/
        kich-ban-chot/
  dataset/
    raw/
      malware/
      benign/
    static_features/
    dynamic_logs/
    processed/
  scripts/
    extract_static.py
    parse_inetsim_logs.py
    merge_features.py
    train_model.py
  models/
  results/
    metrics/
    figures/
```

## Phân công nhóm 3 thành viên

| Thành viên | Phần phụ trách |
| --- | --- |
| Bạn 1 | Phân tích tĩnh + kịch bản file đính kèm email |
| Bạn 2 | Ubuntu INetSim + log mạng động |
| Bạn 3 | Hành vi trên máy Windows + bảng đặc trưng CSV + học máy |

## Lưu ý an toàn

- Không chạy malware trên máy thật.
- Không để Windows sandbox ra Internet thật khi chạy mẫu.
- Luôn revert snapshot trước khi chạy mẫu mới.
- Không đưa mẫu mã độc lên GitHub hoặc chia sẻ công khai.
- Mô phỏng an toàn hiện tại chỉ dùng để kiểm tra luồng xử lý, không thay thế hoàn toàn mẫu mã độc thật nếu giảng viên yêu cầu.

## Câu chốt khi thuyết trình

> Nhóm em xây dựng hệ thống hỗ trợ phát hiện mã độc bằng học máy, dựa trên việc kết hợp đặc trưng tĩnh và đặc trưng động. Đặc trưng tĩnh cho biết đặc điểm của file trước khi chạy, còn đặc trưng động cho biết hành vi của mẫu trong sandbox. Nhóm dùng Ubuntu INetSim để ghi nhận truy vấn DNS/HTTP và Windows 10 làm sandbox. Sau khi thu đặc trưng, nhóm dùng Random Forest để dự đoán mức rủi ro của mẫu.
