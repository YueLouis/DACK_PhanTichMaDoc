# Hướng dẫn thực hiện phần Machine Learning trên Ubuntu

Tài liệu này trình bày phần Machine Learning của nhóm 05 theo thứ tự có thể đưa
vào báo cáo Word. Các bước được giải thích từ đầu, không yêu cầu người đọc đã
nắm vững môn Machine Learning.

## 1. Nhóm đã xây dựng phần gì?

Ba kịch bản trên Windows tạo ra các dấu vết hành vi:

1. Email Dropper tạo tệp, ghi Registry và kết nối DNS/HTTP.
2. USB Worm tạo tệp đáng ngờ, autorun, shortcut và sao chép sang network share.
3. Ransomware/Wiper tạo, ghi đè và đổi tên hàng loạt tệp mô phỏng.

Những dấu vết này được chuyển thành các con số. Mỗi hàng số liệu mô tả một mẫu
và được đưa vào mô hình `Random Forest` để phân loại:

```text
benign
email_dropper
usb_worm
ransomware_wiper
```

Luồng xử lý:

```text
Kết quả ba kịch bản
        |
        v
Chuyển dấu vết thành đặc trưng số
        |
        v
Tạo dataset huấn luyện có biến thiên
        |
        v
Chia dữ liệu train/test
        |
        v
Huấn luyện Random Forest
        |
        v
Đánh giá ba cấu hình đặc trưng
        |
        v
Dự đoán ba mẫu quan sát từ lab
```

## 2. Ba khái niệm phải hiểu trước

### 2.1. Mẫu dữ liệu

Một mẫu là một trường hợp cần phân loại. Trong file CSV, mỗi dòng là một mẫu.

Ví dụ:

```text
OBS_EMAIL_001
```

Đây là mẫu quan sát được từ kịch bản Email Dropper.

### 2.2. Đặc trưng

Đặc trưng là các con số mô tả mẫu. Ví dụ:

```text
double_extension = 1
dropped_file_count = 4
dns_query_count = 3
registry_write_count = 4
fake_exfil_bytes = 196
```

Mô hình không xem ảnh PowerShell, không đọc câu giải thích và không tự xem log
INetSim. Mô hình chỉ nhận bảng số liệu này.

### 2.3. Nhãn

Nhãn là đáp án đúng của mẫu:

```text
scenario_family = email_dropper
```

Vì dữ liệu huấn luyện đã có nhãn nên đây là bài toán học có giám sát
`supervised learning`.

## 3. Dữ liệu của nhóm đến từ đâu?

### 3.1. Ba mẫu quan sát thật từ lab

File `du_lieu_quan_sat.csv` chứa ba dòng:

| Mã mẫu | Nhãn thực tế | Nguồn |
| --- | --- | --- |
| `OBS_EMAIL_001` | `email_dropper` | Kịch bản 1 và log INetSim |
| `OBS_USB_001` | `usb_worm` | Kịch bản 2 và log INetSim |
| `OBS_RANSOM_001` | `ransomware_wiper` | Kịch bản 3 trên Windows |

Ba dòng này dùng để minh họa dự đoán sau khi mô hình đã học xong. Chúng không
được dùng làm tập kiểm thử.

### 3.2. Dataset huấn luyện 800 mẫu

Chỉ có ba dòng thì không đủ để huấn luyện mô hình. Vì vậy,
`tao_du_lieu.py` tạo các biến thể có kiểm soát dựa trên hồ sơ hành vi của bốn
lớp:

| Lớp | Số mẫu |
| --- | ---: |
| `benign` | 200 |
| `email_dropper` | 200 |
| `usb_worm` | 200 |
| `ransomware_wiper` | 200 |
| **Tổng** | **800** |

Đây là dữ liệu mô phỏng phục vụ proof-of-concept, không phải tập malware thật
thu thập ngoài thực tế.

## 4. Nhóm dùng những đặc trưng nào?

### 4.1. Sáu đặc trưng tĩnh/ngữ cảnh

- Có phần mở rộng kép hay không.
- Số tên tệp đáng ngờ.
- Có `autorun.inf` hay không.
- Số shortcut đáng ngờ.
- Số marker script.
- Số marker thực thi.

Các đặc trưng này có thể quan sát từ tên tệp và artifact mà chưa cần xem toàn bộ
hành vi chạy.

Lưu ý: bản proof-of-concept hiện chưa trích xuất đầy đủ PE Header, entropy,
section, import API và DLL từ file PE thật. Vì vậy báo cáo phải gọi chính xác là
`đặc trưng tĩnh/ngữ cảnh`.

### 4.2. Mười bốn đặc trưng động

