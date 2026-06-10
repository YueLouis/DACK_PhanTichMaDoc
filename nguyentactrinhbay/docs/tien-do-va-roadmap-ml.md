# Tiến độ và phạm vi Machine Learning

## Trạng thái ngày 10/06/2026

Phần Machine Learning không còn ở trạng thái “chưa làm”. Pipeline cốt lõi của
chủ đề 23 đã được triển khai và chạy thành công trên Ubuntu 20.04.

```text
Static extraction:     XONG
Dynamic collection:    XONG
Feature merge:         XONG
Dataset PoC:           XONG
Random Forest:         XONG
Đánh giá ba cấu hình:  XONG
Dự đoán ba kịch bản:   XONG
Kiểm thử file PE:      XONG
Web UI:                KHÔNG BẮT BUỘC, CHƯA LÀM
Benchmark malware thật: CHƯA LÀM
```

## Luồng đã hoàn thành

```text
File đầu vào
  -> 17 static features

Windows sandbox + Ubuntu INetSim
  -> 14 dynamic features

Ghép theo sample_id
  -> 31 features

Random Forest
  -> train/test
  -> Accuracy, Precision, Recall, F1
  -> confusion matrix
  -> feature importance
  -> dự đoán mẫu
```

## Thành phần lab

```text
Ubuntu 20.04: 192.168.5.10
Windows 10:   192.168.5.20
VMnet5:       192.168.5.0/24 Host-only
```

Không cần thêm máy ảo. Ubuntu xử lý INetSim và ML; Windows làm sandbox.

## Static Analysis đã làm

`trich_xuat_dac_trung_tinh.py` đọc file mà không chạy file:

- Kích thước, entropy, printable ratio.
- Số dòng, string và URL.
- Token extension, network, Registry, file operation và impact.
- Với PE: sections, DLL imports, function imports, executable sections và
  Security Directory.

Ba file kịch bản là `.ps1` nên PE fields bằng 0. Chức năng PE đã được kiểm thử
riêng với Notepad lành tính:

```text
7 sections
50 DLL imports
315 imported functions
1 executable section
```

## Dynamic Analysis đã làm

Ba kịch bản:

1. Email Dropper: file drop, persistence, DNS/HTTP và fake exfil.
2. USB Worm: autorun artifact, lateral copy, Registry và beacon.
3. Ransomware/Wiper: tạo, overwrite, rename 90 file và ransom note.

Dynamic features được tổng hợp thành `du_lieu_dong_quan_sat.csv`.

## Ghép feature đã làm

`tao_bang_quan_sat.py` kiểm tra và ghép one-to-one:

```text
du_lieu_tinh_quan_sat.csv
        +
du_lieu_dong_quan_sat.csv
        =
du_lieu_quan_sat.csv
```

Khóa ghép là `sample_id` và `scenario_family`.

## Kết quả ML mới nhất

```text
Dataset: 800 mẫu mô phỏng
Train/Test: 600/200
Model: RandomForestClassifier
Seed: 42
```

| Cấu hình | Accuracy | Macro F1 |
| --- | ---: | ---: |
| Chỉ 17 static | 94,00% | 93,90% |
| Chỉ 14 dynamic | 97,50% | 97,52% |
| Kết hợp 31 feature | 98,50% | 98,50% |

Ba mẫu lab:

```text
OBS_EMAIL_001  -> email_dropper    -> 98,38%
OBS_USB_001    -> usb_worm         -> 98,85%
OBS_RANSOM_001 -> ransomware_wiper -> 100,00%
```

## Việc còn lại của đồ án

Phần kỹ thuật cốt lõi đã xong. Việc còn lại chủ yếu là hoàn thiện hồ sơ:

- Chọn ảnh minh họa rõ nhất cho Word và PowerPoint.
- Thống nhất cách gọi 17 static, 14 dynamic và 31 combined features.
- Nói rõ dataset là mô phỏng.
- Không dùng kết quả 98,5% để tuyên bố hiệu năng ngoài thực tế.
- Phân công ba thành viên thuyết trình từng phần.

## Hướng phát triển nếu thầy hỏi

- Dataset PE thật từ nguồn nghiên cứu hợp lệ.
- Sysmon, Procmon và PCAP tự động.
- Kiểm tra chữ ký Authenticode đầy đủ.
- Chia train/test theo malware family hoặc thời gian.
- So sánh Random Forest với XGBoost, SVM hoặc LightGBM.
- Giao diện web để upload file sau khi pipeline lõi ổn định.

## Câu trả lời ngắn

> Nhóm đã hoàn thành pipeline proof-of-concept kết hợp static và dynamic:
> static được đọc trực tiếp từ file mà không thực thi; dynamic được thu từ
> sandbox; hai nhóm được ghép thành 31 feature rồi đưa vào Random Forest. Bộ
> trích xuất đã hỗ trợ và kiểm thử PE, nhưng dataset huấn luyện vẫn là dữ liệu
> mô phỏng nên nhóm không tuyên bố hiệu năng trên malware thực tế.
