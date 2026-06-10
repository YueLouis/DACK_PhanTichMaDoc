# Hướng dẫn chạy Machine Learning trên Ubuntu

## 1. Có cần cài thêm gì không?

Trạng thái Ubuntu hiện tại đã đủ:

- Python 3 và virtual environment.
- `numpy`, `pandas`, `scikit-learn`, `matplotlib`, `joblib`.
- `pefile` để đọc PE.
- INetSim cho phần phân tích động mạng.

Windows 10 cũng đã đủ để chạy ba kịch bản. Không cần cài thêm VM hoặc web
server.

## 2. Pipeline sẽ làm gì?

```text
Ba file kịch bản
  -> đọc static, không chạy file
  -> du_lieu_tinh_quan_sat.csv

Kết quả Windows + INetSim
  -> du_lieu_dong_quan_sat.csv

Hai bảng
  -> ghép theo sample_id
  -> du_lieu_quan_sat.csv

Dataset 800 mẫu mô phỏng
  -> train/test Random Forest
  -> metric + hình + model

Ba mẫu quan sát
  -> nhãn dự đoán + xác suất
```

## 3. Chạy toàn bộ

Mở Terminal trên Ubuntu:

```bash
cd ~/anma-ml/machine_learning
source ~/anma-ml/.venv/bin/activate
./chay_toan_bo.sh
```

Không cần chạy lại `pip install` vì thư viện đã được cài.

Script thực hiện theo thứ tự:

1. `trich_xuat_dac_trung_tinh.py`
2. `tao_bang_quan_sat.py`
3. `tao_du_lieu.py`
4. `huan_luyen_danh_gia.py`
5. `du_doan_mau.py`

## 4. Kết quả đúng cần thấy

### Dataset

```text
Tổng số mẫu: 800
benign              200
email_dropper       200
ransomware_wiper    200
usb_worm            200
```

### So sánh mô hình

| Cấu hình | Số feature | Accuracy | Macro F1 |
| --- | ---: | ---: | ---: |
| Chỉ tĩnh | 17 | 94,00% | 93,90% |
| Chỉ động | 14 | 97,50% | 97,52% |
| Kết hợp | 31 | 98,50% | 98,50% |

### Ba mẫu lab

| Mẫu | Dự đoán | Xác suất lớp chọn |
| --- | --- | ---: |
| `OBS_EMAIL_001` | `email_dropper` | 98,38% |
| `OBS_USB_001` | `usb_worm` | 98,85% |
| `OBS_RANSOM_001` | `ransomware_wiper` | 100,00% |

## 5. Xem file kết quả

```bash
cat results/so_sanh_mo_hinh.csv
cat results/du_doan_3_kich_ban.csv
```

Mở hình:

```bash
xdg-open results/so_sanh_mo_hinh.png
xdg-open results/ma_tran_nham_lan_ket_hop.png
xdg-open results/do_quan_trong_dac_trung.png
```

## 6. Xem static thật của ba file

```bash
cat du_lieu_tinh_quan_sat.csv
```

Ba file là PowerShell nên:

```text
is_pe = 0
pe_section_count = 0
pe_import_dll_count = 0
```

Đây là kết quả đúng vì `.ps1` không phải Portable Executable.

## 7. Kiểm thử một file PE lành tính

Đặt một file PE lành tính trong thư mục lab, sau đó:

```bash
python trich_xuat_dac_trung_tinh.py \
  --file ../samples/benign/notepad.exe \
  --sample-id PE_BENIGN_DEMO \
  --label benign \
  --output results/static_pe_benign_demo.csv
```

Kiểm thử đã thực hiện thu được:

```text
is_pe                       = 1
pe_section_count            = 7
pe_import_dll_count         = 50
pe_import_function_count    = 315
pe_executable_section_count = 1
pe_has_digital_signature    = 0
```

Lệnh chỉ đọc và parse file. Không chạy `notepad.exe`.

Trường chữ ký bằng 0 chỉ phản ánh Security Directory của file thử nghiệm,
không kết luận file độc hại.

## 8. Dự đoán một file mới

Hệ thống cần hai đầu vào:

1. File để lấy static.
2. Một dòng CSV gồm 14 dynamic feature thu từ sandbox.

Ví dụ:

```bash
python du_doan_mau_moi.py \
  --file ../samples/safe-test/04_email_attachment_scenario.ps1 \
  --dynamic-csv examples/dynamic_email_example.csv
```

Kết quả gồm SHA-256, lớp dự đoán và xác suất của từng lớp.

## 9. Các file nên chụp cho Word

1. Terminal sau khi chạy `./chay_toan_bo.sh`.
2. `du_lieu_tinh_quan_sat.csv`.
3. `du_lieu_dong_quan_sat.csv`.
4. `du_lieu_quan_sat.csv` để chứng minh đã ghép.
5. `results/so_sanh_mo_hinh.png`.
6. `results/ma_tran_nham_lan_ket_hop.png`.
7. `results/do_quan_trong_dac_trung.png`.
8. `results/du_doan_3_kich_ban.csv`.
9. `results/static_pe_benign_demo.csv`.

Chú thích ảnh:

> Hình X. Kết quả so sánh Random Forest khi dùng feature tĩnh, feature động và
> feature kết hợp.

> Hình Y. Kết quả trích xuất cấu trúc PE từ file lành tính mà không thực thi.

> Hình Z. Dự đoán ba mẫu quan sát sau khi ghép static và dynamic features.

## 10. Đoạn đưa vào Word

> Nhóm xây dựng pipeline trích xuất 17 đặc trưng tĩnh trực tiếp từ file mà
> không thực thi, đồng thời sử dụng 14 đặc trưng động thu từ Windows sandbox và
> Ubuntu INetSim. Hai nhóm được ghép theo sample ID thành 31 đặc trưng. Do ba
> mẫu quan sát không đủ để huấn luyện, nhóm sử dụng dataset proof-of-concept
> gồm 800 mẫu mô phỏng cân bằng và chia 75% train, 25% test. Random Forest được
> huấn luyện trên ba cấu hình: chỉ tĩnh, chỉ động và kết hợp. Cấu hình kết hợp
> đạt Accuracy 98,5% và Macro F1 xấp xỉ 98,5%, cao hơn hai cấu hình riêng.
> Mô hình phân loại đúng cả ba mẫu quan sát từ lab. Bộ trích xuất cũng đã đọc
> thành công sections và imports của một file PE lành tính mà không thực thi.
> Các kết quả chứng minh pipeline kỹ thuật, không đại diện cho hiệu năng trên
> malware ngoài thực tế.

## 11. Sau khi chụp ảnh

Thoát virtual environment:

```bash
deactivate
```

Không cần sửa DNS nếu `/etc/resolv.conf` đang có:

```text
nameserver 127.0.0.53
```

Không cần chạy lại ba kịch bản Windows. Hai VM có thể được snapshot sau khi xác
nhận đầy đủ kết quả.
