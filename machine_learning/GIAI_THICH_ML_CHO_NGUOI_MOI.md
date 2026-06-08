# Giải thích Machine Learning từ đầu bằng đồ án nhóm 05

## 1. Machine Learning trong đồ án này làm gì?

Machine Learning không trực tiếp chạy malware và cũng không thay thế quá trình phân tích. Nó nhận **bảng đặc trưng** đã được tạo từ phân tích tĩnh và động, sau đó dự đoán mẫu thuộc nhóm nào.

```text
Mẫu hoặc kịch bản
  -> phân tích tĩnh
  -> phân tích động
  -> một dòng số liệu
  -> mô hình
  -> lớp dự đoán + xác suất
```

Ví dụ kịch bản email được biểu diễn thành một dòng:

```text
double_extension       = 1
dropped_file_count     = 4
dns_query_count        = 3
http_request_count     = 3
registry_write_count   = 4
fake_exfil_bytes       = 196
nhãn                   = email_dropper
```

Mô hình không nhìn ảnh PowerShell hay đọc câu giải thích của nhóm. Nó chỉ nhìn các con số.

## 2. Mẫu, đặc trưng và nhãn

### Mẫu

Một mẫu là một đối tượng cần phân tích. Trong dataset, mỗi mẫu là một dòng.

Ví dụ:

- Một lần chạy email dropper.
- Một lần phát hiện USB worm.
- Một lần quan sát ransomware.
- Một chương trình lành tính.

### Đặc trưng

Đặc trưng là thuộc tính đo được của mẫu.

- Đặc trưng tĩnh: quan sát mà chưa cần chạy mẫu.
- Đặc trưng động: chỉ xuất hiện khi mẫu được thực thi hoặc mô phỏng.

### Nhãn

Nhãn là đáp án đúng dùng để dạy mô hình:

```text
benign
email_dropper
usb_worm
ransomware_wiper
```

Đây là bài toán **học có giám sát** vì dữ liệu huấn luyện đã có đáp án.

## 3. Train và test khác nhau thế nào?

Dataset có 800 mẫu:

- 600 mẫu dùng để huấn luyện.
- 200 mẫu dùng để kiểm thử.

Mô hình chỉ được học từ 600 mẫu. Sau đó nó phải dự đoán 200 mẫu chưa nhìn thấy.

Nếu đánh giá trên chính dữ liệu huấn luyện, mô hình có thể chỉ ghi nhớ dữ liệu. Kết quả như vậy không chứng minh khả năng khái quát.

Nhóm dùng `stratify` để tập train và test đều giữ tỷ lệ bốn lớp tương đương nhau.

## 4. Random Forest là gì?

### Decision Tree

Một cây quyết định đặt các câu hỏi dạng:

```text
file_rename_count > 20?
  Có  -> có thể là ransomware
  Không -> xét tiếp network_share_copy_count
```

Một cây riêng lẻ dễ học quá sát dữ liệu.

### Random Forest

Random Forest tạo nhiều cây quyết định. Mỗi cây học trên một phần dữ liệu và một phần đặc trưng khác nhau. Kết quả cuối là biểu quyết của cả khu rừng.

Ưu điểm đối với đồ án:

- Phù hợp dữ liệu dạng bảng.
- Học được quan hệ phi tuyến.
- Không bắt buộc chuẩn hóa đặc trưng.
- Có thể xem feature importance.
- Dễ demo và giải thích hơn nhiều mô hình sâu.

## 5. Accuracy, Precision, Recall và F1

### Accuracy

```text
Accuracy = số dự đoán đúng / tổng số mẫu
```

Mô hình kết hợp dự đoán đúng 199/200 mẫu:

```text
Accuracy = 199 / 200 = 99,5%
```

Accuracy dễ hiểu nhưng có thể gây hiểu nhầm nếu dữ liệu mất cân bằng.

### Precision

Precision trả lời:

> Trong các mẫu mà mô hình báo là một lớp, có bao nhiêu mẫu thật sự thuộc lớp đó?

Precision thấp nghĩa là có nhiều cảnh báo nhầm.

### Recall

Recall trả lời:

> Trong tất cả mẫu thật sự thuộc một lớp, mô hình bắt được bao nhiêu?

Đối với malware, Recall rất quan trọng. Recall thấp đồng nghĩa malware thật có thể bị bỏ sót.

Trong kết quả nhóm:

```text
ransomware_wiper recall = 49 / 50 = 98%
```

Một mẫu ransomware bị bỏ sót.

### F1-score

F1 là trung bình điều hòa giữa Precision và Recall. Nó chỉ cao khi cả hai cùng tốt.

```text
F1 = 2 * Precision * Recall / (Precision + Recall)
```

### Macro F1

Macro F1 tính F1 riêng cho từng lớp rồi lấy trung bình. Mỗi lớp có trọng số ngang nhau, không phụ thuộc lớp nào có nhiều mẫu hơn.

## 6. Ma trận nhầm lẫn

