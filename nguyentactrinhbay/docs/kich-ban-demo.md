# Kịch bản trình diễn

File này được rút gọn để tránh nhầm với bản cũ. Nhóm 05 hiện chỉ dùng 3 kịch bản nặng đô trong:

```text
nguyentactrinhbay/docs/kich-ban-chot-nhom05.md
```

Ba kịch bản chính:

1. Email dropper nhiều giai đoạn.
2. USB worm/lateral copy.
3. Ransomware/wiper impact.

Thứ tự trình diễn:

1. Mở sơ đồ lab và IP nhóm 05.
2. Chạy `04_email_attachment_scenario.ps1`.
3. Chạy `05_usb_suspicious_file_scenario.ps1`.
4. Chạy `06_ransomware_like_early_detection.ps1`.
5. Mở các file `features_*.csv` và `timeline_*.csv`.
6. Mở INetSim log để chứng minh DNS/HTTP.
7. Giải thích các feature này được đưa vào ML để dự đoán mức rủi ro.
