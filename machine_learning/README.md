# Machine Learning - Nhóm 05

## Mục tiêu

Thư mục này triển khai phần lõi của chủ đề 23:

```text
Static features + Dynamic features -> Random Forest -> Nhãn dự đoán
```

Ba cấu hình được huấn luyện trên cùng cách chia dữ liệu:

1. Chỉ 17 đặc trưng tĩnh.
2. Chỉ 14 đặc trưng động.
3. Kết hợp 31 đặc trưng tĩnh và động.

Đầu ra gồm bốn lớp: `benign`, `email_dropper`, `usb_worm` và
`ransomware_wiper`.

## Chuỗi dữ liệu đã triển khai

```text
danh_sach_mau_tinh.csv
        |
        v
trich_xuat_dac_trung_tinh.py
        |
        v
du_lieu_tinh_quan_sat.csv
        |
        +----- du_lieu_dong_quan_sat.csv
                         |
                         v
                tao_bang_quan_sat.py
                         |
                         v
                du_lieu_quan_sat.csv
                         |
                         v
              huan_luyen_danh_gia.py
                         |
                         v
               models/ + results/
```

## Nguồn dữ liệu

### Ba mẫu quan sát

- Static: được đọc trực tiếp từ ba script PowerShell bằng
  `trich_xuat_dac_trung_tinh.py`; file không được thực thi trong bước này.
- Dynamic: được tổng hợp từ artifact Windows và log INetSim đã quan sát trong
  ba kịch bản.
- Hai bảng được ghép one-to-one theo `sample_id` và `scenario_family`.

Ba mẫu `OBS_*` dùng để minh họa dự đoán sau huấn luyện, không nằm trong 200 mẫu
kiểm thử.

### Dataset huấn luyện

`tao_du_lieu.py` sinh 800 mẫu mô phỏng có biến thiên, cân bằng 200 mẫu cho mỗi
lớp. Seed `42` giúp tái tạo kết quả. Dataset này chứng minh pipeline kỹ thuật,
không phải benchmark malware thực tế.

## 17 đặc trưng tĩnh

| Nhóm | Đặc trưng |
| --- | --- |
| Tổng quát | `file_size_bytes`, `byte_entropy`, `printable_ratio`, `line_count`, `string_count`, `url_count` |
| Token nội dung | `suspicious_extension_token_count`, `network_token_count`, `registry_token_count`, `file_operation_token_count`, `impact_token_count` |
| PE | `is_pe`, `pe_section_count`, `pe_import_dll_count`, `pe_import_function_count`, `pe_executable_section_count`, `pe_has_digital_signature` |

SHA-256 và tên file là metadata, không phải feature huấn luyện.

Ba mẫu quan sát là `.ps1`, vì vậy các cột PE của chúng bằng `0`. Bộ trích xuất
vẫn hỗ trợ PE và đã được kiểm thử riêng bằng một file Notepad lành tính.

`pe_has_digital_signature` chỉ kiểm tra sự hiện diện của Security Directory,
không xác minh chữ ký có hợp lệ hay đáng tin hay không.

## 14 đặc trưng động

```text
dropped_file_count
dns_query_count
http_request_count
process_create_count
registry_write_count
persistence_artifact_count
network_share_copy_count
file_create_count
file_overwrite_count
file_rename_count
note_file_created
destructive_command_marker_count
impacted_directory_count
fake_exfil_bytes
```

## Cài đặt và chạy

Trên Ubuntu đã cài sẵn môi trường. Khi thiết lập lại từ đầu:

```bash
cd ~/anma-ml
python3 -m venv .venv
source .venv/bin/activate
pip install -r machine_learning/requirements.txt
```

Chạy toàn bộ:

```bash
cd ~/anma-ml/machine_learning
source ~/anma-ml/.venv/bin/activate
./chay_toan_bo.sh
```

## Phân tích tĩnh một file riêng

Ví dụ với một file PE lành tính được đặt trong lab:

```bash
python trich_xuat_dac_trung_tinh.py \
  --file ../samples/benign/notepad.exe \
  --sample-id PE_BENIGN_DEMO \
  --label benign \
  --output results/static_pe_benign_demo.csv
```

Lệnh trên chỉ đọc file, không thực thi file.

## Dự đoán một mẫu mới

Mẫu mới cần một file đầu vào và đúng một dòng đặc trưng động đã thu từ sandbox:

```bash
python du_doan_mau_moi.py \
  --file ../samples/safe-test/04_email_attachment_scenario.ps1 \
  --dynamic-csv examples/dynamic_email_example.csv
```

Đây là điểm nối đầy đủ:

```text
file mới -> static extractor
log sandbox -> dynamic CSV
hai nguồn -> mô hình kết hợp -> dự đoán
```

## Kết quả chính

| Cấu hình | Feature | Accuracy | Macro F1 |
| --- | ---: | ---: | ---: |
| Chỉ tĩnh | 17 | 94,00% | 93,90% |
| Chỉ động | 14 | 97,50% | 97,52% |
| Kết hợp | 31 | 98,50% | 98,50% |

Kết quả chi tiết:

```text
results/so_sanh_mo_hinh.csv
results/so_sanh_mo_hinh.png
results/ma_tran_nham_lan_ket_hop.png
results/do_quan_trong_dac_trung.csv
results/do_quan_trong_dac_trung.png
results/du_doan_3_kich_ban.csv
results/static_pe_benign_demo.csv
results/tong_ket_ml.txt
```

Các model được sinh khi chạy pipeline:

```text
models/random_forest_chi_dac_trung_tinh.joblib
models/random_forest_chi_dac_trung_dong.joblib
models/random_forest_ket_hop_tinh_dong.joblib
```

## Phạm vi phát biểu đúng

**Đã làm:** pipeline static, dynamic, ghép feature, train/test, đánh giá, dự
đoán và đọc PE tĩnh.

**Chưa làm:** benchmark malware thật, kiểm chứng chữ ký số, tự động hóa toàn bộ
telemetry động, giao diện web và đánh giá triển khai thực tế.