- Số tệp được thả.
- Số truy vấn DNS.
- Số yêu cầu HTTP.
- Số tiến trình được tạo.
- Số lần ghi Registry.
- Số dấu vết persistence.
- Số lần sao chép qua network share.
- Số tệp được tạo.
- Số tệp bị ghi đè.
- Số tệp bị đổi tên.
- Có tạo ransom note hay không.
- Số marker lệnh phá hoại.
- Số thư mục bị tác động.
- Số byte dữ liệu staging giả lập.

## 5. Cấu hình mô hình

Nhóm sử dụng `RandomForestClassifier` với:

```text
n_estimators = 400
min_samples_leaf = 2
class_weight = balanced
random_state = 42
```

Ý nghĩa đơn giản:

- `400 cây`: mô hình tạo 400 cây quyết định rồi cho các cây biểu quyết.
- `min_samples_leaf = 2`: hạn chế cây ghi nhớ từng mẫu riêng lẻ.
- `balanced`: cân bằng sự quan tâm giữa các lớp.
- `random_state = 42`: chạy lại vẫn tái tạo được cùng kết quả.

Dataset được chia:

```text
600 mẫu train = dùng để mô hình học
200 mẫu test  = dùng để kiểm tra sau khi học
```

Mô hình không được học trước 200 mẫu test.

## 6. Cách chạy trên Ubuntu

### 6.1. Mở Terminal

Mở Ubuntu 20.04, đăng nhập và mở Terminal.

Thư mục dự án đã được đặt tại:

```bash
cd ~/anma-ml/machine_learning
```

### 6.2. Kích hoạt môi trường Python

Môi trường đã được cài sẵn nên không cần cài lại thư viện:

```bash
source ~/anma-ml/.venv/bin/activate
```

Sau khi kích hoạt, đầu dòng lệnh sẽ có `(.venv)`.

### 6.3. Chạy toàn bộ pipeline

```bash
cd ~/anma-ml/machine_learning
./chay_toan_bo.sh
```

Script lần lượt thực hiện:

```text
tao_du_lieu.py
        -> tạo dataset 800 mẫu

huan_luyen_danh_gia.py
        -> chia train/test
        -> huấn luyện ba cấu hình
        -> tính các chỉ số
        -> lưu biểu đồ và mô hình

du_doan_mau.py
        -> nạp mô hình đã lưu
        -> dự đoán ba mẫu quan sát từ lab
```

## 7. Kết quả cần xuất hiện

### 7.1. Kết quả tạo dataset

Terminal phải thông báo tổng cộng 800 mẫu, mỗi lớp 200 mẫu.

File được tạo:

```text
data/du_lieu_huan_luyen.csv
```

### 7.2. Kết quả đánh giá ba cấu hình

| Cấu hình | Accuracy | Macro F1 |
| --- | ---: | ---: |
| Chỉ đặc trưng tĩnh/ngữ cảnh | 81,50% | 81,44% |
| Chỉ đặc trưng động | 97,50% | 97,53% |
| Kết hợp tĩnh + động | 99,50% | 99,50% |

Ý nghĩa:

- Tĩnh/ngữ cảnh giúp nhận biết dấu hiệu ban đầu nhưng chưa đủ mạnh.
- Động phản ánh hành vi nên phân loại tốt hơn.
- Kết hợp hai nguồn đạt kết quả tốt nhất trên dataset mô phỏng.

Kết luận đúng:

> Trên dataset proof-of-concept của nhóm, kết hợp đặc trưng tĩnh/ngữ cảnh và
> đặc trưng động cho kết quả cao hơn khi chỉ dùng riêng từng nhóm.

Không được kết luận:

> Hệ thống phát hiện chính xác 99,5% mọi malware ngoài thực tế.

### 7.3. Ma trận nhầm lẫn

Mô hình kết hợp dự đoán đúng 199 trong 200 mẫu test:

| Nhãn thực tế | Số dự đoán đúng |
| --- | ---: |
| `benign` | 50/50 |
| `email_dropper` | 50/50 |
| `usb_worm` | 50/50 |
| `ransomware_wiper` | 49/50 |

Một mẫu ransomware giai đoạn sớm bị dự đoán thành benign. Đây là
`false negative`: có mã độc nhưng hệ thống bỏ sót. Trong an toàn thông tin, lỗi
này rất quan trọng vì mối đe dọa có thể được cho qua.

### 7.4. Dự đoán ba mẫu lab

| Mẫu | Dự đoán | Độ tin cậy nội bộ |
| --- | --- | ---: |
| `OBS_EMAIL_001` | `email_dropper` | 96,90% |
| `OBS_USB_001` | `usb_worm` | 98,92% |
| `OBS_RANSOM_001` | `ransomware_wiper` | 100% |

Độ tin cậy ở đây phản ánh tỷ lệ biểu quyết của các cây trong Random Forest.
Nó không phải xác suất tuyệt đối ngoài thực tế.

## 8. Các file kết quả và ý nghĩa

