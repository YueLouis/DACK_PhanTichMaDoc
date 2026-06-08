# Đồ án cuối kỳ - Phân tích mã độc

## Chủ đề 23: Hệ thống học máy kết hợp đặc trưng tĩnh và đặc trưng động

Nhóm 05 xây dựng lab phân tích mã độc theo hướng kết hợp:

- **Đặc trưng tĩnh/ngữ cảnh**: phần mở rộng kép, tên file đáng ngờ, `autorun.inf`, shortcut, script marker và binary marker.
- **Đặc trưng động**: DNS/HTTP, tiến trình, file, registry, persistence, số lượng file bị tác động, timeline hành vi.

Điểm chốt của bản hiện tại: nhóm chỉ giữ **3 kịch bản chính**, nhưng nâng thành các case có tác động rõ ràng hơn. Các kịch bản này **không phá VM thật**, nhưng tạo đủ artifact để phân tích như incident thật.

## Lab nhóm 05

```text
Máy host
  |
  | VMnet5 - host-only - 192.168.5.0/24
  |
  +-- Ubuntu 20.04 - 192.168.5.10
  |     INetSim: DNS/HTTP/HTTPS/FTP/SMTP
  |
  +-- Windows 10 x64 - 192.168.5.20
        Sandbox chạy kịch bản
```

Trước khi chạy kịch bản:

- Windows phải tắt NAT/VMnet8 nếu đang trình diễn malware thật hoặc mô phỏng hành vi malware.
- Ubuntu INetSim phải chạy trên `192.168.5.10`.
- Windows DNS trỏ về `192.168.5.10`.
- Đã có snapshot sạch cho cả Ubuntu và Windows.

## Ba kịch bản nặng đô đã chốt

| STT | Kịch bản | Mức độ | Hành vi chính |
| --- | --- | --- | --- |
| 1 | Email dropper nhiều giai đoạn | Cao | File `.pdf.exe`, dropped artifacts, fake exfil, C2 DNS/HTTP, HKCU Run persistence marker |
| 2 | USB worm/lateral copy | Cao | `autorun.inf`, file lừa đảo, copy sang network share giả lập, beacon INetSim, registry scan result |
| 3 | Ransomware/wiper impact | Rất cao | Tạo 90 file giả lập, ghi hash trước/sau, overwrite + rename `.locked.demo`, ransom note, marker xóa backup |

Script tương ứng:

```powershell
.\04_email_attachment_scenario.ps1
.\05_usb_suspicious_file_scenario.ps1
.\06_ransomware_like_early_detection.ps1
```

Script dọn dẹp:

```powershell
.\99_cleanup_safe_tests.ps1
```

## Vì sao nhìn “nặng đô” hơn?

Các script mới không chỉ in log đơn giản. Mỗi kịch bản tạo:

- File artifact trong `%TEMP%`.
- Timeline CSV mô tả chuỗi hành vi.
- Feature CSV để đưa vào mô hình ML.
- Registry mô phỏng dưới `HKCU:\Software\ANMA_Group05`.
- Log mạng về INetSim nếu Windows trỏ DNS đúng.
- IOC rõ ràng: domain, URL, file name, registry path, extension, note file.

Với ransomware/wiper impact, script tạo và tác động lên **90 file giả lập** trong thư mục tạm. Đây là phần “impact” đủ mạnh để trình bày, nhưng vẫn an toàn vì không đụng dữ liệu thật.

## Output chính cần chụp hình

| Kịch bản | Thư mục output |
| --- | --- |
| Email dropper | `%TEMP%\ANMA_Group05_EmailAttachment` |
| USB worm | `%TEMP%\ANMA_Group05_USB_Sim` |
| Ransomware/wiper | `%TEMP%\ANMA_Group05_RansomwareLike` |

Trong mỗi thư mục cần chụp:

- File `features_*.csv`.
- File `timeline_*.csv`.
- Artifact được tạo ra.
- PowerShell báo kịch bản chạy xong.

