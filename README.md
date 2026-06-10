# Đồ án cuối kỳ - Phân tích mã độc

## Chủ đề 23

**Một hệ thống Machine Learning kết hợp Static and Dynamic Features**

Nhóm 05 xây dựng một proof-of-concept gồm đủ chuỗi xử lý:

```text
File đầu vào
  -> trích xuất đặc trưng tĩnh, không thực thi file
  -> thu thập đặc trưng động từ Windows sandbox và Ubuntu INetSim
  -> ghép hai nhóm đặc trưng theo sample_id
  -> huấn luyện Random Forest
  -> đánh giá và dự đoán lớp
```

Hệ thống phân loại bốn lớp:

- `benign`
- `email_dropper`
- `usb_worm`
- `ransomware_wiper`

## Trạng thái sản phẩm

### Đã làm và đã chạy

- Lab hai VM cô lập bằng VMnet5 Host-only.
- Ba kịch bản an toàn: Email Dropper, USB Worm và Ransomware/Wiper.
- Thu thập artifact file, Registry, timeline, DNS và HTTP.
- Trích xuất 17 đặc trưng tĩnh trực tiếp từ file mà không chạy file.
- Nhập 14 đặc trưng động từ kết quả sandbox.
- Ghép tĩnh và động thành 31 đặc trưng theo `sample_id`.
- Huấn luyện và so sánh ba cấu hình Random Forest.
- Dự đoán ba mẫu quan sát từ lab.
- Có chương trình nhận một file mới, ghép với một dòng đặc trưng động và dự đoán.

### Đã kiểm thử hỗ trợ PE

Bộ trích xuất tĩnh đã được thử với một bản `notepad.exe` lành tính trên Ubuntu.
File chỉ được đọc, không được thực thi. Kết quả:

| Thuộc tính | Giá trị |
| --- | ---: |
| Nhận diện PE | 1 |
| PE sections | 7 |
| DLL imports | 50 |
| Imported functions | 315 |
| Executable sections | 1 |
| Embedded Security Directory | 0 |

Giá trị chữ ký bằng `0` chỉ có nghĩa công cụ không thấy chữ ký nhúng trong
Security Directory của file được kiểm thử. Nó **không** có nghĩa file là mã độc
và cũng không phải kết quả xác minh độ tin cậy của chứng thư.

### Chưa làm và giới hạn

- Không dùng malware thật và không phát tán mã độc.
- Không xây dựng bộ benchmark PE lành tính/mã độc quy mô lớn.
- Không xác minh chuỗi tin cậy của chữ ký số.
- Không thu thập tự động Sysmon, Procmon hoặc PCAP.
- Không có giao diện web; hệ thống hiện là pipeline dòng lệnh trên Ubuntu.
- Dataset huấn luyện là dữ liệu mô phỏng có biến thiên, không đại diện cho độ
  chính xác ngoài thực tế.

## Kiến trúc lab

```text
Máy host
  |
  | VMnet5 Host-only - 192.168.5.0/24
  |
  +-- Ubuntu 20.04 - 192.168.5.10
  |     INetSim + Python + Machine Learning
  |
  +-- Windows 10 x64 - 192.168.5.20
        Sandbox chạy ba kịch bản an toàn
```

Hai VM hiện đã đủ cho phạm vi đồ án. Không cần cài thêm máy ảo.

## Ba kịch bản thực nghiệm

| STT | Kịch bản | Bằng chứng chính |
| --- | --- | --- |
| 1 | Email Dropper nhiều giai đoạn | Tệp giả dạng, dropped artifacts, HKCU Run marker, DNS/HTTP C2 giả lập, fake exfil |
| 2 | USB Worm và lateral copy | `autorun.inf`, tên tệp lừa đảo, shortcut marker, sao chép sang share mô phỏng, beacon INetSim |
| 3 | Ransomware/Wiper impact | Tạo, ghi đè và đổi tên 90 tệp giả lập, ransom note, hash trước/sau, marker phá backup |

Các script chỉ tác động dữ liệu giả lập trong `%TEMP%`:

```powershell
.\04_email_attachment_scenario.ps1
.\05_usb_suspicious_file_scenario.ps1
.\06_ransomware_like_early_detection.ps1
```

## Đặc trưng Machine Learning

### 17 đặc trưng tĩnh