```text
results/so_sanh_mo_hinh.csv
```

Chứa Accuracy, Precision, Recall và F1 của ba cấu hình.

```text
results/so_sanh_mo_hinh.png
```

Biểu đồ so sánh ba cấu hình. Dùng để chứng minh cấu hình kết hợp đạt kết quả
tốt nhất trong thử nghiệm.

```text
results/ma_tran_nham_lan_ket_hop.png
```

Cho biết lớp nào được dự đoán đúng và lớp nào bị nhầm.

```text
results/do_quan_trong_dac_trung.csv
results/do_quan_trong_dac_trung.png
```

Cho biết các đặc trưng được Random Forest sử dụng nhiều trong quá trình phân
loại. Feature importance không chứng minh quan hệ nguyên nhân.

```text
results/du_doan_3_kich_ban.csv
```

Chứa kết quả dự đoán ba mẫu quan sát từ lab.

```text
models/random_forest_ket_hop.joblib
```

Là mô hình đã huấn luyện được lưu lại để dự đoán mà không cần train lại.

## 9. Các ảnh nên chụp cho Word

1. Terminal sau khi chạy `./chay_toan_bo.sh`.
2. Terminal hiển thị kết quả so sánh ba cấu hình.
3. File `data/du_lieu_huan_luyen.csv`.
4. Biểu đồ `results/so_sanh_mo_hinh.png`.
5. Ảnh `results/ma_tran_nham_lan_ket_hop.png`.
6. Ảnh `results/do_quan_trong_dac_trung.png`.
7. File `results/du_doan_3_kich_ban.csv`.
8. Terminal khi chạy `python du_doan_mau.py`.

Chú thích ảnh gợi ý:

> Hình X. Kết quả huấn luyện và đánh giá Random Forest trên ba nhóm đầu vào.

> Hình Y. Ma trận nhầm lẫn của mô hình kết hợp đặc trưng tĩnh và động.

> Hình Z. Kết quả dự đoán ba mẫu quan sát từ các kịch bản thực nghiệm.

## 10. Đoạn trình bày có thể đưa vào Word

> Sau khi hoàn thành ba kịch bản thực nghiệm, nhóm chuyển các dấu vết tĩnh/ngữ
> cảnh và động thành 20 đặc trưng số. Do ba mẫu quan sát không đủ để huấn luyện,
> nhóm xây dựng dataset mô phỏng gồm 800 biến thể cân bằng thuộc bốn lớp benign,
> email dropper, USB worm và ransomware/wiper. Dataset được chia theo tỷ lệ
> 75% để huấn luyện và 25% để kiểm thử bằng phương pháp stratified split.
> Nhóm sử dụng Random Forest và so sánh ba cấu hình đầu vào: chỉ tĩnh, chỉ động,
> và kết hợp tĩnh - động. Trên dataset proof-of-concept, mô hình kết hợp đạt
> Accuracy 99,5% và Macro F1 xấp xỉ 99,5%, cao hơn hai cấu hình còn lại. Mô hình
> sau đó phân loại đúng cả ba mẫu quan sát từ lab. Tuy nhiên, kết quả này chỉ
> chứng minh pipeline kỹ thuật trên dữ liệu mô phỏng và chưa đại diện cho khả
> năng phát hiện malware ngoài thực tế.

## 11. Câu trả lời ngắn khi thầy hỏi

### Machine Learning nằm ở đâu trong đề tài?

> ML nhận bảng đặc trưng tĩnh và động, học mối liên hệ giữa các đặc trưng với
> nhãn, sau đó dự đoán mẫu mới thuộc benign hay một loại malware.

### Tại sao không train bằng ba kịch bản?

> Ba mẫu là quá ít và mỗi lớp chỉ có một mẫu. Nhóm dùng chúng làm mẫu quan sát
> để demo dự đoán, còn phần huấn luyện dùng 800 biến thể mô phỏng cân bằng.

### Vì sao chọn Random Forest?

> Vì dữ liệu của nhóm là dữ liệu dạng bảng gồm biến đếm và biến nhị phân.
> Random Forest phù hợp với quan hệ phi tuyến, không bắt buộc chuẩn hóa và hỗ
> trợ feature importance để giải thích.

### Vì sao kết hợp tĩnh và động?

> Tĩnh có thể phát hiện dấu hiệu trước khi chạy nhưng có thể bị che giấu. Động
> quan sát được hành vi nhưng malware có thể né sandbox. Hai nguồn thông tin bổ
> sung cho nhau.

### Accuracy 99,5% có phải hệ thống rất mạnh không?

> Chưa thể kết luận như vậy. Đây là kết quả trên dataset mô phỏng
> proof-of-concept. Đánh giá thực tế cần mẫu PE hợp lệ, nhiều họ malware và tập
> kiểm thử độc lập.