Ma trận nhầm lẫn có:

- Hàng: nhãn thực tế.
- Cột: nhãn mô hình dự đoán.

Các ô trên đường chéo là dự đoán đúng.

Kết quả mô hình kết hợp:

| Nhãn thực tế | Đúng | Sai |
| --- | ---: | ---: |
| Benign | 50 | 0 |
| Email dropper | 50 | 0 |
| USB worm | 50 | 0 |
| Ransomware/wiper | 49 | 1 |

Mẫu ransomware bị dự đoán thành benign là **false negative**. Trong an toàn thông tin, đây là lỗi đáng lo hơn false positive vì hệ thống đã bỏ qua một mối đe dọa.

## 7. Tại sao phải kết hợp tĩnh và động?

Kết quả nhóm:

| Đầu vào | Macro F1 |
| --- | ---: |
| Chỉ tĩnh | 81,44% |
| Chỉ động | 97,53% |
| Kết hợp | 99,50% |

Đặc trưng tĩnh phát hiện được:

- Phần mở rộng kép.
- Tên tệp đáng ngờ.
- `autorun.inf`.
- Shortcut và marker thực thi.

Nhưng một tệp có thể được đặt tên bình thường để né phân tích tĩnh.

Đặc trưng động phát hiện được:

- DNS và HTTP.
- Ghi Registry.
- Thả tệp và tạo tiến trình.
- Sao chép sang share.
- Ghi đè và đổi tên hàng loạt.

Nhưng malware có thể trì hoãn hành vi hoặc không chạy đúng trong sandbox.

Kết hợp hai nguồn giúp một nhóm đặc trưng bù cho điểm yếu của nhóm còn lại.

## 8. Feature importance có nghĩa gì?

Feature importance cho biết đặc trưng nào được Random Forest sử dụng nhiều để giảm sự lẫn lộn giữa các lớp.

Nó **không có nghĩa quan hệ nhân quả**. Ví dụ `fake_exfil_bytes` quan trọng không có nghĩa chỉ cần giá trị này là đủ kết luận mẫu độc hại.

Trong dataset nhóm, các đặc trưng nổi bật gồm:

- Số byte dữ liệu staging.
- Số lần sao chép qua network share.
- Số tệp bị ghi đè.
- Số tên tệp đáng ngờ.
- Số marker thực thi.

Danh sách có cả tĩnh và động, phù hợp với mục tiêu đề tài.

## 9. Xác suất dự đoán phải hiểu thế nào?

Ví dụ:

```text
OBS_USB_001 -> usb_worm: 98,92%
```

Nghĩa là trong tập hợp các cây của Random Forest, phần lớn cây bỏ phiếu cho lớp `usb_worm`.

Đây là độ tin cậy nội bộ của mô hình trên cách biểu diễn hiện tại, không phải xác suất tuyệt đối rằng ngoài đời mẫu đó chắc chắn 98,92% là malware.

## 10. Vì sao kết quả cao nhưng vẫn phải thận trọng?

Dataset huấn luyện là dữ liệu mô phỏng có quy luật rõ. Vì vậy các lớp dễ phân biệt hơn dữ liệu thật.

Kết quả `99,5%` chứng minh:

- Code chạy đúng.
- Có thể huấn luyện, kiểm thử và dự đoán.
- Kết hợp tĩnh và động có lợi trên dataset minh họa.

Kết quả không chứng minh:

- Bắt được 99,5% malware ngoài thực tế.
- Chống được kỹ thuật né sandbox.
- Tổng quát cho mọi họ malware.

Nói đúng giới hạn làm báo cáo đáng tin hơn, không làm đồ án yếu đi.

## 11. Các câu thầy có thể hỏi

### Vì sao chọn Random Forest?

Vì dữ liệu là bảng gồm nhiều đặc trưng đếm và nhị phân; Random Forest phù hợp với quan hệ phi tuyến, ít yêu cầu tiền xử lý và có feature importance để giải thích.

### Vì sao Recall quan trọng?

Vì Recall đo tỷ lệ malware thật được phát hiện. Recall thấp tạo false negative, khiến malware bị hệ thống bỏ sót.

### Vì sao không chỉ dùng đặc trưng động?

Động có kết quả tốt nhưng có thể thất bại nếu malware không kích hoạt trong sandbox. Đặc trưng tĩnh cung cấp tín hiệu bổ sung trước khi thực thi.

### 99,5% có đáng tin ngoài thực tế không?

Không thể kết luận như vậy. Đây là kết quả proof-of-concept trên dataset mô phỏng; cần dataset malware thật, chia theo họ và kiểm thử độc lập để đánh giá triển khai.

### Ba kịch bản nằm ở đâu trong ML?

Ba kịch bản tạo ba mẫu quan sát `OBS_EMAIL_001`, `OBS_USB_001` và `OBS_RANSOM_001`. Mô hình không học ba mẫu này mà dùng chúng để demo dự đoán sau khi huấn luyện.