Nhóm chung:

- Kích thước, entropy, tỷ lệ byte in được, số dòng và số chuỗi.
- Số URL và token liên quan phần mở rộng đáng ngờ.
- Token mạng, Registry, thao tác file và tác động phá hoại.

Nhóm chỉ có ý nghĩa khi đầu vào là PE:

- `is_pe`
- `pe_section_count`
- `pe_import_dll_count`
- `pe_import_function_count`
- `pe_executable_section_count`
- `pe_has_digital_signature`

Các trường PE bằng `0` đối với ba script PowerShell vì chúng không phải PE.

### 14 đặc trưng động

- DNS, HTTP, process, Registry và persistence.
- Số file được thả, tạo, ghi đè và đổi tên.
- Sao chép qua network share.
- Ransom note, marker lệnh phá hoại và số thư mục bị tác động.
- Số byte dữ liệu staging giả lập.

SHA-256 được lưu làm metadata nhận diện mẫu, không đưa vào huấn luyện để tránh
mô hình ghi nhớ file.

## Kết quả mới nhất

Dataset proof-of-concept có 800 mẫu cân bằng, chia 600 mẫu train và 200 mẫu
test:

| Cấu hình | Số đặc trưng | Accuracy | Macro F1 |
| --- | ---: | ---: | ---: |
| Chỉ tĩnh | 17 | 94,00% | 93,90% |
| Chỉ động | 14 | 97,50% | 97,52% |
| Kết hợp tĩnh + động | 31 | **98,50%** | **98,50%** |

Mô hình kết hợp dự đoán đúng `197/200` mẫu kiểm thử.

Ba mẫu quan sát từ lab:

| Mẫu | Dự đoán | Xác suất lớp được chọn |
| --- | --- | ---: |
| `OBS_EMAIL_001` | `email_dropper` | 98,38% |
| `OBS_USB_001` | `usb_worm` | 98,85% |
| `OBS_RANSOM_001` | `ransomware_wiper` | 100,00% |

Các chỉ số trên chỉ đánh giá pipeline proof-of-concept trên dữ liệu mô phỏng.

## Chạy trên Ubuntu

```bash
cd ~/anma-ml/machine_learning
source ~/anma-ml/.venv/bin/activate
./chay_toan_bo.sh
```

Pipeline tự động:

1. Đọc file và tạo `du_lieu_tinh_quan_sat.csv`.
2. Ghép với `du_lieu_dong_quan_sat.csv`.
3. Tạo dataset huấn luyện mô phỏng.
4. Huấn luyện, đánh giá và lưu ba mô hình.
5. Dự đoán ba mẫu quan sát.

## Tài liệu quan trọng

| Tài liệu | Nội dung |
| --- | --- |
| `machine_learning/DOI_CHIEU_DE_TAI_23.md` | Đối chiếu yêu cầu đề tài với phần đã triển khai |
| `machine_learning/README.md` | Cấu trúc và cách chạy pipeline |
| `machine_learning/KET_QUA_ML.md` | Kết quả và cách diễn giải |
| `machine_learning/GIAI_THICH_ML_CHO_NGUOI_MOI.md` | Giải thích ML từ đầu |
| `machine_learning/HUONG_DAN_CHAY_ML_TREN_UBUNTU.md` | Các bước chạy và ảnh cần chụp |
| `nguyentactrinhbay/docs/kich-ban-chot-nhom05.md` | Ba kịch bản thực nghiệm |

## Câu chốt khi thuyết trình

> Nhóm em đã xây dựng một proof-of-concept Machine Learning kết hợp 17 đặc
> trưng tĩnh được đọc trực tiếp từ file và 14 đặc trưng động thu từ sandbox.
> Hai nhóm được ghép theo mã mẫu để huấn luyện Random Forest. Trên dataset mô
> phỏng 800 mẫu, mô hình kết hợp đạt Accuracy 98,5% và Macro F1 xấp xỉ 98,5%,
> cao hơn khi chỉ dùng riêng đặc trưng tĩnh hoặc động. Bộ trích xuất cũng đã
> được kiểm thử đọc cấu trúc một file PE lành tính mà không thực thi. Kết quả
> chứng minh pipeline kỹ thuật, chưa phải benchmark phát hiện malware ngoài
> thực tế.
