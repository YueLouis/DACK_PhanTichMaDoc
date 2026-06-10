# Đối chiếu chủ đề 23 với sản phẩm nhóm 05

## Tên đề tài

**Một hệ thống Machine Learning kết hợp Static and Dynamic Features**

## Kết luận ngắn

Sản phẩm hiện tại **đúng hướng và có đủ pipeline cốt lõi** của đề tài ở mức
proof-of-concept. Hệ thống không chỉ tạo ba kịch bản mà đã:

1. Đọc file để lấy static features.
2. Thu dynamic features từ sandbox.
3. Ghép hai nhóm theo cùng mẫu.
4. Huấn luyện và đánh giá Machine Learning.
5. Dự đoán ba mẫu quan sát và một mẫu mới theo đầu vào.

## Đối chiếu yêu cầu

| Thành phần đề tài | Nhóm đã triển khai | Trạng thái |
| --- | --- | --- |
| File đầu vào | Ba script kịch bản và chức năng nhận file tùy chọn | Đã làm |
| Static Analysis | Đọc byte, entropy, string, URL, token và PE metadata mà không chạy file | Đã làm |
| Dynamic Analysis | Windows tạo artifact; Ubuntu INetSim ghi DNS/HTTP | Đã làm |
| Trích xuất feature | 17 static + 14 dynamic | Đã làm |
| Ghép feature | Ghép one-to-one theo `sample_id` và nhãn | Đã làm |
| Dataset | 800 mẫu mô phỏng cân bằng | Đã làm, PoC |
| ML model | Random Forest, bốn lớp | Đã làm |
| Đánh giá | Accuracy, Precision, Recall, F1, confusion matrix | Đã làm |
| Giải thích | Feature importance | Đã làm |
| Dự đoán mẫu lab | Ba mẫu `OBS_*` | Đã làm |
| Dự đoán mẫu mới | File + một dòng dynamic CSV | Đã làm |
| Hỗ trợ PE | Sections, imports, executable sections, Security Directory | Đã kiểm thử |
| Web UI | Không thuộc lõi pipeline hiện tại | Chưa làm, không bắt buộc |
| Benchmark malware thật | Tập PE lớn từ nguồn hợp lệ | Chưa làm |

## Static đã làm chính xác là gì?

`trich_xuat_dac_trung_tinh.py` mở file ở chế độ đọc byte. Nó không gọi, chạy
hay nạp file vào hệ điều hành.

Mọi loại file đều có các feature tổng quát:

- Kích thước và SHA-256 metadata.
- Entropy và tỷ lệ byte in được.
- Số dòng, chuỗi và URL.
- Số token liên quan extension, mạng, Registry, file operation và impact.

Nếu file là PE, hệ thống còn lấy:

- Số section.
- Số DLL import.
- Số hàm import.
- Số section có quyền executable.
- Có hay không một Security Directory nhúng.

Ba mẫu kịch bản của nhóm là PowerShell nên trường PE bằng `0`. Điều này là đúng
với loại file, không phải lỗi trích xuất.

## PE đã kiểm thử đến đâu?

Nhóm đã đọc tĩnh một file Notepad lành tính:

```text
is_pe                       = 1
pe_section_count            = 7
pe_import_dll_count         = 50
pe_import_function_count    = 315
pe_executable_section_count = 1
pe_has_digital_signature    = 0
```

Đây là bằng chứng bộ trích xuất hỗ trợ đầu vào PE. Nó không có nghĩa dataset
huấn luyện hiện tại là benchmark PE thật.

## Dynamic đã làm chính xác là gì?

Ba kịch bản tạo hành vi có kiểm soát trong `%TEMP%` và Registry HKCU. Ubuntu
INetSim tiếp nhận DNS/HTTP giả lập.

Dynamic CSV chứa 14 con số như số DNS query, HTTP request, registry write, file
overwrite, rename, network-share copy và fake exfil bytes. Các con số này được
ghép với static của đúng file bằng `sample_id`.

## Machine Learning nằm ở đâu?

Random Forest học quy luật từ bảng số:

```text
17 static + 14 dynamic + label
```

Mô hình không tự xem ảnh, không tự đọc báo cáo Word và không tự chạy malware.
Nhiệm vụ của ML là học quan hệ giữa feature và nhãn, sau đó dự đoán một dòng
feature mới.

## Vì sao chưa cần giao diện web?

Đề tài yêu cầu một hệ thống ML, không mặc định yêu cầu website. Một pipeline có
input, xử lý, model và output đã là hệ thống. Web chỉ là lớp giao diện bổ sung,
không làm thay đổi bản chất static, dynamic hoặc Machine Learning.

## Câu trả lời khi thầy hỏi phạm vi

> Nhóm em hoàn thành proof-of-concept của pipeline kết hợp static và dynamic.
> Static được trích trực tiếp từ file mà không thực thi; dynamic được thu từ
> Windows sandbox và Ubuntu INetSim; hai bảng được ghép theo sample ID rồi đưa
> vào Random Forest. Bộ trích xuất đã được kiểm thử với đầu vào PE lành tính,
> nhưng dataset huấn luyện vẫn là dữ liệu mô phỏng nên nhóm không tuyên bố đây
> là benchmark malware thực tế.

## Hướng phát triển đúng

- Thu thập tập PE benign/malware hợp lệ và đủ lớn.
- Tự động thu Sysmon, Procmon và PCAP.
- Xác minh Authenticode thay vì chỉ kiểm tra Security Directory.
- Chia train/test theo họ malware hoặc thời gian để giảm data leakage.
- Thêm web UI sau khi pipeline dữ liệu và model đã ổn định.