Trên Ubuntu cần chụp:

```bash
sudo grep -Ei "group05|invoice|usb-sync|api-checkin|cdn-invoice" /var/log/inetsim/service.log | tail -n 80
```

## Đặc trưng đưa vào ML

| Nhóm | Đặc trưng |
| --- | --- |
| Tĩnh/ngữ cảnh | `double_extension`, `suspicious_name_count`, `autorun_present`, `lnk_artifact_count`, `script_marker_count`, `binary_marker_count` |
| Mạng | `dns_query_count`, `http_request_count`, `fake_exfil_bytes` |
| Host behavior | `process_create_count`, `dropped_file_count`, `registry_write_count`, `persistence_artifact_count`, `network_share_copy_count` |
| Impact | `file_create_count`, `file_overwrite_count`, `file_rename_count`, `note_file_created`, `destructive_command_marker_count`, `impacted_directory_count` |
| Nhãn | `benign`, `email_dropper`, `usb_worm`, `ransomware_wiper` |

## Machine Learning đã hoàn thành

Nhóm dùng Random Forest để so sánh ba cấu hình trên dataset proof-of-concept gồm 800 mẫu mô phỏng có biến thiên:

| Cấu hình | Accuracy | Macro F1 |
| --- | ---: | ---: |
| Chỉ đặc trưng tĩnh/ngữ cảnh | 81,50% | 81,44% |
| Chỉ đặc trưng động | 97,50% | 97,53% |
| Kết hợp tĩnh và động | **99,50%** | **99,50%** |

Mô hình kết hợp dự đoán đúng ba mẫu quan sát từ lab:

| Mẫu | Dự đoán | Xác suất lớp được chọn |
| --- | --- | ---: |
| Email attachment | `email_dropper` | 96,90% |
| USB suspicious file | `usb_worm` | 98,92% |
| Ransomware impact | `ransomware_wiper` | 100,00% |

Chạy trên Ubuntu:

```bash
cd ~/anma-ml/machine_learning
./chay_toan_bo.sh
```

Kết quả, biểu đồ và phần giải thích nằm trong `machine_learning/`.

> Lưu ý: các chỉ số trên đánh giá pipeline proof-of-concept trên dataset mô phỏng, không phải độ chính xác trên malware ngoài thực tế.

## Tài liệu quan trọng

| Tài liệu | Mục đích |
| --- | --- |
| `nguyentactrinhbay/docs/giai-thich-de-tai.md` | Giải thích khái niệm và trả lời vấn đáp |
| `nguyentactrinhbay/docs/kich-ban-chot-nhom05.md` | Bản chốt 3 kịch bản nặng đô |
| `nguyentactrinhbay/docs/huong-dan-xem-ket-qua.md` | Xem output trên Windows/Ubuntu |
| `nguyentactrinhbay/docs/network-plan-group05.md` | Kế hoạch mạng nhóm 05 |
| `samples/safe-test/README.md` | Hướng dẫn chạy 3 script |
| `machine_learning/README.md` | Hướng dẫn chạy phần Machine Learning |
| `machine_learning/KET_QUA_ML.md` | Kết quả, biểu đồ và kết luận ML |
| `machine_learning/GIAI_THICH_ML_CHO_NGUOI_MOI.md` | Giải thích ML từ đầu bằng số liệu nhóm 05 |

## Câu nói khi thuyết trình

> Nhóm em xây dựng impact simulation có kiểm soát cho ba hướng tấn công: email dropper, USB worm và ransomware/wiper. Kết quả được chuyển thành đặc trưng tĩnh/ngữ cảnh và đặc trưng động. Nhóm dùng Random Forest để so sánh ba cấu hình đầu vào; mô hình kết hợp đạt Macro F1 99,50% trên dataset mô phỏng và dự đoán đúng cả ba mẫu quan sát từ lab. Kết quả chứng minh pipeline kỹ thuật, còn giới hạn là chưa đánh giá trên tập malware thực tế độc lập.
