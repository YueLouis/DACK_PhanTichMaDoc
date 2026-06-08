# Phần Machine Learning - Nhóm 05

## Mục tiêu

Phần này hoàn thiện chủ đề 23 bằng cách biến kết quả của ba kịch bản thành dữ liệu dạng bảng và huấn luyện mô hình `RandomForestClassifier`.

Hệ thống so sánh ba cấu hình:

1. Chỉ đặc trưng tĩnh/ngữ cảnh.
2. Chỉ đặc trưng động.
3. Kết hợp đặc trưng tĩnh và động.

Mô hình cuối cùng phân loại bốn lớp:

- `benign`
- `email_dropper`
- `usb_worm`
- `ransomware_wiper`

## Nguồn dữ liệu

`du_lieu_quan_sat.csv` chứa đúng ba mẫu quan sát từ lab:

| Mẫu | Nguồn |
| --- | --- |
| `OBS_EMAIL_001` | `features_email_dropper.csv` và log INetSim |
| `OBS_USB_001` | `features_usb_worm.csv` và log INetSim |
| `OBS_RANSOM_001` | `features_ransomware_wiper.csv` |

Ba mẫu này chỉ dùng để minh họa dự đoán, không dùng làm tập kiểm thử.

`tao_du_lieu.py` sinh 800 mẫu có biến thiên từ bốn hồ sơ hành vi. Đây là **dataset mô phỏng phục vụ proof-of-concept**, không phải bộ benchmark malware thực tế. Seed mặc định là `42` để nhóm có thể tái tạo cùng kết quả.

## Nhóm đặc trưng

Đặc trưng tĩnh/ngữ cảnh:

- `double_extension`
- `suspicious_name_count`
- `autorun_present`
- `lnk_artifact_count`
- `script_marker_count`
- `binary_marker_count`

Đặc trưng động:

- DNS, HTTP và tiến trình.
- File được thả, tạo, ghi đè và đổi tên.
- Registry và persistence.
- Sao chép sang network share.
- Ransom note, marker phá backup và số thư mục bị tác động.
- Số byte dữ liệu giả lập được staging.

## Chạy trên Ubuntu

```bash
cd ~/anma-ml/machine_learning
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

python tao_du_lieu.py
python huan_luyen_danh_gia.py
python du_doan_mau.py
```

Hoặc chạy toàn bộ:

```bash
chmod +x chay_toan_bo.sh
./chay_toan_bo.sh
```

Kết quả nằm trong:

```text
results/so_sanh_mo_hinh.csv
results/so_sanh_mo_hinh.png
results/ma_tran_nham_lan_ket_hop.png
results/do_quan_trong_dac_trung.csv
results/do_quan_trong_dac_trung.png
results/du_doan_3_kich_ban.csv
results/tong_ket_ml.txt
models/random_forest_ket_hop.joblib
```

## Cách trình bày

> Nhóm huấn luyện cùng một thuật toán Random Forest trên ba nhóm đầu vào để kiểm chứng vai trò của việc kết hợp đặc trưng. Đặc trưng tĩnh mô tả dấu hiệu của tệp và ngữ cảnh phát tán; đặc trưng động mô tả hành vi mạng, tiến trình, Registry và tác động hệ thống tệp. Mô hình kết hợp tận dụng cả hai nguồn thông tin và được dùng để dự đoán ba mẫu quan sát từ lab.

## Giới hạn bắt buộc phải nói

> Dataset huấn luyện của nhóm là dữ liệu mô phỏng có biến thiên, phù hợp để chứng minh pipeline kỹ thuật nhưng chưa đủ để khẳng định hiệu năng ngoài thực tế. Muốn đánh giá sản phẩm triển khai thật cần bổ sung mẫu PE lành tính/mã độc từ nguồn hợp lệ, chia tập theo họ malware và kiểm thử trên dữ liệu chưa từng xuất hiện.

Đọc thêm:

- `HUONG_DAN_CHAY_ML_TREN_UBUNTU.md`: quy trình chạy, kết quả cần thấy, ảnh cần
  chụp và nội dung có thể đưa vào Word.
- `GIAI_THICH_ML_CHO_NGUOI_MOI.md`: giải thích các khái niệm Machine Learning
  từ đầu.
- `KET_QUA_ML.md`: bảng kết quả và phần diễn giải ngắn gọn.
